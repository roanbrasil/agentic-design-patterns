# Prioritization

> Dynamically score, rank, and schedule competing tasks, sub-goals, or incoming requests by urgency, impact, dependencies, and aging so agents always allocate scarce compute and tool capacity to the highest-value work first.

**Category:** operations
**Maturity:** ★ Emerging
**EIP Analog:** Priority Channel / Resequencer

---

## Also Known As

Dynamic Task Queue, Agent Triage, Priority Scheduling, Utility-Based Scheduling (Gulli 2025, Ch. 20).

---

## Problem

Real-world agents rarely process one isolated request at a time. A support agent faces a production outage alongside routine password resets; a coding agent discovers 12 lint warnings and 1 security vulnerability; a multi-agent orchestrator manages dozens of competing sub-tasks with dependencies and finite rate limits. Processing tasks in naive FIFO order lets low-value work starve urgent or blocking tasks — while naive static priority lets low-priority tasks starve forever.

The core tension: how do you dynamically order work under constrained capacity so urgent/blocking tasks execute first without starving background tasks or thrashing on constant re-ranking?

---

## Forces

- **F1 Latency (for high-priority work) vs. F9 Scalability / fairness** — prioritizing urgent tasks minimizes tail latency for critical requests (F1), but without aging/fairness, low-priority tasks suffer indefinite starvation (F9).
- **F10 Adaptability vs. F8 Determinism** — dynamic re-scoring reacts to newly arrived incidents or unblocked dependencies (F10), whereas fixed FIFO/DAG order is simpler and more predictable (F8).
- **F3 Token cost / F11 Operational complexity** — using an LLM to rank every task on every tick burns tokens and latency (F3); deterministic scoring functions with optional LLM triage keep overhead low (F11).

---

## Solution

Maintain a **Dynamic Priority Queue** governed by an explicit, composable **Scoring Function** and **Dependency Resolver**:

1. **Task Intake & Triage:** Assign each task structured attributes: `urgency`, `impact`, `dependencies` (list of prerequisite task IDs), `created_at`, and `sla_deadline`.
2. **Dependency Filter:** Only tasks whose `dependencies` are all satisfied are eligible (`ready`) for execution.
3. **Priority Scoring + Aging:** Compute an effective priority score:
   $$\text{score}(t) = w_u \cdot \text{urgency}(t) + w_i \cdot \text{impact}(t) + w_a \cdot \text{age}(t)$$
   The **aging factor** ($w_a \cdot \text{age}$) gradually boosts waiting tasks so nothing starves permanently.
4. **Dispatch & Re-evaluate:** Pop the highest-scoring ready task, execute or delegate it, mark it complete (which may unblock dependent tasks), and repeat.

Use deterministic scoring by default; invoke an LLM only at intake when unstructured text (e.g., an incoming customer ticket) must be classified into `urgency` and `impact`.

---

## Diagram

```
  Incoming Tasks / Sub-Goals
              │
              ▼
       Triage & Tagging  (urgency, impact, dependencies)
              │
              ▼
   ┌───────────────────────┐
   │  Dynamic Priority     │◄── Aging boost (prevents starvation)
   │  Queue (Ready Filter) │◄── Dependency unblocking on completion
   └──────────┬────────────┘
              │ pop highest score
              ▼
       Agent / Worker Pool ──► Complete ──► Unblock Dependents
```

---

## Participants

| Participant | Role |
|---|---|
| **Triage Classifier** | Extracts structured urgency, impact, and dependency metadata from raw tasks |
| **Priority Queue** | Stores pending tasks, filters by satisfied dependencies, and ranks by effective score |
| **Aging Policy** | Increments priority over wait time to guarantee starvation freedom |
| **Dispatcher / Worker** | Executes the top-ranked ready task and notifies the queue upon completion |

---

## Consequences

**Benefits:**
- ✅ Critical incidents and dependency blockers are handled immediately instead of waiting behind routine work
- ✅ Aging prevents indefinite starvation of lower-priority background tasks
- ✅ Keeps scheduling fast and deterministic in the Harness instead of burning LLM calls on every queue step

**Trade-offs:**
- ❌ Requires calibrating weights (`urgency`, `impact`, `aging`) for your domain
- ❌ Frequent priority inversions or preemption can cause thrashing if tasks are interrupted mid-flight
- ❌ Circular dependencies must be detected at enqueue time to avoid deadlock

---

## When to Avoid

- **Single-task interactive sessions** with no competing queue of work.
- **Strictly ordered pipelines** where step order is fixed by data flow (use [Pipeline](../integration/routing/pipeline.md)).

---

## Implementation

Runnable implementation: [samples/python/operations/prioritization.py](../../samples/python/operations/prioritization.py)

```python
from dataclasses import dataclass, field

@dataclass
class PrioritizedTask:
    id: str
    description: str
    urgency: int          # 1..5
    impact: int           # 1..5
    dependencies: set[str] = field(default_factory=set)
    wait_ticks: int = 0

class PriorityScheduler:
    def __init__(self, aging_weight: float = 0.5) -> None:
        self._tasks: dict[str, PrioritizedTask] = {}
        self._completed: set[str] = set()
        self._aging_weight = aging_weight

    def add(self, task: PrioritizedTask) -> None:
        self._tasks[task.id] = task

    def _score(self, task: PrioritizedTask) -> float:
        return task.urgency * 2.0 + task.impact * 1.5 + task.wait_ticks * self._aging_weight

    def next_task(self) -> PrioritizedTask | None:
        ready = [t for t in self._tasks.values() if t.dependencies.issubset(self._completed)]
        if not ready:
            return None
        chosen = max(ready, key=self._score)
        del self._tasks[chosen.id]
        for t in self._tasks.values():
            t.wait_ticks += 1
        return chosen

    def mark_complete(self, task_id: str) -> None:
        self._completed.add(task_id)
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 20: Prioritization (task ranking, urgency/dependency triage, multi-objective scheduling).
- **BabyAGI (Nakajima 2023)** — pioneering task-creation + task-prioritization + execution agent loop.
- **Autonomous SRE / Support Triage Agents** — P0 outages preempt P3 requests while aging ensures P3 tickets still meet SLA.

---

## Related Patterns

- *complements* [Planning](../cognitive/planning.md) — Planning generates a DAG of sub-tasks; Prioritization orders ready nodes when multiple branches can run.
- *complements* [Broker](../integration/discovery/broker.md) — Prioritization decides *which task* runs next; Broker decides *which agent* handles it.
- *complements* [Resource-Aware Optimization](resource-aware-optimization.md) — ensures scarce token/rate-limit budgets are spent on top-priority tasks first.
- *used-by* [Exploration and Discovery](../cognitive/exploration-discovery.md) — prioritizes which hypothesis lead to probe next.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Prioritization mitigates it |
|---|---|
| FM-2.3 Task derailment | Keeps execution focused on highest-impact tasks rather than getting sidetracked by low-value tangents |
| FM-1.1 Disobey task specification | Dependency gating prevents executing downstream steps before prerequisites finish |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 20: Prioritization.
- Hohpe, G. & Woolf, B. (2003). *Enterprise Integration Patterns.* Priority Channel / Resequencer.
- Nakajima, Y. (2023). *BabyAGI: Task-Driven Autonomous Agent.*
