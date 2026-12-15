"""Planning Pattern — dynamic Plan-and-Execute with bounded replanning.

Separates strategic task decomposition (Planner) from tactical execution
(Executor) and dynamically revises remaining steps when observations change.

Run: python3 cognitive/planning.py
See: patterns/cognitive/planning.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class PlanStep:
    id: str
    description: str
    status: str = "pending"
    result: str | None = None


def plan_and_execute(
    goal: str,
    create_plan: Callable[[str], list[PlanStep]],
    execute_step: Callable[[PlanStep], str],
    replan: Callable[[str, list[PlanStep]], list[PlanStep] | None] | None = None,
    max_replans: int = 2,
) -> tuple[list[PlanStep], int]:
    """Execute a dynamically planned sequence of steps with a hard replan cap."""
    steps = create_plan(goal)
    replans = 0

    while True:
        next_step = next((s for s in steps if s.status == "pending"), None)
        if next_step is None:
            break
        next_step.result = execute_step(next_step)
        next_step.status = "done"

        if replan is not None and replans < max_replans:
            revised = replan(goal, steps)
            if revised is not None:
                steps = revised
                replans += 1

    return steps, replans


def main() -> None:
    print("=== Planning Pattern (Plan-and-Execute + Replan) ===\n")

    def create_plan(goal: str) -> list[PlanStep]:
        return [
            PlanStep("s1", f"Gather expense records for: {goal}"),
            PlanStep("s2", "Check records against corporate policy"),
            PlanStep("s3", "Draft executive summary"),
        ]

    def execute_step(step: PlanStep) -> str:
        if step.id == "s2":
            return "FLAGGED: 2 duplicate invoices detected"
        return f"completed({step.description})"

    def replan(goal: str, steps: list[PlanStep]) -> list[PlanStep] | None:
        flagged = any(s.result and "FLAGGED" in s.result for s in steps)
        has_remediation = any(s.id == "s2b" for s in steps)
        if flagged and not has_remediation:
            # Insert remediation step before drafting summary
            done = [s for s in steps if s.status == "done"]
            pending = [s for s in steps if s.status == "pending"]
            return done + [PlanStep("s2b", "Open fraud remediation ticket")] + pending
        return None

    steps, replans = plan_and_execute("Q3 Expense Audit", create_plan, execute_step, replan)
    for s in steps:
        print(f"  [{s.status}] {s.id}: {s.description} -> {s.result}")
    print(f"\nTotal replans: {replans}")


if __name__ == "__main__":
    main()
