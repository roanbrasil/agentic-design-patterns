# Planning

> Decompose a high-level goal into an explicit, ordered sequence of executable sub-tasks before acting — and dynamically revise the plan as intermediate observations arrive.

**Category:** cognitive
**Maturity:** ★★ Established
**EIP Analog:** Routing Slip (partial — the slip is generated dynamically at runtime rather than statically configured)

---

## Also Known As

Plan-and-Execute (LangChain / Wang et al. 2023), Plan-and-Solve (Wang et al. 2023), Task Decomposition, ReWOO (Reasoning Without Observation), Dynamic Task Planning (Gulli 2025, Ch. 6).

---

## Problem

Reactive single-step loops (like pure ReAct) decide the next action greedily from local context. On multi-step, long-horizon goals with dependencies (e.g., "audit Q3 expenses, cross-check against policy, draft executive summary, and open remediation tickets"), greedy execution loses global coherence: the agent forgets earlier constraints, repeats completed work, misses prerequisites, or drifts off-goal as the context window fills with tool outputs.

The core tension: how do you give an agent global foresight and dependency management without locking it into a rigid, brittle static workflow?

---

## Forces

- **F8 Determinism / reproducibility vs. F10 Adaptability** — an upfront plan makes execution inspectable and repeatable (F8), while dynamic re-planning preserves adaptability when tools return unexpected results (F10).
- **F1 Latency / F3 Token cost vs. F4 Answer quality** — generating and periodically revising a plan costs extra LLM calls (F1, F3), but prevents wasted tool calls and multi-step derailment (F4).
- **F6 Observability vs. F11 Operational complexity** — an explicit plan artifact (a task DAG or ordered checklist) makes progress visible to humans and monitors (F6), at the cost of maintaining planner/executor state (F11).
- **F13 Context pollution** — isolating execution of each step so only compact step summaries return to the Planner prevents tool verbosity from corrupting global reasoning.

---

## Solution

Separate **strategic planning** from **tactical execution** into two explicit phases (or roles):

1. **Planner** receives the high-level objective, constraints, and available capabilities, and produces a structured **Plan** — a list or DAG of discrete sub-tasks with dependencies and completion criteria.
2. **Executor** runs the next ready sub-task using its tools or delegated specialist agents, returning a compact structured result.
3. **Replanner (optional but recommended)** inspects the updated state after each step (or on failure) and decides whether to:
   - continue the existing plan,
   - insert/modify/prune remaining steps, or
   - declare the goal achieved and synthesize the final output.

A hard **replan budget** prevents infinite replanning loops when the environment cannot satisfy the goal.

---

## Diagram

```
                   ┌───────────────────────────────────────────┐
                   │             Planning Pattern              │
                   │                                           │
   Goal + Context ─┼─► Planner ──► Plan [Step 1, Step 2, ...]  │
                   │      ▲                    │               │
                   │      │ (replan on         ▼               │
                   │      │  drift/error)   Executor           │
                   │      │                    │               │
                   │      └── Evaluator ◄── Step Result        │
                   │              │                            │
                   │         (all done)                        │
                   │              ▼                            │
                   │         Final Output                      │
                   └───────────────────────────────────────────┘
```

---

## Participants

| Participant | Role |
|---|---|
| **Planner** | Translates a high-level goal into an explicit, ordered set (or DAG) of sub-tasks with dependencies |
| **Plan Artifact** | Mutable structured state (task list / DAG) tracking pending, in-progress, completed, and failed steps |
| **Executor** | Executes individual steps via tools or sub-agents and returns compact results |
| **Replanner / Evaluator** | Checks progress against the goal after step execution and updates the plan when observations invalidate assumptions |

---

## Consequences

**Benefits:**
- ✅ Global coherence across long-horizon, multi-dependency tasks
- ✅ Inspectable intermediate artifact — humans can review or approve the plan before execution begins (pairs naturally with Human-in-the-Loop)
- ✅ Enables cheaper/faster models for tactical step execution while reserving a stronger reasoning model for the Planner
- ✅ Clean checkpoint boundary — persisting the Plan Artifact allows crash recovery without repeating completed steps

**Trade-offs:**
- ❌ Upfront latency and token overhead before the first tool call executes (F1, F3)
- ❌ Plans based on incomplete world knowledge can be overly detailed and immediately invalidated by step 1's output
- ❌ Replanning without a step/replan cap can oscillate infinitely when a sub-task is unsolvable

---

## When to Avoid

- **Simple 1–2 step tasks** where a direct tool call or short ReAct loop finishes faster than drafting a plan.
- **Highly exploratory environments** where step 2 cannot even be named until step 1's output is inspected (use [Exploration and Discovery](exploration-discovery.md) or pure ReAct instead).
- **Fixed, deterministic business workflows** where the sequence of steps never changes (use [Pipeline](../integration/routing/pipeline.md) instead).

---

## Implementation

Runnable implementation: [samples/python/cognitive/planning.py](../../samples/python/cognitive/planning.py)

```python
from dataclasses import dataclass, field

@dataclass
class PlanStep:
    id: str
    description: str
    status: str = "pending"
    result: str | None = None

def plan_and_execute(goal: str, planner, executor, replanner, max_replans: int = 2) -> list[PlanStep]:
    steps = planner.create_plan(goal)
    replans = 0
    idx = 0
    while idx < len(steps):
        step = steps[idx]
        step.result = executor.run(step.description)
        step.status = "done"
        if replans < max_replans and replanner.needs_replan(goal, steps):
            steps = replanner.revise(goal, steps)
            replans += 1
            idx = next((i for i, s in enumerate(steps) if s.status == "pending"), len(steps))
        else:
            idx += 1
    return steps
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 6: Planning (ADK / CrewAI / LangGraph planning examples).
- **LangGraph Plan-and-Execute** — canonical Planner → Executor → Replanner state graph architecture.
- **Claude Code / Cursor / Devin** — explicit task-plan checklists generated and updated across multi-file coding sessions.
- **Wang et al. (2023)** — *Plan-and-Solve Prompting* (ACL 2023), showing explicit planning reduces missing-step and calculation errors on multi-step reasoning benchmarks.

---

## Related Patterns

- *generalizes* [Pipeline](../integration/routing/pipeline.md) — Pipeline uses a static sequence; Planning generates and adapts the sequence dynamically.
- *extended-by* [Magentic Orchestration](../integration/coordination/magentic.md) — Magentic lifts Planning to multi-agent teams with a dual task/progress ledger.
- *complements* [Human-in-the-Loop](../operations/human-in-the-loop.md) — approving the generated plan before execution is one of the highest-leverage HITL gates.
- *complements* [Checkpoint & Resume](../integration/resilience/checkpoint-resume.md) — each completed plan step is a natural checkpoint boundary.
- *complements* [Goal Setting and Monitoring](../operations/goal-setting-monitoring.md) — Goal Monitoring evaluates whether the plan is actually converging on the target outcome.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Planning mitigates it |
|---|---|
| FM-1.1 Disobey task specification | Breaking the specification into explicit sub-tasks forces every requirement to appear as a step |
| FM-1.3 Step repetition | Explicit step status (`pending` / `done`) prevents re-executing completed sub-tasks |
| FM-2.3 Task derailment | Anchoring execution to a visible Plan Artifact keeps tactical steps aligned with the global goal |
| FM-3.1 Premature termination | Execution continues until all required plan steps reach `done` |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 6: Planning.
- Wang, L. et al. (2023). *Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models.* ACL 2023. arXiv:2305.04091.
- Xu, B. et al. (2023). *ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models.* arXiv:2305.18323.
- Cemri, M. et al. (2025). *Why Do Multi-Agent LLM Systems Fail?* (MAST). NeurIPS 2025. arXiv:2503.13657.
