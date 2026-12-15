"""Exploration and Discovery Pattern — Hypothesis-Driven Frontier Search.

Proactively generates hypotheses, probes an external environment for evidence,
tracks explored dead ends in a Knowledge Frontier, and terminates cleanly under
an explicit exploration budget.

Run: python3 cognitive/exploration_discovery.py
See: patterns/cognitive/exploration-discovery.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class Hypothesis:
    statement: str
    evidence_score: float = 0.0
    explored: bool = False


def explore_frontier(
    question: str,
    generate_fn: Callable[[str, list[Hypothesis]], list[str]],
    probe_fn: Callable[[str], float],
    max_rounds: int = 4,
    min_novelty_score: float = 0.0,
) -> list[Hypothesis]:
    """Iteratively probe hypotheses under a bounded round budget."""
    frontier: list[Hypothesis] = [Hypothesis(h) for h in generate_fn(question, [])]

    for _ in range(max_rounds):
        unexplored = [h for h in frontier if not h.explored]
        if not unexplored:
            break
        lead = unexplored[0]
        lead.evidence_score = probe_fn(lead.statement)
        lead.explored = True

        if lead.evidence_score >= min_novelty_score:
            for candidate in generate_fn(question, frontier):
                if all(existing.statement != candidate for existing in frontier):
                    frontier.append(Hypothesis(candidate))

    return sorted(frontier, key=lambda h: h.evidence_score, reverse=True)


def main() -> None:
    print("=== Exploration and Discovery Pattern ===\n")

    evidence_db = {
        "H1: DNS latency spike": 0.20,
        "H2: Connection pool exhaustion": 0.88,
        "H3: Unindexed query triggered pool exhaustion": 0.96,
        "H4: Memory leak in worker": 0.35,
    }

    def generate(question: str, frontier: list[Hypothesis]) -> list[str]:
        if not frontier:
            return ["H1: DNS latency spike", "H2: Connection pool exhaustion"]
        if any(h.explored and h.evidence_score > 0.8 for h in frontier):
            return ["H3: Unindexed query triggered pool exhaustion", "H4: Memory leak in worker"]
        return []

    def probe(statement: str) -> float:
        return evidence_db.get(statement, 0.1)

    ranked = explore_frontier("Why did checkout p99 spike at 14:00 UTC?", generate, probe, max_rounds=4)
    for h in ranked:
        print(f"  score={h.evidence_score:.2f} explored={h.explored} | {h.statement}")


if __name__ == "__main__":
    main()
