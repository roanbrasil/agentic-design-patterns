"""Offline Contract Net. The manager owns the clock, identities and verdicts."""
from dataclasses import dataclass, field
from math import isfinite
from random import Random
from uuid import uuid4

REFUSALS = ("busy", "ineligible", "low_ranking")
FIELDS = {"contract", "decision", "p_success", "cost_tokens", "eta_s", "requires"}


@dataclass(frozen=True)
class Call:
    kind: str
    abstract: str
    acceptance: str
    expires_at: int
    max_tokens: int
    max_seconds: int
    context_keys: tuple = ()
    contract: str = field(default_factory=lambda: uuid4().hex)
    bid_schema: tuple = tuple(sorted(FIELDS))

    def __post_init__(self):
        if not self.acceptance.strip() or min(self.max_tokens, self.max_seconds) <= 0:
            raise ValueError("A check and positive limits are required")


@dataclass
class Ledger:
    outcomes: dict = field(default_factory=dict)

    def estimate(self, agent, kind, stated):
        wins, total = self.outcomes.get((agent, kind), (0, 0))
        return (2 * stated + wins) / (2 + total)

    def _record(self, agent, kind, passed):
        wins, total = self.outcomes.get((agent, kind), (0, 0))
        self.outcomes[agent, kind] = wins + int(passed), total + 1


class Round:
    """One single-writer event loop. Supply manager timestamps in seconds."""

    def __init__(self, call, cards, ledger, verify, top_k=4):
        if top_k < 1:
            raise ValueError("Empty shortlist")
        self.call, self.ledger, self.verify = call, ledger, verify
        eligible = [a for a, skills in cards.items() if call.kind in skills]
        self.audience = sorted(eligible, key=lambda a: (
            -ledger.estimate(a, call.kind, .5), a))[:top_k]
        self.replies = {}
        self.state = "open"
        self.winner = None

    def receive(self, agent, message, now):
        c = self.call
        if (self.state != "open" or now >= c.expires_at or agent not in self.audience
                or agent in self.replies or type(message) is not dict
                or message.get("contract") != c.contract):
            return False
        if message.get("decision") in REFUSALS and set(message) == {"contract", "decision"}:
            self.replies[agent] = message.copy()
            return True
        if set(message) != FIELDS or message["decision"] != "bid":
            return False
        p, cost, eta, keys = (message[k] for k in ("p_success", "cost_tokens", "eta_s", "requires"))
        if not (type(p) in (int, float) and 0 <= p <= 1 and isfinite(p)
                and type(cost) is int and 0 < cost <= c.max_tokens
                and type(eta) is int and 0 < eta <= c.max_seconds
                and type(keys) is list and len(keys) <= 8
                and all(type(k) is str and k in c.context_keys for k in keys)
                and len(set(keys)) == len(keys)):
            return False
        self.replies[agent] = dict(message, requires=tuple(keys))
        return True

    def score(self, agent):
        b, c = self.replies[agent], self.call
        return (self.ledger.estimate(agent, c.kind, b["p_success"])
                - .1 * b["cost_tokens"] / c.max_tokens
                - .05 * b["eta_s"] / c.max_seconds - .02 * len(b["requires"]))

    def close(self, now, context):
        if self.state != "open" or now < self.call.expires_at:
            raise ValueError("Round closed or bidding still open")
        bids = [a for a, b in self.replies.items() if b["decision"] == "bid"]
        if not bids:
            reasons = {b["decision"] for b in self.replies.values()}
            self.state = "retry" if reasons == {"busy"} else "no_bids"
            return None
        winner = min(bids, key=lambda a: (-self.score(a), a))
        payload = {k: context[k] for k in self.replies[winner]["requires"]}
        self.winner, self.state = winner, "awarded"
        self.deadline = now + self.call.max_seconds
        return {"to": winner, "call": self.call, "context": payload, "deadline": self.deadline}

    def report(self, agent, contract, artifact, now):
        if self.state != "awarded" or agent != self.winner or contract != self.call.contract:
            raise ValueError("Unexpected report")
        if now >= self.deadline:
            self.state = "expired"
            return
        passed = self.verify(artifact)
        if type(passed) is not bool:
            raise ValueError("Verifier must return a boolean")
        self.ledger._record(agent, self.call.kind, passed)
        self.state = "accepted" if passed else "rejected"


def contractor_accepts(original, award, agent):
    """A contractor can decline if the manager changes terms after bidding."""
    return award["to"] == agent and award["call"] == original


def simulate(seed=7, count=200):
    """Compare two policies on identical potential outcomes, including a boastful bidder."""
    rng = Random(seed)
    ledger = Ledger()
    totals = {"raw": 0, "verified": 0}
    skills = {"cheap": (.99, .25), "specialist": (.85, .90)}
    cards = {name: {"sort"} for name in skills}
    for _ in range(count):
        values = [rng.randrange(10) for _ in range(8)]
        artifacts = {a: sorted(values) if rng.random() < rate else []
                     for a, (_, rate) in skills.items()}
        for policy in totals:
            call = Call("sort", "Sort eight integers", "Ascending, preserve duplicates",
                        10, 1000, 30, ("values",))
            job = Round(call, cards, ledger if policy == "verified" else Ledger(),
                        lambda result: result == sorted(values))
            for name, (confidence, _) in skills.items():
                job.receive(name, dict(contract=call.contract, decision="bid",
                                      p_success=confidence, cost_tokens=100, eta_s=2,
                                      requires=["values"]), 1)
            award = job.close(10, {"values": values})
            assert contractor_accepts(call, award, job.winner)
            job.report(job.winner, call.contract, artifacts[job.winner], 11)
            totals[policy] += job.state == "accepted"
    return totals


if __name__ == "__main__":
    for policy, passes in simulate().items():
        print(f"{policy}: {passes}/200 verified passes")
