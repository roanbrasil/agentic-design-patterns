# Policy-as-Code & Audit Provenance

> Enforce governance rules as deterministic, version-controlled code inside the Harness (`ALLOW` / `DENY` / `REQUIRE_HITL`) — outside the LLM prompt — while recording an immutable provenance trail linking every user, context, tool call, human decision, and output.

**Category:** operations
**Maturity:** ★ Emerging
**EIP Analog:** Wire Tap + Message Filter (governance & compliance control plane)

---

## Also Known As

Executable Governance, Deterministic Policy Engine, Guardrail Policy Plane, Compliance Provenance Ledger, OPA/Cedar for Agents.

---

## Problem

Organizations frequently attempt to enforce compliance, financial limits, and safety policies by writing paragraphs into an agent's system prompt ("Never issue refunds over $1,000 without manager approval; never access EU customer data from US tenants"). Prompt-level governance fails predictably under ambiguity, long-context drift, and prompt injection — and even when the agent behaves correctly, auditors in regulated industries (finance, healthcare, legal, EU AI Act) ask a question prompts cannot answer: *"Prove who authorized this action, which policy version allowed it, what data the agent saw, and what changed."*

The core tension: how do you make agent governance **enforceable, auditable, and versioned like software** without turning every agent deployment into a slow manual compliance review?

---

## Forces

- **F7 Trust asymmetry / F5 Blast radius** — the LLM is an untrusted probabilistic planner; governance rules must be evaluated deterministically by the Harness so prompt injection cannot override policy (F7, F5).
- **F6 Observability / F8 Determinism** — evaluating versioned Policy-as-Code and writing an immutable audit record guarantees reproducible decisions and complete forensic traceability (F6, F8).
- **F10 Adaptability vs. F11 Operational complexity** — encoding policies as externalized declarative rules (OPA/Rego, Cedar, Python predicates) lets compliance teams update rules without redeploying agent prompts, at the cost of maintaining a policy lifecycle and audit store (F10, F11).

---

## Solution

Decouple **policy evaluation** and **audit provenance** from the LLM entirely inside the Harness:

1. **Declarative Policy Engine:** Represent every organizational rule as versioned code (`policy_version = "v2.4.0"`) taking a structured `ActionContext(user_id, agent_id, tenant, action, resource, args, data_classification)` and returning a deterministic `PolicyDecision`:
   - `ALLOW` — execute immediately and log.
   - `REQUIRE_HITL` — pause and route to [Human-in-the-Loop](human-in-the-loop.md).
   - `DENY` — block execution and return a structured, non-leaking reason to the agent.
2. **Default-Deny Evaluation:** Any unrecognized action, missing scope, or policy evaluation error fails closed (`DENY`).
3. **Immutable Audit Provenance Record:** For every evaluated action (allowed, denied, or escalated), append a tamper-evident record (hash-chained or WORM storage) capturing:
   - `trace_id`, `timestamp`, `user_id`, `agent_id`, `delegation_chain`
   - `policy_version`, `matched_rule`, `decision`
   - `action`, sanitized `args`, `human_approver_id` (if HITL), and `outcome_hash`.

---

## Diagram

![Policy-as-Code & Audit Provenance — Deterministic Harness Policy Engine evaluates versioned rules outside the prompt into ALLOW, REQUIRE_HITL, or DENY while writing every decision to an Immutable Audit Log](../../img/policy-as-code-governance.png)

---

## Participants

| Participant | Role |
|---|---|
| **Action Interceptor (Harness)** | Captures every proposed tool/API call before side effects execute |
| **Policy Store** | Version-controlled, CI-tested repository of declarative governance rules |
| **Policy Engine** | Deterministic evaluator (e.g., OPA, AWS Cedar, rule engine) returning `ALLOW` / `REQUIRE_HITL` / `DENY` |
| **Immutable Audit Log** | Append-only, tamper-evident provenance store linking identity, policy version, trace, and outcome |

---

## Consequences

**Benefits:**
- ✅ Prompt injection cannot bypass deterministic Harness policies
- ✅ Policies are unit-tested, code-reviewed, diffed, and rolled back via Git like application code
- ✅ Produces audit-ready provenance satisfying SOC2, HIPAA, PCI-DSS, ISO 42001, and EU AI Act Art. 12/14 requirements

**Trade-offs:**
- ❌ Requires structuring tool schemas cleanly so policy predicates can inspect typed arguments (free-form string tools are hard to govern)
- ❌ Overly rigid policies can cause false-positive blocks and friction if not paired with clear `DENY` explanations
- ❌ Immutable audit logs must themselves scrub raw PII/secrets to avoid creating a secondary compliance liability

---

## When to Avoid

- **Internal read-only exploration toys** with no sensitive data or external side effects.
- **Unstructured pure-text chat** where no tools or state-mutating actions exist (use [Prompt Firewall](../integration/security/prompt-firewall.md) and output guardrails instead).

---

## Implementation

Runnable implementation: [samples/python/operations/policy_as_code_governance.py](../../samples/python/operations/policy_as_code_governance.py)

```python
from dataclasses import dataclass
from enum import Enum

class Decision(Enum):
    ALLOW = "allow"
    REQUIRE_HITL = "require_hitl"
    DENY = "deny"

@dataclass(frozen=True)
class ActionContext:
    user_id: str
    agent_id: str
    tenant: str
    action: str
    resource_region: str
    amount: float = 0.0
```

---

## Known Uses

- **[AI Security Shield (AISecS)](https://github.com/roanbrasil/ai-security-shield)** — execution-bound agent authorization and tamper-evident audit ledger for LLM & agentic systems.
- **[AML Triage Agent](https://github.com/roanbrasil/aml-triage-agent)** — money-laundering alert triage agent enforcing tool registry, call budgets, human-only actions, and one immutable audit event per tool call.
- **Open Policy Agent (OPA / Rego)** & **AWS Cedar** — widely adopted deterministic policy engines for authorizing agent tool calls outside the LLM.
- **EU AI Act (Articles 12 & 14)** & **NIST AI RMF** — require automatic event logging, traceability, and enforceable human oversight for high-risk AI systems.
- **Enterprise Banking & Healthcare Agents** — hash-chained audit ledgers recording every agent tool invocation, policy version, and human sign-off.

---

## Related Patterns

- *triggers* [Human-in-the-Loop (HITL)](human-in-the-loop.md) — `REQUIRE_HITL` decisions hand off cleanly to a risk-tiered human approval gate.
- *depends-on* [Delegated Agent Identity (OBO)](../integration/security/delegated-identity.md) — accurate policy evaluation requires knowing both the end-user and the calling agent chain.
- *complements* [Least-Privilege Tool Scope](../integration/security/least-privilege-tool-scope.md) — Tool Scope controls *visibility* of tools; Policy-as-Code governs *contextual authorization* per call.
- *complements* [AI Gateway](ai-gateway.md) — Gateway enforces transport/model governance; Policy-as-Code governs domain/action semantics.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST + OWASP Agentic Top 10):

| Failure Mode | How Policy-as-Code mitigates it |
|---|---|
| FM-1.1 Disobey task / policy specification | Enforces hard business/regulatory invariants deterministically regardless of prompt drift |
| FM-2.6 Reasoning–action mismatch | Evaluates actual structured tool arguments before execution rather than trusting model rationale |
| Excessive Agency (OWASP LLM06 / ASI02) | Default-deny policy engine blocks unauthorized high-impact tool calls |
| Lack of forensic accountability | Immutable hash-chained audit log preserves exact provenance for every action |

---

## References

- NIST (2023). *AI Risk Management Framework (AI RMF 1.0).*
- European Union (2024). *Regulation (EU) 2024/1689 (EU AI Act), Articles 12 & 14.*
- Open Policy Agent (OPA) — `openpolicyagent.org`; AWS Cedar — `cedarpolicy.com`.
- Cemri, M. et al. (2025). *Why Do Multi-Agent LLM Systems Fail?* (MAST). NeurIPS 2025. arXiv:2503.13657.
