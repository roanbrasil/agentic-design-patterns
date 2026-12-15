"""Goal Setting and Monitoring Pattern — Explicit Criteria & Stall Detection.

Tracks objective progress predicates across agent iterations and emits crisp
lifecycle states (PROGRESSING, ACHIEVED, STALLED) so termination and replanning
are governed by measurable evidence instead of LLM guesswork.

Run: python3 operations/goal_setting_monitoring.py
See: patterns/operations/goal-setting-monitoring.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class GoalStatus:
    state: str  # "PROGRESSING" | "ACHIEVED" | "STALLED"
    progress: float
    remaining: list[str]
    stall_count: int


class GoalMonitor:
    """Monitors verifiable goal criteria and detects zero-progress stalls."""

    def __init__(self, criteria: dict[str, Callable[[dict[str, Any]], bool]], max_stall_steps: int = 2) -> None:
        if not criteria:
            raise ValueError("criteria must not be empty")
        self.criteria = criteria
        self.max_stall_steps = max_stall_steps
        self._best_progress = -1.0
        self._stall_count = 0

    def check(self, snapshot: dict[str, Any]) -> GoalStatus:
        remaining = [name for name, pred in self.criteria.items() if not pred(snapshot)]
        progress = round(1.0 - (len(remaining) / len(self.criteria)), 3)

        if not remaining:
            self._best_progress = 1.0
            self._stall_count = 0
            return GoalStatus("ACHIEVED", 1.0, [], 0)

        if progress > self._best_progress:
            self._best_progress = progress
            self._stall_count = 0
            return GoalStatus("PROGRESSING", progress, remaining, 0)

        self._stall_count += 1
        state = "STALLED" if self._stall_count >= self.max_stall_steps else "PROGRESSING"
        return GoalStatus(state, progress, remaining, self._stall_count)


def main() -> None:
    print("=== Goal Setting and Monitoring Pattern ===\n")
    monitor = GoalMonitor(
        criteria={
            "has_summary": lambda s: bool(s.get("summary")),
            "citations_ok": lambda s: s.get("citations", 0) >= 2,
            "tests_pass": lambda s: s.get("tests_pass", False),
        },
        max_stall_steps=2,
    )

    snapshots = [
        {"summary": "Draft v1", "citations": 0, "tests_pass": False},
        {"summary": "Draft v1", "citations": 1, "tests_pass": False},  # no new criterion met (stall 1)
        {"summary": "Draft v1", "citations": 1, "tests_pass": False},  # stall 2 -> STALLED
        {"summary": "Draft v2", "citations": 3, "tests_pass": True},   # ACHIEVED
    ]
    for i, snap in enumerate(snapshots, 1):
        print(f"  Step {i}: {monitor.check(snap)}")


if __name__ == "__main__":
    main()
