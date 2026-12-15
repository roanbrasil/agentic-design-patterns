"""Reasoning Techniques Pattern — Beam-Search Tree-of-Thoughts & Self-Consistency.

Allocates explicit inference-time compute by expanding candidate reasoning
branches, scoring intermediate states, pruning weak paths, and aggregating
multiple reasoning samples via majority vote.

Run: python3 cognitive/reasoning_techniques.py
See: patterns/cognitive/reasoning-techniques.md
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class ThoughtNode:
    content: str
    score: float
    depth: int
    path: list[str] = field(default_factory=list)


def beam_search_tot(
    problem: str,
    expand_fn: Callable[[str, int], list[str]],
    score_fn: Callable[[str], float],
    beam_width: int = 2,
    max_depth: int = 3,
) -> ThoughtNode:
    """Bounded beam-search Tree-of-Thoughts over candidate reasoning states."""
    frontier = [ThoughtNode(content=problem, score=1.0, depth=0, path=[problem])]

    for depth in range(1, max_depth + 1):
        candidates: list[ThoughtNode] = []
        for node in frontier:
            for thought in expand_fn(node.content, depth):
                candidates.append(
                    ThoughtNode(
                        content=thought,
                        score=score_fn(thought),
                        depth=depth,
                        path=node.path + [thought],
                    )
                )
        if not candidates:
            break
        frontier = sorted(candidates, key=lambda n: n.score, reverse=True)[:beam_width]

    return max(frontier, key=lambda n: n.score)


def self_consistency(
    problem: str,
    sample_fn: Callable[[str, int], str],
    n_samples: int = 5,
) -> tuple[str, dict[str, int]]:
    """Run N independent reasoning samples and return the majority-vote answer."""
    votes = Counter(sample_fn(problem, i) for i in range(n_samples))
    winner, _ = votes.most_common(1)[0]
    return winner, dict(votes)


def main() -> None:
    print("=== Reasoning Techniques Pattern ===\n")

    def expand(state: str, depth: int) -> list[str]:
        if depth == 1:
            return ["approach:cache-first", "approach:rewrite-db", "approach:add-index"]
        if depth == 2:
            return [f"{state} -> verify:low-risk", f"{state} -> verify:high-risk"]
        return [f"{state} -> final:approved"]

    def score(state: str) -> float:
        s = 0.5
        if "add-index" in state or "cache-first" in state:
            s += 0.3
        if "low-risk" in state:
            s += 0.2
        if "high-risk" in state:
            s -= 0.3
        return round(s, 2)

    best = beam_search_tot("Reduce p99 query latency", expand, score, beam_width=2, max_depth=3)
    print(f"Best ToT path (score={best.score}): {' | '.join(best.path)}")

    answers = ["42", "42", "41", "42", "43"]
    winner, tally = self_consistency("6 * 7", lambda _p, i: answers[i], n_samples=5)
    print(f"Self-Consistency winner: {winner} (votes={tally})")


if __name__ == "__main__":
    main()
