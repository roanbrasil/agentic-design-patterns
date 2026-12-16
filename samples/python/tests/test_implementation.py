from implementation.interceptor_pipeline import (
    InterceptorPipeline,
    InvocationContext,
    guardrail_middleware,
    pii_redaction_middleware,
    tracing_middleware,
)


def test_interceptor_pipeline_runs_onion_order_and_redacts_pii():
    pipeline = InterceptorPipeline([tracing_middleware, guardrail_middleware, pii_redaction_middleware])
    ctx = InvocationContext("db_lookup", "Customer SSN 123-45-6789")
    out = pipeline.execute(ctx, lambda c: {"echo": c.payload})

    assert out["echo"] == "Customer SSN [REDACTED_SSN]"
    assert ctx.blocked is False
    assert ctx.trace_events == ["before:db_lookup", "after:db_lookup"]


def test_interceptor_pipeline_short_circuits_on_guardrail_block():
    called = {"target": False}

    def target(_ctx):
        called["target"] = True
        return {"status": "ran"}

    pipeline = InterceptorPipeline([tracing_middleware, guardrail_middleware, pii_redaction_middleware])
    ctx = InvocationContext("db_lookup", "DROP TABLE users;")
    out = pipeline.execute(ctx, target)

    assert out["status"] == "blocked"
    assert ctx.blocked is True
    assert called["target"] is False
    assert "blocked:guardrail" in ctx.trace_events
