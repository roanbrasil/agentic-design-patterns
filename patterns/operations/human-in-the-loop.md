# Human-in-the-Loop (HITL)

> Insert deterministic, risk-tiered human checkpoints into an agent's execution harness so high-impact or low-confidence actions require explicit approval, modification, or escalation before side effects occur.

**Category:** operations
**Maturity:** ★★ Established
**EIP Analog:** Manual Intervention / Approval Step (BPM / Workflow Gate)

---

## Also Known As

Approval Gate, Human-on-the-Loop (HOTL), Risk-Tiered Escalation, Interrupt-and-Resume, Human Oversight Pattern (Gulli 2025, Ch. 13).

---

## Problem

Autonomous agents inevitably encounter actions that are irreversible, legally regulated, financially material, or ambiguous (e.g., issuing a $50,000 refund, deleting production data, sending an external legal notice, or acting on <60% confidence). Asking a human to approve *every* action destroys automation value and causes alert fatigue; letting the agent act unchecked creates unacceptable blast radius.

The core tension: how do you keep low-risk operations fast and autonomous while guaranteeing human accountability on high-risk or uncertain decisions — without relying on the LLM itself to "remember" to ask permission?

---

## Forces

- **F5 Blast radius vs. F1 Latency / F9 Scalability** — pausing for human approval drastically limits blast radius on irreversible actions (F5), but introduces human-scale latency (minutes to hours) and bottlenecks throughput (F1, F9).
- **F7 Trust asymmetry** — the approval gate must live in the **Harness**, never inside the LLM prompt; a prompt-injected model cannot be trusted to self-police whether to ask for approval (F7).
- **F6 Observability** — humans can only make good approval decisions if the Harness presents compact, auditable context (proposed action, parameters, risk tier, rationale, and rollback plan).
- **F16 Autonomy vs. Oversight (Alert Fatigue)** — escalating too frequently causes rubber-stamping; escalating too rarely misses critical errors.

---

## Solution

Enforce a **Harness-level Risk Policy** that intercepts every proposed tool call or external action before execution and classifies it into explicit risk tiers:

| Risk Tier | Policy | Example |
|---|---|---|
| **LOW** | Auto-execute + log trace | Read-only lookup, internal summary |
| **MEDIUM** | Auto-execute with notification / post-hoc audit (**Human-on-the-Loop**) or soft confirmation | Creating a draft ticket, updating non-critical metadata |
| **HIGH** | **Pause & Checkpoint** → route to Human Reviewer → `APPROVE` / `EDIT` / `REJECT` (**Human-in-the-Loop**) | Financial transfer, production deploy, external email, account deletion |

Critical architectural rule: **the Model is unaware of and cannot bypass the gate.** When a `HIGH` action triggers, the Harness persists execution state via [Checkpoint & Resume](../integration/resilience/checkpoint-resume.md), emits a structured approval request with a timeout/SLA, and only resumes execution once a signed human decision arrives.

---

## Diagram

```
  Agent proposes Tool Call (action, args)
                 │
                 ▼
      ┌────────────────────┐
      │   Harness Policy   │  ◄── Deterministic risk rules (Model cannot bypass)
      │   Risk Classifier  │
      └─────────┬──────────┘
         ┌──────┴────────────────────────┐
         │ LOW / MEDIUM                  │ HIGH (or low confidence)
         ▼                               ▼
   Execute Tool                  Checkpoint State
   + Audit Log                           │
                                         ▼
                                 Human Reviewer
                              (Approve / Edit / Reject)
                                  │              │
                              APPROVE          REJECT
                                  │              │
                                  ▼              ▼
                            Execute Tool   Return Rejection
                            (or Edited)    to Agent / Escalate
```

---

## Participants

| Participant | Role |
|---|---|
| **Policy / Risk Classifier** | Deterministic Harness component that maps `(tool, args, confidence)` to `LOW` / `MEDIUM` / `HIGH` |
| **Approval Gate** | Intercepts `HIGH`-risk calls, checkpoints state, and dispatches an approval payload |
| **Human Reviewer** | Inspects the proposed action + rationale and returns `APPROVE`, `EDIT`, or `REJECT` |
| **Timeout / Escalation Handler** | Handles unanswered approval requests (auto-reject, escalate to backup reviewer, or route to Dead Letter Agent) |

---

## Consequences

**Benefits:**
- ✅ Hard safety guarantee on irreversible actions — even a hallucinating or prompt-injected model cannot bypass a Harness gate
- ✅ Preserves automation speed on 80–95% of low-risk operations through risk tiering
- ✅ Human `EDIT` and `REJECT` decisions generate high-signal labeled data for [Learning and Adaptation](../cognitive/learning-adaptation.md) and evals

**Trade-offs:**
- ❌ Introduces asynchronous wait times (seconds to days) — requires durable state persistence (F1, F11)
- ❌ Poorly calibrated thresholds cause alert fatigue and rubber-stamping
- ❌ Requires a dedicated review UX (Slack, web queue, CLI prompt) and SLA/timeout policy

---

## When to Avoid

- **Purely read-only, low-stakes workflows** where errors have zero external side effects.
- **Hard sub-second real-time systems** where pausing for a human is physically impossible (use deterministic guardrails, [Circuit Breaker](../integration/resilience/circuit-breaker.md), and post-hoc Human-on-the-Loop auditing instead).

---

## Implementation

Runnable implementation: [samples/python/operations/human_in_the_loop.py](../../samples/python/operations/human_in_the_loop.py) (see also [agent-driven-design/examples/loops/human-in-the-loop](../../agent-driven-design/examples/loops/human-in-the-loop/manual/README.md) and [Human-on-the-Loop guide](../../agent-driven-design/guides/human-on-the-loop.md)).

```python
from enum import Enum

class RiskTier(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

def execute_with_gate(action: str, args: dict, risk: RiskTier, approver, executor) -> dict:
    if risk == RiskTier.HIGH:
        decision = approver(action, args)
        if not decision["approved"]:
            return {"status": "rejected", "reason": decision.get("reason", "denied by reviewer")}
        args = decision.get("edited_args", args)
    return {"status": "executed", "result": executor(action, args)}
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 13: Human-in-the-Loop (escalation, intervention, review workflows).
- **LangGraph `interrupt()`** — built-in durable pause/resume primitive for human approval gates.
- **Claude Code / Cursor / GitHub Copilot** — permission prompts before shell execution or destructive edits, tiered by safe vs. unsafe commands.
- **EU AI Act (Article 14)** — mandates effective human oversight mechanisms for high-risk AI systems.

---

## Related Patterns

- *requires* [Checkpoint & Resume](../integration/resilience/checkpoint-resume.md) — persists agent state across long asynchronous human wait times.
- *complements* [Least-Privilege Tool Scope](../integration/security/least-privilege-tool-scope.md) — Least-Privilege restricts *which* tools exist; HITL gates *when* high-impact tools can fire.
- *complements* [Dead Letter Agent](../integration/resilience/dead-letter-agent.md) — Dead Letter handles failed tasks post-error; HITL prevents high-risk errors *before* side effects occur.
- *feeds* [Learning and Adaptation](../cognitive/learning-adaptation.md) — reviewer rejections and edits become high-value training/lesson signals.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How HITL mitigates it |
|---|---|
| FM-2.2 Fail to ask for clarification | Harness escalates ambiguous or low-confidence actions even when the model fails to ask |
| FM-2.6 Reasoning–action mismatch | Human inspects the exact proposed tool arguments before side effects execute |
| FM-3.3 Incorrect verification | Adds independent human verification on high-stakes outputs where automated judges can fail |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 13: Human-in-the-Loop.
- Agent-Driven Design. [Human-on-the-Loop Guide](../../agent-driven-design/guides/human-on-the-loop.md).
- Cemri, M. et al. (2025). *Why Do Multi-Agent LLM Systems Fail?* (MAST). NeurIPS 2025. arXiv:2503.13657.
