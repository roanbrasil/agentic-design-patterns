"""Offline comparison of allocation policies. Run with python -m coordination.contract_market."""

from math import isfinite, log, sqrt
from random import Random
from statistics import mean

from coordination.contract_net import Call, Ledger, Round
from coordination.contract_store import Store


def trust_manager(store, manager, kind, minimum=5, threshold=0.8):
    kept, total = store.reputation(manager, kind, "manager")
    return total < minimum or kept / total >= threshold


POLICIES = (
    "adaptive",
    "mean",
    "raw",
    "evidence",
    "lower_bound",
    "explore",
    "cheapest",
    "fastest",
    "warm",
    "random",
    "yield",
)


def choose(job, store, now, policy="adaptive", seed=0, weight=2, cost=0.1):
    """Read-only scoring. Stable candidate order keeps the RNG independent of arrivals."""
    if job.state != "open" or now < job.call.expires_at:
        raise ValueError("Bidding must be complete")
    if (
        policy not in POLICIES
        or not isfinite(weight)
        or not isfinite(cost)
        or weight <= 0
        or cost < 0
    ):
        raise ValueError("Invalid policy")
    scores = {}
    rng = Random(seed)
    for agent, bid in sorted(job.replies.items()):
        if bid["decision"] != "bid":
            continue
        wins, total = store.reputation(agent, job.call.kind)
        p = bid["p_success"]
        a, b = wins + weight * p, total - wins + weight * (1 - p)
        if policy == "adaptive":
            p = rng.betavariate(a + 1e-6, b + 1e-6)
        elif policy == "mean":
            p = a / (a + b)
        elif policy == "evidence":
            p = (wins + 1) / (total + 2)
        elif policy == "lower_bound":
            p = a / (a + b) - sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))
        elif policy == "explore":
            p = a / (a + b) + sqrt(2 * log(total + 2) / (total + 1))
        elif policy == "cheapest":
            scores[agent] = -bid["cost_tokens"]
            continue
        elif policy == "fastest":
            scores[agent] = -bid["eta_s"]
            continue
        elif policy == "warm":
            scores[agent] = -len(bid["requires"])
            continue
        elif policy == "random":
            scores[agent] = rng.random()
            continue
        elif policy == "yield":
            scores[agent] = a / (a + b) / bid["cost_tokens"]
            continue
        scores[agent] = (
            p
            - cost * bid["cost_tokens"] / job.call.max_tokens
            - 0.05 * bid["eta_s"] / job.call.max_seconds
            - 0.02 * len(bid["requires"])
        )
    return max(scores, key=scores.get, default=None), scores


def shadow(job, store, incumbent, now, **options):
    proposed, scores = choose(job, store, now, **options)
    return {
        "incumbent": incumbent,
        "suggested": proposed,
        "disagrees": proposed != incumbent,
        "scores": scores,
    }


def metrics(rows):
    """Rows contain forecast, independent verdict, actual tokens and negotiation tokens."""
    if not rows:
        raise ValueError("No observations")
    pos = sorted(p for p, ok, *_ in rows if ok)
    neg = sorted(p for p, ok, *_ in rows if not ok)
    from bisect import bisect_left, bisect_right

    pairs = len(pos) * len(neg)
    auc = (
        (sum(bisect_left(neg, p) + bisect_right(neg, p) for p in pos) / (2 * pairs))
        if pairs
        else None
    )
    used = sum(r[2] for r in rows)
    return {
        "auroc": auc,
        "success": len(pos) / len(rows),
        "calibration_gap": mean(p - int(ok) for p, ok, *_ in rows),
        "brier": mean((p - int(ok)) ** 2 for p, ok, *_ in rows),
        "tokens": used,
        "overhead": sum(r[3] for r in rows) / used if used else None,
    }


def benchmark(seed, count=100, slope=0.35, cost=0.1):
    """Paired synthetic tasks. Only selected contractors contribute to each policy's ledger."""
    rng = Random(seed)
    pools = {"specialist": (0.9, 800), "generalist": (0.6, 400), "boaster": (0.2, 200)}
    cards = {a: {"sort"} for a in pools}
    stores = {p: Store(":memory:") for p in ("raw", "mean", "adaptive")}
    records = {p: [] for p in stores}
    try:
        for i in range(count):
            now = i * 30 + 1
            call = Call("sort", "Order integers", "Preserve duplicates", now, 1000, 10)
            job = Round(call, cards, Ledger(), lambda result: result == [1, 1, 2])
            outputs = {}
            for agent, (rate, tokens) in pools.items():
                p = (
                    0.99
                    if agent == "boaster"
                    else min(0.99, max(0.01, 0.6 + slope * rate + rng.gauss(0, 0.05)))
                )
                job.receive(
                    agent,
                    {
                        "contract": call.contract,
                        "decision": "bid",
                        "p_success": p,
                        "cost_tokens": tokens,
                        "eta_s": 5,
                        "requires": [],
                    },
                    now - 1,
                )
                outputs[agent] = [1, 1, 2] if rng.random() < rate else [1, 2]
            for policy, store in stores.items():
                winner, _ = choose(job, store, now, policy, seed * count + i, cost=cost)
                store.award(
                    "router", {"to": winner, "call": call, "deadline": now + 10}, now
                )
                used = pools[winner][1]
                store.heartbeat(call.contract, winner, now + 1, used)
                passed = store.finish(
                    call.contract,
                    winner,
                    outputs[winner],
                    now + 2,
                    lambda terms, artifact, verify=job.verify: verify(artifact),
                )
                records[policy].append(
                    (job.replies[winner]["p_success"], passed, used, 3 * (400 + 300))
                )
        return {policy: metrics(rows) for policy, rows in records.items()}
    finally:
        for store in stores.values():
            store.db.close()


def aggregate(runs):
    result = {}
    for policy in runs[0]:
        result[policy] = {}
        for key in runs[0][policy]:
            values = [r[policy][key] for r in runs if r[policy][key] is not None]
            result[policy][key] = mean(values) if values else None
    return result


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=100)
    parser.add_argument("--tasks", type=int, default=100)
    parser.add_argument("--slope", type=float, default=0.35)
    parser.add_argument("--cost", type=float, default=0.1)
    args = parser.parse_args()
    if min(args.seeds, args.tasks) < 1:
        parser.error("Positive task and seed counts required")
    runs = [
        benchmark(seed, args.tasks, args.slope, args.cost) for seed in range(args.seeds)
    ]
    print(json.dumps(aggregate(runs), indent=2))
