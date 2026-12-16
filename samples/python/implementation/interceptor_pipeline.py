"""Interceptor / Middleware Pipeline Pattern — Composable Harness Lifecycle Hooks.

Wraps every model or tool invocation in an ordered onion pipeline of before/after
interceptors (auth/policy, PII redaction, guardrails with short-circuit blocking,
and tracing/telemetry) without coupling cross-cutting logic into the target.

Run: python3 implementation/interceptor_pipeline.py
See: patterns/integration/implementation/interceptor-pipeline.md
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

NextFn = Callable[["InvocationContext"], Any]
MiddlewareFn = Callable[["InvocationContext", NextFn], Any]


@dataclass
class InvocationContext:
    target_name: str
    payload: str
    actor: str = "agent"
    blocked: bool = False
    trace_events: list[str] = field(default_factory=list)


class InterceptorPipeline:
    """Onion-style Harness middleware pipeline around model and tool calls."""

    def __init__(self, middlewares: list[MiddlewareFn]) -> None:
        self.middlewares = list(middlewares)

    def execute(self, ctx: InvocationContext, target: Callable[[InvocationContext], Any]) -> Any:
        call: NextFn = target
        for mw in reversed(self.middlewares):
            nxt = call
            call = lambda c, m=mw, n=nxt: m(c, n)
        return call(ctx)


def tracing_middleware(ctx: InvocationContext, next_fn: NextFn) -> Any:
    ctx.trace_events.append(f"before:{ctx.target_name}")
    result = next_fn(ctx)
    ctx.trace_events.append(f"after:{ctx.target_name}")
    return result


def guardrail_middleware(ctx: InvocationContext, next_fn: NextFn) -> Any:
    if "DROP TABLE" in ctx.payload.upper():
        ctx.blocked = True
        ctx.trace_events.append("blocked:guardrail")
        return {"status": "blocked", "reason": "unsafe SQL detected"}
    return next_fn(ctx)


def pii_redaction_middleware(ctx: InvocationContext, next_fn: NextFn) -> Any:
    ctx.payload = ctx.payload.replace("123-45-6789", "[REDACTED_SSN]")
    return next_fn(ctx)


def main() -> None:
    print("=== Interceptor / Middleware Pipeline Pattern ===\n")
    pipeline = InterceptorPipeline([tracing_middleware, guardrail_middleware, pii_redaction_middleware])
    target = lambda ctx: {"status": "ok", "echo": ctx.payload}

    ctx1 = InvocationContext("query_tool", "Lookup SSN 123-45-6789")
    print("Safe call (PII redacted):", pipeline.execute(ctx1, target), "trace=", ctx1.trace_events)

    ctx2 = InvocationContext("query_tool", "DROP TABLE customers;")
    print("Blocked call (short-circuit):", pipeline.execute(ctx2, target), "trace=", ctx2.trace_events)


if __name__ == "__main__":
    main()
