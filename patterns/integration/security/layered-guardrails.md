# Layered Guardrails (Defense-in-Depth)

> Enforce independent, composable validation rails across all three execution surfaces — **Input Rails**, **Tool/Policy Rails**, and **Output Rails** — combining fast deterministic rules with classifier/LLM checks so no single bypass compromises the system.

**Category:** security
**Maturity:** ★★ Established
**EIP Analog:** Pipes and Filters + Content Filter (multi-stage safety pipeline)

---

## Also Known As

Input/Output/Tool Guardrails (OpenAI Agents SDK), NeMo Guardrails, Model Armor Rails (Google Cloud / ADK), Defense-in-Depth Safety Rails.

---

## Problem

Relying on a single safety check — such as an input-only prompt-injection filter or instructions inside the system prompt — fails routinely in production. An innocent-looking user prompt can retrieve a poisoned document from RAG (bypassing input rails), trick the model into calling a destructive tool with malformed arguments, or cause the model to hallucinate ungrounded claims or leak internal PII in its final response.

The core tension: how do you achieve high-assurance safety across inputs, tools, and outputs without stacking slow LLM-based checks serially and destroying interactive latency?

---

## Forces

- **F5 Blast radius / F4 Reliability vs. F1 Latency / F3 Token cost** — running rails at all three boundaries drastically lowers failure probability (F5, F4), but serial LLM-based guardrails multiply latency and cost (F1, F3). Pairing fast deterministic regex/schema checks with parallel/speculative classifier rails resolves the tension.
- **F7 Trust asymmetry** — treating user inputs, retrieved tool observations, *and* model outputs as untrusted prevents single-point bypasses (F7).
- **F6 Observability** — structured rail verdicts (`PASS`, `REDACT`, `BLOCK`, `ESCALATE`) provide granular telemetry showing *which* layer caught an incident (F6).

---

## Solution

Deploy three independent guardrail layers inside the Harness (typically hosted on an [Interceptor / Middleware Pipeline](../implementation/interceptor-pipeline.md)):

1. **Input Rails (before Model):**
   - Deterministic: length limits, secret/PII redaction, regex/encoding normalization.
   - Classifier: jailbreak / prompt-injection detection, off-topic / policy-scope gating.
2. **Tool & Execution Rails (before Tool):**
   - Deterministic: strict typed argument schema validation, [Policy-as-Code](../../operations/policy-as-code-governance.md), [Least-Privilege Tool Scope](least-privilege-tool-scope.md), rate/budget caps, and [HITL](../../operations/human-in-the-loop.md) escalation.
3. **Output Rails (after Model, before User):**
   - Deterministic: PII/API-key/internal-stack-trace scrubbing, JSON/UI schema enforcement.
   - Classifier / Verifier: factual grounding check against retrieved context, toxicity/compliance filter.

**Latency optimization:** Run fast deterministic rails synchronously first (<1ms); run classifier rails in **parallel** with model streaming (speculative execution) and abort/buffer before emitting unsafe tokens.

---

## Diagram

![Layered Guardrails — Defense-in-depth pipeline applying Input Rails (injection, PII, topic), Tool & Policy Rails (typed args, Policy-as-Code, budget), and Output Rails (grounding, secret scrub, schema) with fast blocking and redaction](../../../img/layered-guardrails.png)

---

## Participants

| Participant | Role |
|---|---|
| **Input Rail** | Screens and sanitizes incoming user prompts and external payloads before the Model sees them |
| **Tool / Policy Rail** | Validates structured tool arguments, enforces Policy-as-Code, and gates side effects |
| **Output Rail** | Scrubs leaked secrets/PII, verifies grounding/schema, and blocks unsafe responses |
| **Guardrail Verdict Logger** | Records structured rail outcomes (`PASS` / `REDACT` / `BLOCK`) into traces and audit logs |

---

## Consequences

**Benefits:**
- ✅ True defense-in-depth — a bypass at Input still gets caught by Tool/Policy or Output rails
- ✅ Fast deterministic rules catch 80%+ of common leaks (secrets, PII, invalid schemas) at sub-millisecond cost
- ✅ Clean separation between safety engineering and agent prompt engineering

**Trade-offs:**
- ❌ Over-aggressive rails cause false positives (blocking legitimate user requests) — must be measured via evals
- ❌ Classifier-based rails add latency and maintenance cost unless run in parallel

---

## When to Avoid

- **Offline internal data-transformation scripts** with trusted inputs and deterministic post-validation where conversational safety rails add no value.

---

## Implementation

Runnable implementation: [samples/python/security/layered_guardrails.py](../../../samples/python/security/layered_guardrails.py)

```python
result = guardrails.run(user_input, agent_fn, tool_fn)
```

---

## Known Uses

- **[AI Security Shield (AISecS)](https://github.com/roanbrasil/ai-security-shield)** — defense-in-depth runtime firewall across ingress, tool authorization, and egress.
- **OpenAI Agents SDK** — native `InputGuardrail`, `ToolGuardrail`, and `OutputGuardrail` with parallel tripwire support.
- **NVIDIA NeMo Guardrails / Google Cloud Model Armor / AWS Bedrock Guardrails** — production multi-rail safety layers.

---

## Related Patterns

- *generalizes* [Prompt Firewall](prompt-firewall.md) — Prompt Firewall is the injection-focused Input Rail; Layered Guardrails extends protection to Tools and Outputs.
- *hosted-by* [Interceptor / Middleware Pipeline](../implementation/interceptor-pipeline.md) — runs cleanly as `before_model`, `before_tool`, and `after_model` hooks.
- *composes* [Policy-as-Code & Audit Provenance](../../operations/policy-as-code-governance.md) — Tool Rails delegate authorization to Policy-as-Code.
- *tested-by* [Trajectory & Red-Team Eval Gate](../evaluation/trajectory-redteam-eval.md) — measures both false-negative bypass rate and false-positive refusal rate in CI.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (OWASP Agentic Top 10 2026 & MAST):

| Failure Mode | How Layered Guardrails mitigate it |
|---|---|
| **ASI01** Agent Goal Hijack | Input rails detect injection and enforce topic/intent boundaries |
| **ASI02** Tool Misuse & Exploitation | Tool rails enforce strict typed schemas and Policy-as-Code before execution |
| **ASI10** Improper Error Handling & Info Disclosure | Output rails scrub leaked credentials, PII, and internal stack traces |

---

## References

- OpenAI (2025). *OpenAI Agents SDK — Guardrails & Tripwires.*
- NVIDIA (2024–2025). *NeMo Guardrails Architecture.*
- OWASP (2026). *OWASP Top 10 for Agentic Applications (ASI01, ASI02, ASI10).*
- [Governance & Security Standards Crosswalk](../../GOVERNANCE-STANDARDS.md).
