"""Human-in-the-Loop (HITL) Pattern — Risk-Tiered Harness Approval Gate.

Classifies every proposed tool action into LOW, MEDIUM, or HIGH risk inside the
deterministic Harness (outside the Model's control) and pauses HIGH-risk actions
for explicit human approval, edit, or rejection.

Run: python3 operations/human_in_the_loop.py
See: patterns/operations/human-in-the-loop.md
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable


class RiskTier(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class ApprovalDecision:
    approved: bool
    reason: str = ""
    edited_args: dict[str, Any] | None = None


class RiskPolicyGate:
    """Deterministic Harness approval gate that the Model cannot bypass."""

    def __init__(
        self,
        risk_classifier: Callable[[str, dict[str, Any]], RiskTier],
        approver: Callable[[str, dict[str, Any]], ApprovalDecision],
    ) -> None:
        self._classify = risk_classifier
        self._approver = approver
        self.audit_log: list[dict[str, Any]] = []

    def execute(
        self,
        action: str,
        args: dict[str, Any],
        executor: Callable[[str, dict[str, Any]], Any],
    ) -> dict[str, Any]:
        tier = self._classify(action, args)

        if tier == RiskTier.HIGH:
            decision = self._approver(action, args)
            if not decision.approved:
                entry = {"action": action, "tier": tier.value, "status": "rejected", "reason": decision.reason}
                self.audit_log.append(entry)
                return entry
            if decision.edited_args is not None:
                args = decision.edited_args

        result = executor(action, args)
        entry = {"action": action, "tier": tier.value, "status": "executed", "result": result}
        self.audit_log.append(entry)
        return entry


def main() -> None:
    print("=== Human-in-the-Loop (HITL) Pattern ===\n")

    def classify(action: str, args: dict[str, Any]) -> RiskTier:
        if action == "refund" and args.get("amount", 0) >= 1000:
            return RiskTier.HIGH
        if action == "refund":
            return RiskTier.MEDIUM
        return RiskTier.LOW

    def reviewer(action: str, args: dict[str, Any]) -> ApprovalDecision:
        if args.get("amount", 0) > 5000:
            return ApprovalDecision(approved=False, reason="Exceeds supervisor limit ($5,000)")
        return ApprovalDecision(approved=True, reason="Approved by finance lead")

    gate = RiskPolicyGate(classify, reviewer)
    exec_fn = lambda action, args: f"ok:{action}:{args}"

    for action, args in [
        ("lookup_order", {"id": "ord-1"}),
        ("refund", {"id": "ord-1", "amount": 250}),
        ("refund", {"id": "ord-2", "amount": 2500}),
        ("refund", {"id": "ord-3", "amount": 9000}),
    ]:
        out = gate.execute(action, args, exec_fn)
        print(f"  {out}")


if __name__ == "__main__":
    main()
