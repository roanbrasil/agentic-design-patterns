# Interceptor / Middleware Pipeline

> Wrap every model invocation and tool call inside an ordered, composable chain of Harness lifecycle hooks (`before_model`, `after_model`, `before_tool`, `after_tool`) so cross-cutting concerns — guardrails, policy, PII redaction, caching, and tracing — execute consistently without cluttering agent logic.

**Category:** implementation
**Maturity:** ★★ Established
**EIP Analog:** Intercepting Filter / Pipes and Filters (cross-cutting middleware)

---

## Also Known As

Lifecycle Callbacks (Google ADK), Invocation Filters (Microsoft Semantic Kernel `IFunctionInvocationFilter` / `IPromptRenderFilter`), Guardrail Middleware (OpenAI Agents SDK), Harness Hooks.

---

## Problem

As an agent moves toward production, cross-cutting requirements pile up around every LLM and tool call: structured OpenTelemetry tracing, PII scrubbing, prompt-injection screening, Policy-as-Code authorization, cost accounting, and output validation. Hard-coding those checks inside every individual tool function or agent prompt loop creates massive duplication, inconsistent security coverage (one forgotten tool skips auth), and tangled business logic.

The core tension: how do you enforce cross-cutting security, observability, and governance uniformly across every model and tool call while keeping individual agents and tools clean, testable, and decoupled?

---

## Forces

- **F2 Coupling / F11 Operational complexity** — separating cross-cutting concerns into reusable interceptors keeps agent/tool code minimal and allows enabling or swapping policies centrally (F2), at the cost of managing hook ordering (F11).
- **F5 Blast radius / F7 Trust asymmetry** — running security/policy interceptors *before* the tool executes guarantees short-circuit blocking before any side effect fires (F5, F7).
- **F6 Observability** — a single tracing interceptor automatically instruments 100% of model and tool spans with zero boilerplate inside tool implementations (F6).

---

## Solution

Structure the Harness execution boundary as an **onion-style Middleware / Interceptor Pipeline** around both `model.invoke()` and `tool.call()`:

1. **Before Hooks (`before_model`, `before_tool`):** Run in registration order before the core call. Each interceptor can inspect, mutate (e.g., redact PII), or **short-circuit/block** the request (e.g., policy `DENY` or cache hit) without invoking downstream hooks or the core target.
2. **Core Target Execution:** Runs only if all `before` interceptors pass through.
3. **After Hooks (`after_model`, `after_tool`):** Run in reverse (onion) order on the response or exception, enabling output filtering, token/cost telemetry recording, and structured audit logging.

Standard production ordering (outermost → innermost):
`Tracing/Correlation ID` → `Auth & Policy-as-Code` → `PII Redaction / Guardrails` → `Cache / Rate Limit` → **`Core Model / Tool Call`**.

---

## Diagram

![Interceptor / Middleware Pipeline — Harness Lifecycle Hooks wrapping Model/Tool calls with before hooks (Auth & Policy, PII/Guardrail with short-circuit block, Tracing) and after hooks (Output Filter, Audit & Telemetry)](../../../img/interceptor-pipeline.png)

---

## Participants

| Participant | Role |
|---|---|
| **Pipeline Runner (Harness)** | Executes interceptors in onion order and propagates context + short-circuit results |
| **Before Interceptor** | Validates, mutates, caches, or blocks requests prior to execution |
| **Core Target** | The underlying LLM call or tool implementation, unaware of middleware concerns |
| **After Interceptor** | Sanitizes outputs, records latency/token metrics, and writes audit records |

---

## Consequences

**Benefits:**
- ✅ Eliminates duplicated security, tracing, and logging code across tools and agents
- ✅ Guarantees uniform enforcement — adding a new tool automatically inherits auth, policy, PII redaction, and tracing
- ✅ Interceptors are independently unit-testable and composable across teams

**Trade-offs:**
- ❌ Hook ordering bugs (e.g., logging raw payload *before* PII redaction) can introduce subtle security defects
- ❌ Deep interceptor stacks add debugging indirection if short-circuit reasons are not explicitly logged

---

## When to Avoid

- **Single-script prototypes** with one tool and no production observability or security requirements.

---

## Implementation

Runnable implementation: [samples/python/implementation/interceptor_pipeline.py](../../../samples/python/implementation/interceptor_pipeline.py)

```python
class InterceptorPipeline:
    def execute(self, ctx: dict, target):
        # Onion composition: each interceptor wraps `next_fn(ctx)`
        call = target
        for mw in reversed(self.middlewares):
            nxt = call
            call = lambda c, m=mw, n=nxt: m(c, n)
        return call(ctx)
```

---

## Known Uses

- **Microsoft Semantic Kernel / Agent Framework** — `IFunctionInvocationFilter`, `IPromptRenderFilter`, and `IAutoFunctionInvocationFilter`.
- **Google ADK** — `before_model_callback`, `after_model_callback`, `before_tool_callback`, `after_tool_callback`.
- **OpenAI Agents SDK** — `InputGuardrail`, `OutputGuardrail`, and `ToolGuardrail` hooks.
- **LangChain / LangGraph** — `BaseCallbackHandler` and runnable middleware wrappers.

---

## Related Patterns

- *hosts* [Policy-as-Code & Audit Provenance](../../operations/policy-as-code-governance.md) — Policy Engine typically runs as a `before_tool` interceptor.
- *hosts* [Prompt Firewall](../security/prompt-firewall.md) — input/output guardrails run as `before_model` / `after_model` interceptors.
- *complements* [Exception Handler Chain](exception-handler-chain.md) — Interceptor Pipeline wraps normal request/response flow; Exception Handler Chain handles typed failure recovery.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (OWASP Agentic Top 10 2026):

| Failure Mode | How Interceptor / Middleware Pipeline mitigates it |
|---|---|
| **ASI02** Tool Misuse & Exploitation | `before_tool` hooks validate arguments and enforce policy uniformly across every tool |
| **ASI10** Improper Error Handling & Info Disclosure | `after_tool` / `after_model` hooks scrub internal stack traces and sensitive details before returning outputs |
| **ASI01** Agent Goal Hijack | `before_model` hooks apply structural framing and injection screening on every turn |

---

## References

- Microsoft (2025–2026). *Semantic Kernel Filters & Microsoft Agent Framework Middleware.*
- Google (2025). *Agent Development Kit (ADK) — Callbacks.*
- OpenAI (2025). *OpenAI Agents SDK — Guardrails.*
- OWASP (2026). *OWASP Top 10 for Agentic Applications.*
