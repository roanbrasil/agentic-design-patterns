# Agentic Loop Patterns

![Agentic Loop Patterns](../../img/4-loop.png)

An agentic loop is the mechanism by which a Harness drives repeated Model calls until a stopping condition is met. The loop itself is always Harness — the Model only sees individual turns within the loop.

## The three fundamental loops

### ReAct (Reason + Act)
The Model alternates between reasoning (Thought) and acting (tool calls). The Harness drives the loop and injects tool results as Observations.

```
Harness sends context
    → Model: Thought + Action
    → Harness: execute tool → Observation
    → Model: Thought + Action (or Final Answer)
    → repeat until Final Answer or max steps
```

Best for: tasks where the number of steps is unknown and the Model must decide what to do next at each step.

### Plan-Execute
The Model first produces a complete plan, then executes each step. Planning and execution are separate Model calls.

```
Harness sends goal
    → Model (Planner): produces ordered step list
    → Harness: for each step, construct execution context
    → Model (Executor): executes step, uses tools if needed
    → Harness: collects results
    → Model (Synthesizer): produces final answer from all results
```

Best for: tasks that can be decomposed upfront, where parallelism is possible, and where plan quality matters.

### Reflection (Generate-Critique-Revise)
The Model generates a draft, a second Model call critiques it, a third revises it. Iterates until the critique approves or max iterations.

```
Harness sends task
    → Model (Generator): produces draft
    → Model (Critic): evaluates draft → APPROVED or NEEDS_REVISION
    → if NEEDS_REVISION: Model (Reviser): produces improved draft
    → repeat until APPROVED or max iterations
```

Best for: tasks where output quality matters more than speed (writing, analysis, code review).

## Stopping conditions

All stopping conditions are Harness logic:

- **Explicit signal** — Model produces a designated end marker ("Final Answer:", APPROVED)
- **Max iterations** — Harness enforces a hard cap
- **Convergence** — Harness detects the output is no longer changing
- **Tool result** — a specific tool result signals completion

Never rely on the Model to stop itself without an explicit signal. Models will continue reasoning if not stopped.

## Loop Engineering decisions

Every loop requires four explicit design decisions. Leaving any implicit is a bug waiting to surface in production.

### Action schema

What does the agent do on each iteration? Is the schema narrow (one tool call per turn) or broad (multi-step reasoning before acting)? The action schema must be explicit in both the system prompt and the Harness parsing logic — it defines the Model's contract with the loop.

### Iteration triggers

What tells the Harness to run the next iteration? A tool result, an external event, a timeout, or a specific marker in the Model's output? The trigger is always Harness code. The Model does not decide whether another iteration runs.

### Completion criteria

What constitutes a successful exit? This is the most commonly under-specified decision in loop design. Vague criteria produce three failure modes:

- **Premature exit** — the loop stops before the task is complete
- **Infinite loop** — the loop never finds a condition it recognizes as done
- **False success** — the loop exits but the output does not satisfy the original goal

A completion criterion must be specific and checkable: "the critic returned APPROVED", "the tool returned `status: confirmed`", "the output contains an executive summary and at least two data citations." Always pair it with a Harness-level max-iterations hard cap.

### Failure handling

How does the loop respond when a tool call fails, an output is malformed, or no progress is detected? Failure handling inside the loop — retry, skip, abort, escalate — is distinct from infrastructure error handling. It decides what the agent does next mid-task.

---

## Loop complexity by pattern

| Pattern | Loop Engineering challenge | Harness Engineering challenge |
|---|---|---|
| **ReAct** | Exit conditions — the Model must produce an unambiguous final answer signal | Tool execution reliability — the loop depends on fast, accurate tool results |
| **Plan-Execute** | Plan quality — vague plans produce vague execution; step schema must be explicit | Parallelism — steps that can run concurrently require Harness coordination |
| **Reflection** | Convergence — critic needs measurable criteria; otherwise revisions never converge | State management — draft versions must be tracked across iterations |

*See: [Loop vs Harness Engineering](../../guides/loop-vs-harness.md)*

---

## Loop anti-patterns

**Infinite loops** — no stopping condition or stopping condition the Model can bypass. Always enforce a Harness-level max iterations.

**Progress-blind loops** — the loop runs but the Model makes no progress. Add Harness-level progress detection (e.g., has the output changed? have new tools been called?).

**Over-looping** — using ReAct for a task that could be a single Model call. Measure whether the loop adds quality before paying the latency cost.

## Examples

See `examples/loops/` for runnable implementations:
- `react/manual` — ReAct from scratch with Anthropic SDK
- `react/langgraph` — ReAct as a LangGraph state machine
- `plan-execute/manual` — Plan-Execute from scratch
- `reflection/manual` — Reflection loop from scratch
