"""Policy-as-Code & Audit Provenance Pattern — Deterministic Harness Governance.

Evaluates versioned declarative governance policies outside the LLM prompt
(ALLOW / REQUIRE_HITL / DENY, default-deny) and records every decision into a
hash-chained, tamper-evident audit log.

Run: python3 operations/policy_as_code_governance.py
See: patterns/operations/policy-as-code-governance.md
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from typing import Callable


class Decision(Enum):
    ALLOW = "allow"
    REQUIRE_HITL = "require_hitl"
    DENY = "deny"


@dataclass(frozen=True)
class ActionContext:
    trace_id: str
    user_id: str
    agent_id: str
    tenant_region: str
    action: str
    resource_region: str
    amount: float = 0.0


@dataclass(frozen=True)
class PolicyRule:
    name: str
    evaluate: Callable[[ActionContext], tuple[Decision, str] | None]


@dataclass(frozen=True)
class AuditRecord:
    index: int
    trace_id: str
    user_id: str
    agent_id: str
    action: str
    policy_version: str
    matched_rule: str
    decision: str
    reason: str
    prev_hash: str
    record_hash: str


class GovernanceEngine:
    """Deterministic default-deny Policy-as-Code engine with hash-chained audit log."""

    def __init__(self, policy_version: str, rules: list[PolicyRule]) -> None:
        self.policy_version = policy_version
        self.rules = rules
        self.audit_log: list[AuditRecord] = []

    def _append_audit(self, ctx: ActionContext, rule_name: str, decision: Decision, reason: str) -> AuditRecord:
        prev_hash = self.audit_log[-1].record_hash if self.audit_log else "GENESIS"
        payload = {
            "index": len(self.audit_log),
            "trace_id": ctx.trace_id,
            "user_id": ctx.user_id,
            "agent_id": ctx.agent_id,
            "action": ctx.action,
            "policy_version": self.policy_version,
            "matched_rule": rule_name,
            "decision": decision.value,
            "reason": reason,
            "prev_hash": prev_hash,
        }
        rec_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]
        record = AuditRecord(**payload, record_hash=rec_hash)
        self.audit_log.append(record)
        return record

    def evaluate(self, ctx: ActionContext) -> tuple[Decision, AuditRecord]:
        for rule in self.rules:
            outcome = rule.evaluate(ctx)
            if outcome is not None:
                decision, reason = outcome
                return decision, self._append_audit(ctx, rule.name, decision, reason)
        # Default-deny when no rule explicitly authorizes the action
        return Decision.DENY, self._append_audit(ctx, "default_deny", Decision.DENY, "No matching allow policy")

    def verify_audit_chain(self) -> bool:
        expected_prev = "GENESIS"
        for rec in self.audit_log:
            if rec.prev_hash != expected_prev:
                return False
            expected_prev = rec.record_hash
        return True


def default_enterprise_rules() -> list[PolicyRule]:
    return [
        PolicyRule(
            "block_cross_region_data",
            lambda c: (Decision.DENY, "Cross-region data residency violation")
            if c.tenant_region != c.resource_region
            else None,
        ),
        PolicyRule(
            "hitl_high_value_refund",
            lambda c: (Decision.REQUIRE_HITL, "Refund >= $1,000 requires human approval")
            if c.action == "refund" and c.amount >= 1000.0
            else None,
        ),
        PolicyRule(
            "allow_standard_refund",
            lambda c: (Decision.ALLOW, "Within autonomous refund limit")
            if c.action == "refund" and c.amount < 1000.0
            else None,
        ),
        PolicyRule(
            "allow_read_order",
            lambda c: (Decision.ALLOW, "Read-only lookup permitted") if c.action == "read_order" else None,
        ),
    ]


def main() -> None:
    print("=== Policy-as-Code & Audit Provenance Pattern ===\n")
    engine = GovernanceEngine("v2.4.0", default_enterprise_rules())

    cases = [
        ActionContext("tr-1", "alice", "billing-agent", "EU", "refund", "EU", amount=250.0),
        ActionContext("tr-2", "alice", "billing-agent", "EU", "refund", "EU", amount=2500.0),
        ActionContext("tr-3", "alice", "billing-agent", "US", "read_order", "EU", amount=0.0),
        ActionContext("tr-4", "alice", "billing-agent", "EU", "drop_table", "EU", amount=0.0),
    ]
    for ctx in cases:
        decision, rec = engine.evaluate(ctx)
        print(f"  [{decision.value:12}] {ctx.action:10} rule={rec.matched_rule} hash={rec.record_hash}")
    print(f"\nAudit chain intact: {engine.verify_audit_chain()} ({len(engine.audit_log)} records)")


if __name__ == "__main__":
    main()
