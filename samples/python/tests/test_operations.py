import pytest

from operations.goal_setting_monitoring import GoalMonitor
from operations.human_in_the_loop import ApprovalDecision, RiskPolicyGate, RiskTier
from operations.prioritization import PrioritizedTask, PriorityScheduler
from operations.resource_aware_optimization import (
    BudgetExceededError,
    ModelTier,
    ResourceAwareRouter,
)


# ── human_in_the_loop ──────────────────────────────────────
def test_hitl_low_risk_auto_executes_without_reviewer():
    called = {"reviewer": False}

    def reviewer(_a, _args):
        called["reviewer"] = True
        return ApprovalDecision(approved=True)

    gate = RiskPolicyGate(lambda _a, _args: RiskTier.LOW, reviewer)
    res = gate.execute("read_doc", {"id": 1}, lambda a, args: f"ok:{a}")
    assert res["status"] == "executed"
    assert not called["reviewer"]


def test_hitl_high_risk_rejects_and_allows_edits():
    gate_reject = RiskPolicyGate(
        lambda _a, _args: RiskTier.HIGH,
        lambda _a, _args: ApprovalDecision(approved=False, reason="too risky"),
    )
    res = gate_reject.execute("delete_db", {}, lambda a, args: "deleted")
    assert res["status"] == "rejected"
    assert res["reason"] == "too risky"

    gate_edit = RiskPolicyGate(
        lambda _a, _args: RiskTier.HIGH,
        lambda _a, _args: ApprovalDecision(approved=True, edited_args={"amount": 500}),
    )
    res2 = gate_edit.execute("refund", {"amount": 5000}, lambda a, args: args["amount"])
    assert res2["status"] == "executed"
    assert res2["result"] == 500


# ── resource_aware_optimization ────────────────────────────
def test_router_caches_cascades_and_enforces_budget():
    fast = ModelTier("fast", 0.001, lambda p: (f"f:{p}", 0.9 if "easy" in p else 0.4))
    strong = ModelTier("strong", 0.010, lambda p: (f"s:{p}", 0.99))
    router = ResourceAwareRouter(fast, strong, budget_usd=0.015, min_confidence=0.8)

    r1 = router.invoke("easy query", complexity="simple")
    assert r1.model_used == "fast" and not r1.cache_hit and not r1.escalated

    r2 = router.invoke("easy query", complexity="simple")
    assert r2.cache_hit and r2.cost_usd == 0.0

    r3 = router.invoke("tricky query", complexity="simple")
    assert r3.model_used == "strong" and r3.escalated

    with pytest.raises(BudgetExceededError):
        router.invoke("another complex query", complexity="complex")


# ── goal_setting_monitoring ────────────────────────────────
def test_goal_monitor_tracks_progress_stall_and_achievement():
    monitor = GoalMonitor(
        criteria={"a": lambda s: s.get("a", False), "b": lambda s: s.get("b", False)},
        max_stall_steps=2,
    )
    s1 = monitor.check({"a": True, "b": False})
    assert s1.state == "PROGRESSING" and s1.progress == 0.5

    s2 = monitor.check({"a": True, "b": False})
    assert s2.state == "PROGRESSING" and s2.stall_count == 1

    s3 = monitor.check({"a": True, "b": False})
    assert s3.state == "STALLED" and s3.stall_count == 2

    s4 = monitor.check({"a": True, "b": True})
    assert s4.state == "ACHIEVED" and s4.progress == 1.0


# ── prioritization ─────────────────────────────────────────
def test_priority_scheduler_respects_dependencies_and_aging():
    scheduler = PriorityScheduler(aging_weight=2.0)
    scheduler.add(PrioritizedTask("low", "low task", urgency=1, impact=1))
    scheduler.add(PrioritizedTask("high", "high task", urgency=5, impact=5))
    scheduler.add(PrioritizedTask("dep", "depends on high", urgency=5, impact=5, dependencies={"high"}))

    first = scheduler.next_task()
    assert first is not None and first.id == "high"
    scheduler.mark_complete("high")

    second = scheduler.next_task()
    assert second is not None and second.id == "dep"
    scheduler.mark_complete("dep")

    third = scheduler.next_task()
    assert third is not None and third.id == "low"
    assert third.wait_ticks == 2


# ── ai_gateway ─────────────────────────────────────────────
def test_ai_gateway_redacts_pii_fails_over_caches_and_enforces_quota():
    from operations.ai_gateway import AIGateway, LLMProvider, QuotaExceededError

    def failing_primary(_p: str) -> str:
        raise RuntimeError("503 outage")

    gw = AIGateway(
        providers=[
            LLMProvider("primary", 0.01, failing_primary),
            LLMProvider("backup", 0.02, lambda p: f"ok:{p}"),
        ],
        tenant_quotas_usd={"t1": 0.03},
    )

    r1 = gw.invoke("t1", "Contact alice@example.com SSN 123-45-6789")
    assert r1.provider == "backup"
    assert r1.pii_redacted is True
    assert "[REDACTED_EMAIL]" in r1.output
    assert "[REDACTED_SSN]" in r1.output

    # Different raw PII redacts to identical clean prompt -> $0 cache hit
    r2 = gw.invoke("t1", "Contact bob@example.com SSN 999-99-9999")
    assert r2.cache_hit is True and r2.cost_usd == 0.0

    with pytest.raises(QuotaExceededError):
        gw.invoke("t1", "brand new expensive prompt", est_tokens=2000)


# ── policy_as_code_governance ──────────────────────────────
def test_governance_engine_evaluates_rules_default_deny_and_audit_chain():
    from operations.policy_as_code_governance import (
        ActionContext,
        Decision,
        GovernanceEngine,
        default_enterprise_rules,
    )

    engine = GovernanceEngine("v2.4.0", default_enterprise_rules())

    d1, r1 = engine.evaluate(ActionContext("tr-1", "alice", "billing", "EU", "refund", "EU", amount=200.0))
    assert d1 == Decision.ALLOW and r1.matched_rule == "allow_standard_refund"

    d2, r2 = engine.evaluate(ActionContext("tr-2", "alice", "billing", "EU", "refund", "EU", amount=1500.0))
    assert d2 == Decision.REQUIRE_HITL and r2.matched_rule == "hitl_high_value_refund"

    d3, r3 = engine.evaluate(ActionContext("tr-3", "alice", "billing", "US", "read_order", "EU"))
    assert d3 == Decision.DENY and r3.matched_rule == "block_cross_region_data"

    d4, r4 = engine.evaluate(ActionContext("tr-4", "alice", "billing", "EU", "unknown_op", "EU"))
    assert d4 == Decision.DENY and r4.matched_rule == "default_deny"

    assert engine.verify_audit_chain() is True
    assert len(engine.audit_log) == 4


# ── declarative_generative_ui ──────────────────────────────
def test_declarative_ui_validates_catalog_and_blocks_xss():
    from operations.declarative_generative_ui import validate_ui_payload

    ok = validate_ui_payload(
        {"component": "ApprovalForm", "props": {"action_id": "a1", "amount": 500, "reason": "dup"}},
        "fallback",
    )
    assert ok.mode == "native_ui" and ok.component == "ApprovalForm"

    xss = validate_ui_payload(
        {"component": "Card", "props": {"title": "Hi", "body": "<script>alert(1)</script>"}},
        "safe text",
    )
    assert xss.mode == "text_fallback" and xss.fallback_text == "safe text"
    assert "XSS" in (xss.rejection_reason or "")

    unknown = validate_ui_payload({"component": "RawHtml", "props": {}}, "safe text")
    assert unknown.mode == "text_fallback" and "unknown component" in (unknown.rejection_reason or "")
