"""Prioritization Pattern — Dependency-Aware Dynamic Priority Queue with Aging.

Ranks ready tasks by urgency and impact while gating on satisfied dependencies
and applying an aging boost so lower-priority tasks never starve indefinitely.

Run: python3 operations/prioritization.py
See: patterns/operations/prioritization.md
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PrioritizedTask:
    id: str
    description: str
    urgency: int  # 1..5
    impact: int   # 1..5
    dependencies: set[str] = field(default_factory=set)
    wait_ticks: int = 0


class PriorityScheduler:
    """Dynamic priority queue with dependency resolution and starvation-free aging."""

    def __init__(self, aging_weight: float = 0.5) -> None:
        self._tasks: dict[str, PrioritizedTask] = {}
        self._completed: set[str] = set()
        self._aging_weight = aging_weight

    def add(self, task: PrioritizedTask) -> None:
        self._tasks[task.id] = task

    def score(self, task: PrioritizedTask) -> float:
        return task.urgency * 2.0 + task.impact * 1.5 + task.wait_ticks * self._aging_weight

    def next_task(self) -> PrioritizedTask | None:
        ready = [t for t in self._tasks.values() if t.dependencies.issubset(self._completed)]
        if not ready:
            return None
        chosen = max(ready, key=self.score)
        del self._tasks[chosen.id]
        for remaining in self._tasks.values():
            remaining.wait_ticks += 1
        return chosen

    def mark_complete(self, task_id: str) -> None:
        self._completed.add(task_id)


def main() -> None:
    print("=== Prioritization Pattern ===\n")
    scheduler = PriorityScheduler(aging_weight=1.0)
    scheduler.add(PrioritizedTask("t1", "Routine password reset", urgency=1, impact=1))
    scheduler.add(PrioritizedTask("t2", "Investigate payment outage", urgency=5, impact=5))
    scheduler.add(PrioritizedTask("t3", "Deploy payment hotfix", urgency=5, impact=5, dependencies={"t2"}))
    scheduler.add(PrioritizedTask("t4", "Update FAQ docs", urgency=2, impact=2))

    while (task := scheduler.next_task()) is not None:
        print(f"  Executing {task.id}: {task.description} (wait_ticks={task.wait_ticks})")
        scheduler.mark_complete(task.id)


if __name__ == "__main__":
    main()
