# Goal Setting and Monitoring

> Define explicit, measurable target states and continuously monitor progress metrics during execution so an agent detects stall, drift, or goal completion objectively rather than guessing when to stop.

**Category:** operations
**Maturity:** ★ Emerging
**EIP Analog:** Control Bus / Process Manager Monitor

---

## Also Known As

Objective Tracking, Progress Ledger, Goal-Directed Loop, Completion Criteria Enforcement, Drift Detection (Gulli 2025, Ch. 11).

---

## Problem

Many agents fail not because they cannot call tools, but because they have no objective way to measure whether they are getting closer to the finish line. Given a vague prompt ("improve the checkout experience" or "resolve the customer's billing issue"), an agent either stops prematurely after one superficial step, drifts onto an irrelevant tangent, or loops endlessly repeating low-value actions without noticing that zero progress is being made.

The core tension: how do you translate high-level human intent into verifiable progress signals that govern termination, replanning, and escalation?

---

## Forces

- **F12 Completion specificity vs. F10 Adaptability** — explicit success criteria and KPIs eliminate premature stops and infinite loops (F12), but overly rigid metrics can cause Goodhart's Law (gaming the metric instead of solving the user's real problem) (F10).
- **F6 Observability vs. F1 Latency / F3 Token cost** — evaluating progress after every step gives crisp visibility into convergence and drift (F6), at the cost of extra monitor checks (F1, F3).
- **F8 Determinism** — separating objective deterministic checks (tests pass, schema valid, record updated) from subjective LLM checks makes termination far more reliable (F8).

---

## Solution

Represent the objective as a first-class **Goal Specification** paired with a continuous **Goal Monitor**:

1. **Goal Specification:** Encode the target state as a structured contract containing:
   - **Success Criteria:** Verifiable predicates (deterministic assertions first, rubric criteria second).
   - **Progress Metrics:** Quantifiable indicators tracked per step (e.g., tests passing `3/10 → 8/10`, checklist completion, error count).
   - **Constraints & Guardrails:** Hard boundaries that must not be violated (budget, time, policy).
2. **Continuous Monitoring:** After each agent iteration, the **Goal Monitor** evaluates current state against the Goal Specification and emits one of four statuses:
   - `ACHIEVED` → terminate cleanly and return output.
   - `PROGRESSING` → continue execution.
   - `STALLED` (no metric improvement for $N$ consecutive steps) → trigger replanning ([Planning](../cognitive/planning.md)) or strategy switch.
   - `DRIFTED` / `VIOLATED` → halt and escalate ([Human-in-the-Loop](human-in-the-loop.md) or [Dead Letter Agent](../integration/resilience/dead-letter-agent.md)).

---

## Diagram

```
  Goal Spec (Criteria + Metrics + Limits)
                     │
                     ▼
   ┌────► Agent Iteration ──► State Snapshot
   │                                 │
   │                                 ▼
   │                           Goal Monitor
   │                      ┌──────────┼──────────┬───────────┐
   │                 PROGRESSING  ACHIEVED   STALLED     DRIFTED
   │                      │          │          │           │
   └──────────────────────┘          ▼          ▼           ▼
                                  Deliver    Replan /    Halt &
                                  Output     Pivot      Escalate
```

---

## Participants

| Participant | Role |
|---|---|
| **Goal Specification** | Structured declaration of target criteria, progress metrics, and stall/budget thresholds |
| **State Observer** | Captures observable artifacts after each step (tool outputs, test results, metric deltas) |
| **Goal Monitor** | Evaluates progress delta and emits `PROGRESSING`, `ACHIEVED`, `STALLED`, or `DRIFTED` |
| **Control Policy** | Maps monitor status to control action (continue, replan, terminate, escalate) |

---

## Consequences

**Benefits:**
- ✅ Eliminates vague termination — both the agent and operators know *why* a run stopped
- ✅ Catches silent stalls early before burning the entire token/iteration budget
- ✅ Produces structured progress telemetry for dashboards and post-mortems

**Trade-offs:**
- ❌ Requires upfront effort to define measurable criteria (harder for open-ended creative tasks)
- ❌ Poorly chosen proxy metrics can cause reward hacking / metric gaming
- ❌ Adds monitoring overhead on every iteration (F1, F3)

---

## When to Avoid

- **Single-shot stateless calls** with no iterative loop to monitor.
- **Purely subjective creative brainstorming** where no meaningful intermediate progress metric exists (use [Reflection Loop](../integration/evaluation/reflection-loop.md) with a qualitative rubric instead).

---

## Implementation

Runnable implementation: [samples/python/operations/goal_setting_monitoring.py](../../samples/python/operations/goal_setting_monitoring.py)

```python
from dataclasses import dataclass

@dataclass
class GoalStatus:
    state: str  # "PROGRESSING" | "ACHIEVED" | "STALLED"
    progress: float
    remaining: list[str]

class GoalMonitor:
    def __init__(self, criteria: dict[str, callable], max_stall_steps: int = 2) -> None:
        self.criteria = criteria
        self.max_stall_steps = max_stall_steps
        self._best_progress = -1.0
        self._stall_count = 0

    def check(self, snapshot: dict) -> GoalStatus:
        remaining = [name for name, pred in self.criteria.items() if not pred(snapshot)]
        progress = 1.0 - (len(remaining) / len(self.criteria))
        if not remaining:
            return GoalStatus("ACHIEVED", 1.0, [])
        if progress > self._best_progress:
            self._best_progress = progress
            self._stall_count = 0
            return GoalStatus("PROGRESSING", progress, remaining)
        self._stall_count += 1
        state = "STALLED" if self._stall_count >= self.max_stall_steps else "PROGRESSING"
        return GoalStatus(state, progress, remaining)
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 11: Goal Setting and Monitoring (explicit objective tracking and self-assessment).
- **Magentic-One (Microsoft)** — Progress Ledger explicitly checks "are we making progress?" and resets/replans when stall count exceeds threshold.
- **SWE-agent / Coding Agents** — test-suite pass count (`passed / total`) used as an objective progress monitor guiding edit-test loops.

---

## Related Patterns

- *complements* [Planning](../cognitive/planning.md) — Planning generates the steps; Goal Monitoring verifies the steps actually converge on the goal.
- *complements* [Reflection Loop](../integration/evaluation/reflection-loop.md) — Reflection critiques output quality; Goal Monitoring tracks multi-step objective convergence and stalls.
- *used-by* [Magentic Orchestration](../integration/coordination/magentic.md) — Magentic's progress ledger is a multi-agent realization of Goal Monitoring.
- *escalates-to* [Dead Letter Agent](../integration/resilience/dead-letter-agent.md) or [Human-in-the-Loop](human-in-the-loop.md) on `STALLED` / `DRIFTED`.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Goal Setting and Monitoring mitigates it |
|---|---|
| FM-1.5 Unaware of termination conditions | Explicit `ACHIEVED` predicate tells the harness exactly when to stop |
| FM-2.3 Task derailment | Continuous progress checks detect when steps stop advancing the target criteria |
| FM-3.1 Premature termination | Prevents exit while required goal criteria remain unsatisfied |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 11: Goal Setting and Monitoring.
- Fourney, A. et al. (2024). *Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks.* Microsoft Research. arXiv:2411.04468.
- Cemri, M. et al. (2025). *Why Do Multi-Agent LLM Systems Fail?* (MAST). NeurIPS 2025. arXiv:2503.13657.
