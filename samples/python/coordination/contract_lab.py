"""Run the integrated Contract Net lab with python -m coordination.contract_lab."""

import json
import math
from collections import Counter
from random import Random
from statistics import mean, median

from coordination.contract_market import choose, metrics, shadow, trust_manager
from coordination.contract_net import Call, Ledger, Round
from coordination.contract_store import Store
from coordination.contract_transport import collect, request


def shortlist(
    cards,
    store,
    call,
    *,
    permissions=(),
    exclude=(),
    minimum=0,
    probation_limit=None,
    max_cost=None,
    region=None,
    local_only=False,
    required_tools=(),
    revoked=(),
    top_k=5,
):
    """Use trusted registry attributes. Return decisions and rejection reasons."""
    if top_k < 1:
        raise ValueError("Invalid shortlist size")
    eligible, rejected = [], {}
    for name, card in cards.items():
        wins, total = store.reputation(name, call.kind)
        reasons = [
            label
            for label, failed in (
                ("permission", not set(permissions).issubset(card["permissions"])),
                ("excluded", name in exclude),
                ("qualification", total < minimum),
                (
                    "probation",
                    total == 0
                    and probation_limit is not None
                    and call.max_tokens > probation_limit,
                ),
                ("cost", max_cost is not None and card["cost"] > max_cost),
                ("region", region is not None and card["region"] != region),
                ("external", local_only and not card["local"]),
                ("tool", not set(required_tools).issubset(card["tools"])),
                ("revoked", name in revoked),
                ("health", not card["healthy"]),
                ("capacity", card["available"] <= 0),
                ("skill", call.kind not in card["skills"]),
            )
            if failed
        ]
        if reasons:
            rejected[name] = reasons
        else:
            eligible.append((-(wins + 1) / (total + 2), name))
    ranked = [name for _, name in sorted(eligible)]
    rejected.update({name: ["shortlist"] for name in ranked[top_k:]})
    return ranked[:top_k], rejected


def dispatch_mode(
    job, *, preferred=None, negotiation_tokens=0, overhead_limit=0.1, busy_threshold=0.5
):
    if not job.audience:
        return "escalate"
    if preferred in job.audience and preferred not in job.replies:
        return "direct"
    if negotiation_tokens > job.call.max_tokens * overhead_limit:
        return "local"
    if not job.replies:
        return "announce"
    reasons = Counter(b["decision"] for b in job.replies.values())
    if reasons["bid"]:
        return "score"
    if reasons["busy"] / len(job.replies) >= busy_threshold:
        return "pull"
    if reasons["ineligible"] == len(job.replies):
        return "review_eligibility"
    return "defer"


def allocate(
    job,
    store,
    manager,
    now,
    context,
    *,
    policy="adaptive",
    seed=0,
    minimum_score=None,
    parent=None,
    depth=0,
    writes=(),
):
    """Persist before returning private context. Single trusted manager process."""
    if not trust_manager(store, manager, job.call.kind):
        raise ValueError("Manager has a history of changing terms")
    winner, scores = choose(job, store, now, policy, seed)
    if winner is None or (minimum_score is not None and scores[winner] < minimum_score):
        return None
    payload = {key: context[key] for key in job.replies[winner]["requires"]}
    award = {
        "to": winner,
        "call": job.call,
        "deadline": now + job.call.max_seconds,
        "context": payload,
    }
    store.award(manager, award, now, parent, depth, writes)
    job.winner, job.deadline, job.state = winner, award["deadline"], "awarded"
    return award


def evaluate(traces):
    """Diagnostics on selected, independently labelled outcomes. No inferred loser labels."""
    if not traces:
        raise ValueError("No labelled contracts")
    for r in traces:
        if (
            type(r["passed"]) is not bool
            or not 0 <= r["p"] <= 1
            or any(
                type(r[k]) is not int or r[k] < 0
                for k in (
                    "tokens",
                    "estimated",
                    "negotiation",
                    "seconds",
                    "eta",
                    "sunk",
                    "attempts",
                )
            )
            or r["attempts"] == 0
        ):
            raise ValueError("Invalid observation")
    n = len(traces)
    total = lambda k: sum(t[k] for t in traces)
    avg = lambda fn: mean(fn(t) for t in traces)
    result = metrics(
        [(t["p"], t["passed"], t["tokens"], t["negotiation"]) for t in traces]
    )
    passes = sum(t["passed"] for t in traces)
    shares = Counter(t["agent"] for t in traces)
    errors = [
        abs(t["estimated"] - t["tokens"]) / t["tokens"] for t in traces if t["tokens"]
    ]
    buckets = {}
    for t in traces:
        buckets.setdefault(min(9, int(t["p"] * 10)), []).append(t)
    gaps = {
        k: mean(t["p"] - int(t["passed"]) for t in group)
        for k, group in buckets.items()
    }
    costs = total("tokens") + total("negotiation") + total("sunk")
    result.update(
        labelled=n,
        passes=passes,
        failures=n - passes,
        reliability_bins={
            k: {
                "count": len(g),
                "forecast": mean(t["p"] for t in g),
                "observed": mean(int(t["passed"]) for t in g),
            }
            for k, g in buckets.items()
        },
        expected_calibration_error=sum(
            abs(gaps[k]) * len(g) for k, g in buckets.items()
        )
        / n,
        worst_calibration_error=max(map(abs, gaps.values())),
        log_loss=avg(
            lambda t: -math.log(max(1e-12, t["p"] if t["passed"] else 1 - t["p"]))
        ),
        high_confidence_failures=sum(t["p"] >= 0.9 and not t["passed"] for t in traces),
        underconfident_wins=sum(t["p"] <= 0.5 and t["passed"] for t in traces),
        negotiation_tokens=total("negotiation"),
        spent_before_reaward=total("sunk"),
        fully_loaded_tokens=costs,
        tokens_per_pass=costs / passes if passes else None,
        failed_execution_tokens=sum(t["tokens"] for t in traces if not t["passed"]),
        cost_mae=avg(lambda t: abs(t["tokens"] - t["estimated"])),
        cost_bias=avg(lambda t: t["estimated"] - t["tokens"]),
        cost_mape=mean(errors) if errors else None,
        cost_overruns=avg(lambda t: int(t["tokens"] > t["estimated"])),
        median_seconds=median(t["seconds"] for t in traces),
        p95_seconds=sorted(t["seconds"] for t in traces)[math.ceil(0.95 * n) - 1],
        eta_mae=avg(lambda t: abs(t["eta"] - t["seconds"])),
        late_share=avg(lambda t: int(t["seconds"] > t["eta"])),
        first_bid_share=avg(lambda t: int(t["agent"] == t["first"])),
        reaward_rate=avg(lambda t: int(t["attempts"] > 1)),
        extra_attempts=total("attempts") - n,
        concentration=sum((count / n) ** 2 for count in shares.values()),
        winner_shares={a: count / n for a, count in shares.items()},
        disagreement=avg(lambda t: int(t["shadow"] != t["agent"])),
    )
    return result


def summarize(traces, key):
    if key not in ("agent", "manager", "kind", "policy"):
        raise ValueError("Invalid grouping")
    groups = {}
    for row in traces:
        groups.setdefault(row[key], []).append(row)
    return {k: evaluate(rows) for k, rows in groups.items()}


def paired(a, b, seed=7):
    """Bootstrap paired differences in verified success, with an overhead break-even."""
    if not a or len(a) != len(b) or any(x["task"] != y["task"] for x, y in zip(a, b)):
        raise ValueError("Match tasks before comparing")
    diff = [int(y["passed"]) - int(x["passed"]) for x, y in zip(a, b)]
    rng = Random(seed)
    draws = sorted(mean(rng.choices(diff, k=len(diff))) for _ in range(500))
    gain = mean(diff)
    overhead = mean(y["negotiation"] - x["negotiation"] for x, y in zip(a, b))
    return {
        "gain": gain,
        "interval": [draws[12], draws[487]],
        "rescued": diff.count(1),
        "regressions": diff.count(-1),
        "break_even_tokens": max(0, overhead) / gain if gain > 0 else None,
    }


def demo():
    store = Store(":memory:")
    try:
        c = Call("sort", "Order integers", "Keep duplicates", 10, 100, 30, ("input",))
        job = Round(
            c,
            {"fast": {"sort"}, "careful": {"sort"}},
            Ledger(),
            lambda a: a == [1, 1, 2],
        )
        for name, wire in (("fast", "a2a"), ("careful", "mcp")):
            sent = request(c, wire)
            bid = {
                "contract": c.contract,
                "decision": "bid",
                "p_success": 0.8 if name == "fast" else 0.95,
                "cost_tokens": 40,
                "eta_s": 3,
                "requires": ["input"],
            }
            response = (
                {
                    "message": {
                        "messageId": "bid1",
                        "role": "ROLE_AGENT",
                        "parts": [{"data": bid}],
                    }
                }
                if wire == "a2a"
                else {
                    "jsonrpc": "2.0",
                    "id": sent["id"],
                    "result": {"structuredContent": bid},
                }
            )
            if not collect(job, name, wire, sent, response, 9):
                raise ValueError("Unexpected refusal")
        proposal = shadow(job, store, "fast", 10, policy="mean")
        award = allocate(
            job,
            store,
            "lead",
            10,
            {"input": [2, 1, 1], "private": "unused"},
            policy="mean",
        )
        agent = award["to"]
        store.review("lead", c, award["call"])
        store.heartbeat(c.contract, agent, 11, 40)
        store.finish(
            c.contract,
            agent,
            sorted(award["context"]["input"]),
            12,
            lambda terms, a: job.verify(a),
        )
        return {
            "shadow": proposal,
            "winner": agent,
            "worker": store.reputation(agent, c.kind),
            "manager": store.reputation("lead", c.kind, "manager"),
            "events": store.history(c.contract),
        }
    finally:
        store.db.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--traces", help="JSON array of labelled execution observations"
    )
    parser.add_argument("--group", choices=("agent", "manager", "kind", "policy"))
    parser.add_argument("--compare", help="Second JSON array in matching task order")
    args = parser.parse_args()
    if args.traces:
        with open(args.traces) as f:
            rows = json.load(f)
        if args.compare:
            with open(args.compare) as f:
                result = paired(rows, json.load(f))
        else:
            result = summarize(rows, args.group) if args.group else evaluate(rows)
    else:
        result = demo()
    print(json.dumps(result, indent=2, allow_nan=False))
