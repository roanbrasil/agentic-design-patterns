"""Reflection Loop Pattern — Iterative Generator -> Critic -> Revise Loop.

Runs a Generator and a rubric-bound Critic in a bounded loop until the output
passes all explicit rubric criteria or reaches max_iterations (escalating to
a Dead Letter handler).

Run: python3 evaluation/reflection_loop.py
See: patterns/integration/evaluation/reflection-loop.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class CritiqueVerdict:
    passed: bool
    feedback: str


@dataclass
class ReflectionResult:
    output: str
    passed: bool
    iterations: int
    escalated: bool = False


def reflection_loop(
    task: str,
    rubric: list[str],
    generate_fn: Callable[[str, str | None], str],
    critic_fn: Callable[[str, list[str]], CritiqueVerdict],
    max_iterations: int = 4,
    dead_letter_fn: Callable[[str, str], None] | None = None,
) -> ReflectionResult:
    """Iteratively refine a draft until the Critic approves or max_iterations is hit."""
    critique: str | None = None
    draft = ""

    for iteration in range(1, max_iterations + 1):
        draft = generate_fn(task, critique)
        verdict = critic_fn(draft, rubric)
        if verdict.passed:
            return ReflectionResult(output=draft, passed=True, iterations=iteration, escalated=False)
        critique = verdict.feedback

    if dead_letter_fn is not None:
        dead_letter_fn(task, draft)
    return ReflectionResult(output=draft, passed=False, iterations=max_iterations, escalated=True)


def main() -> None:
    print("=== Reflection Loop Pattern ===\n")
    rubric = ["has_summary", "has_citation"]

    def generator(task: str, critique: str | None) -> str:
        if critique is None:
            return f"Summary: {task}."
        if "citation" in critique:
            return f"Summary: {task}. Citation: [MAST 2025]."
        return f"Summary: {task}."

    def critic(draft: str, checks: list[str]) -> CritiqueVerdict:
        missing = []
        if "has_summary" in checks and "Summary:" not in draft:
            missing.append("missing summary")
        if "has_citation" in checks and "Citation:" not in draft:
            missing.append("missing citation")
        if not missing:
            return CritiqueVerdict(passed=True, feedback="All rubric criteria satisfied")
        return CritiqueVerdict(passed=False, feedback="; ".join(missing))

    result = reflection_loop("Explain multi-agent failures", rubric, generator, critic, max_iterations=3)
    print(f"Result: {result}")


if __name__ == "__main__":
    main()
