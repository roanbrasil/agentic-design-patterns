# AI Gateway

> Route all agent-to-model and agent-to-tool traffic through a centralized control plane that enforces multi-provider failover, tenant quotas, PII redaction, caching, and unified cost/trace telemetry.

**Category:** operations
**Maturity:** ★★ Established
**EIP Analog:** API Gateway / Messaging Gateway / Smart Proxy (vertical AI control plane)

---

## Also Known As

LLM Gateway, Agentic Gateway, Model Control Plane, AI Proxy (vertical).

---

## Problem

When an organization moves past a single prototype agent to dozens of agents across teams, every agent starts embedding its own LLM API keys, retry loops, rate-limit handling, prompt-injection filters, and ad-hoc logging. The result is shadow AI sprawl: no single place to revoke a leaked key, no automatic failover when a model provider suffers an outage, no visibility into which tenant or workflow burned $20k overnight, and inconsistent PII redaction across teams.

The core tension: how do you enforce enterprise-grade reliability, security, and cost governance across heterogeneous agents and model providers without duplicating infrastructure logic inside every agent?

---

## Forces

- **F6 Observability / F5 Blast radius vs. F1 Latency / F11 Operational complexity** — centralizing traffic through a gateway gives complete cost attribution, audit logging, and PII enforcement (F6, F5), at the cost of one extra network hop and a shared control-plane component that must itself be highly available (F1, F11).
- **F2 Coupling** — exposing a single normalized API (e.g., OpenAI-compatible or MCP gateway schema) decouples agents from vendor SDKs so providers can be swapped or failed over transparently (F2).
- **F3 Token cost / F15 Budget predictability** — enforcing per-tenant token quotas, rate limits, and semantic caching at the gateway protects against runaway loops and vendor bill shocks (F3, F15).
- **F7 Trust asymmetry** — keeping raw provider credentials and DLP/PII redaction rules inside the gateway ensures individual agents never hold master API keys (F7).

---

## Solution

Place a dedicated **AI Gateway** on the vertical axis between every Agent/Harness and downstream LLM providers (and optionally remote MCP tool servers). The gateway is a **composite architectural pattern** uniting five cross-cutting capabilities in one pipeline:

1. **Ingress Guardrails & PII Redaction:** Scan and redact sensitive tokens (SSNs, credit cards, secrets) and block prompt-injection patterns before payloads leave the trust perimeter.
2. **Tenant Auth, Rate Limiting & Quotas:** Authenticate each calling agent/tenant with scoped virtual keys and enforce requests-per-minute (RPM), tokens-per-minute (TPM), and USD spend ceilings.
3. **Response / Semantic Cache:** Short-circuit repeated or semantically equivalent prompts at zero provider cost.
4. **Multi-Provider Router & Failover:** Route requests by model alias, latency, or cost tier, and automatically fail over to a secondary provider when the primary trips a circuit breaker (429/5xx/timeout).
5. **Unified Telemetry & Cost Attribution:** Emit normalized OpenTelemetry traces, token counts, latency histograms, and per-tenant USD cost records on every call.

> **Distinction from [Agent Proxy](../integration/discovery/agent-proxy.md):** *Agent Proxy* governs **horizontal** Agent-to-Agent (A2A) calls; *AI Gateway* governs **vertical** Agent-to-Model and Agent-to-MCP-Tool traffic.

---

## Diagram

![AI Gateway — centralized control plane enforcing PII redaction, tenant quotas, semantic cache, multi-provider failover, and unified cost telemetry between agents and LLM/MCP providers](../../img/ai-gateway.png)

---

## Participants

| Participant | Role |
|---|---|
| **Calling Agent / Harness** | Authenticates with a scoped virtual key and calls a provider-agnostic endpoint |
| **Ingress Guardrail / DLP** | Redacts PII/secrets and screens payloads before egress to third-party models |
| **Quota & Rate Limiter** | Enforces per-tenant RPM, TPM, and USD budget limits |
| **Multi-Provider Router** | Selects the target model provider and executes automatic failover on errors |
| **Telemetry & Cost Sink** | Persists normalized traces, token usage, latency, and audit metadata |

---

## Consequences

**Benefits:**
- ✅ Single control plane for key rotation, provider failover, cost attribution, and PII governance
- ✅ Decouples agent code from specific LLM vendors — switch or A/B-test models via config without redeploying agents
- ✅ Eliminates duplicated retry, caching, and rate-limit boilerplate across every agent repo

**Trade-offs:**
- ❌ Single point of failure if not deployed redundantly across availability zones with fast health checks (F11)
- ❌ Adds network hop latency (typically 5–30ms; semantic caching and PII scanning add more) (F1)
- ❌ Lowest-common-denominator API normalization can lag behind brand-new provider-specific features (e.g., native reasoning flags or multimodal extensions)

---

## When to Avoid

- **Single-developer prototypes or offline experiments** where direct SDK calls are simpler and operational overhead is unwarranted.
- **Ultra-low-latency streaming voice/realtime loops** where even small gateway buffering breaks turn-taking SLAs (use a lightweight pass-through proxy or direct connection with async sidecar telemetry).

---

## Implementation

Runnable implementation: [samples/python/operations/ai_gateway.py](../../samples/python/operations/ai_gateway.py)

```python
class AIGateway:
    def invoke(self, tenant_id: str, prompt: str, est_tokens: int = 500) -> dict:
        clean_prompt = redact_pii(prompt)
        enforce_quota(tenant_id, est_tokens)
        if clean_prompt in self.cache:
            return {"output": self.cache[clean_prompt], "provider": "cache", "cost_usd": 0.0}
        for provider in self.providers:  # Primary -> Failover
            try:
                out = provider.call(clean_prompt)
                self.cache[clean_prompt] = out
                record_telemetry(tenant_id, provider.name, est_tokens)
                return {"output": out, "provider": provider.name}
            except RuntimeError:
                continue
        raise RuntimeError("All LLM providers failed")
```

---

## Known Uses

- **[AI Security Shield (AISecS)](https://github.com/roanbrasil/ai-security-shield)** — defense-in-depth AI Gateway with runtime firewall, execution-bound agent authorization, and tamper-evident audit ledger.
- **[Chaski](https://github.com/roanbrasil/chaski)** — open-source Rust event broker for AI agents bundling a built-in AI Gateway, durable event log, schema registry, and native A2A & MCP gateways.
- **LiteLLM Proxy** — open-source multi-provider AI gateway with virtual keys, spend tracking, fallbacks, and OpenTelemetry export.
- **Envoy AI Gateway / Kong AI Gateway / Cloudflare AI Gateway** — infrastructure-grade gateways bringing rate limiting, caching, and semantic routing to LLM traffic.
- **Portkey / Helicone / Bifrost** — managed and open-source AI gateways combining observability, guardrails, and automatic provider failover.

---

## Related Patterns

- *composes* [Resource-Aware Optimization](resource-aware-optimization.md) — implements model routing, caching, and budget guards as shared infrastructure.
- *composes* [Circuit Breaker](../integration/resilience/circuit-breaker.md) — isolates degraded LLM providers and triggers automatic failover.
- *composes* [Prompt Firewall](../integration/security/prompt-firewall.md) — enforces ingress/egress sanitization and PII redaction centrally.
- *complements* [Agent Proxy](../integration/discovery/agent-proxy.md) — Agent Proxy handles horizontal A2A edges; AI Gateway handles vertical Model/MCP edges.
- *feeds* [Policy-as-Code & Audit Provenance](policy-as-code-governance.md) — gateway telemetry and virtual-key identity feed enterprise audit trails.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST + OWASP Agentic Top 10):

| Failure Mode | How AI Gateway mitigates it |
|---|---|
| Provider outage / 429 cascading failure | Automatic multi-provider failover keeps agent loops running |
| Unbounded token/cost runaway (FM-1.5) | Per-tenant hard quota ceilings halt runaway loops at the gateway |
| Sensitive data / PII leakage (OWASP LLM02) | Deterministic ingress DLP redacts PII before payloads reach external LLM APIs |
| Shadow AI & opaque spend | Virtual keys attribute every token and dollar to a specific tenant and trace ID |

---

## References

- OWASP (2025). *OWASP Top 10 for LLM Applications & Agentic AI Security.*
- Hohpe, G. & Woolf, B. (2003). *Enterprise Integration Patterns.* Messaging Gateway.
- Agent-Driven Design. [Observability in the Harness](../../agent-driven-design/examples/observability/README.md).
