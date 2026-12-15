# Loop Engineering vs Harness Engineering

Every agentic system has two engineering disciplines that are easy to conflate and costly to mix up. Keeping them separate — in design, in code, and in debugging — is what separates a working prototype from a reliable production agent.

---

## The foundational principle

> "Anytime an agent makes a mistake, engineer a solution such that the agent never makes that mistake again."
> — Mitchell Hashimoto

A harness is not a static artifact — it is a system that evolves in response to every failure. Each mistake the agent makes is evidence of a harness gap. The correct response is not to correct the artifact; it is to improve the system that produced the artifact, so that class of error cannot recur.

This principle applies equally to both layers: when the Loop Engineering is wrong (the agent loops indefinitely, stops too early, or produces false success), fix the loop design. When the Harness Engineering is wrong (a tool is unreachable, state is lost, the agent has no visibility), fix the infrastructure. In both cases, the fix is permanent — encoded in the harness, not applied once.

---

## The bifurcation of harness work

Working on the harness is two simultaneous activities, not one:

**Building the Environment** — creating the infrastructure, tools, and feedback mechanisms that enable the agent to work reliably. This work is largely permanent: once a linter rule exists, it enforces itself. Once state persistence is built, the agent survives resets.

**Managing the Work** — directing agent activities through planning, oversight, and quality control. This work is ongoing: task decomposition, monitoring, reviewing architectural fitness.

These are not phases. They happen concurrently. Agent failures inform environment improvements; better environments reduce management friction. Treating them as sequential — "build the harness first, then manage the work" — misses the feedback loop between them.

---

## The distinction

**Loop Engineering** is the design of what happens *inside* the loop: what the agent does per iteration, what triggers the next cycle, when the loop exits, and how it handles failures within the loop.

**Harness Engineering** is the design of what surrounds and enables the loop: which tools are available, how credentials are managed, how memory flows in and out, how the system is observed, and how errors are handled at the infrastructure level.

Both live in the Harness — the loop is always deterministic code, never the Model. But they address different questions and have different failure modes.

```
┌─────────────────────────── Harness ────────────────────────────┐
│                                                                  │
│  ┌──────────────── Harness Engineering ──────────────────┐      │
│  │  Tools · Memory · Observability · Security · I/O      │      │
│  │                                                        │      │
│  │   ┌──────────── Loop Engineering ──────────────┐      │      │
│  │   │  Action schema · Triggers · Completion      │      │      │
│  │   │  criteria · Failure handling                │      │      │
│  │   │                                             │      │      │
│  │   │          ┌─────────────┐                   │      │      │
│  │   │          │    Model    │                   │      │      │
│  │   │          └─────────────┘                   │      │      │
│  │   └─────────────────────────────────────────────┘      │      │
│  └────────────────────────────────────────────────────────┘      │
└──────────────────────────────────────────────────────────────────┘
```

---

## Loop Engineering: the four decisions

Every agentic loop requires four explicit design decisions. Leaving any of them implicit is a bug waiting to surface in production.

### 1. Action schema

What does the agent do on each iteration?

- Does it make a single tool call or can it make multiple?
- Does it reason before acting, or act and then reason?
- What is the structure of its output at the end of each turn?

The action schema defines the Model's contract with the loop. It should be explicit in both the system prompt and the Harness parsing logic.

### 2. Iteration triggers

What tells the Harness to run the next iteration?

- A tool result being returned
- An external event arriving
- A timeout expiring
- The Model's output containing a specific marker

The trigger is always Harness code. Never rely on the Model to "decide" to continue — the Harness controls whether another iteration runs.

### 3. Completion criteria

What constitutes a successful exit from the loop?

This is the most commonly under-specified decision. "When the task is done" is not a completion criterion. A completion criterion is specific and checkable:

- "The output contains an executive summary and three sections, each with at least two data citations."
- "The critic has returned APPROVED."
- "The tool has returned a result with `status: confirmed`."
- "The plan contains at least one step and each step has a defined owner."

Vague criteria produce three failure modes:
- **Premature exit** — the loop stops before the task is complete
- **Infinite loop** — the loop never finds a condition it recognizes as done
- **False success** — the loop exits but the output does not satisfy the original goal

Always pair a success criterion with a max-iterations hard cap in the Harness.

### 4. Failure handling

How does the loop respond when something goes wrong within it?

- Tool call fails: retry, skip, abort, substitute?
- Model output is malformed: retry with correction prompt, raise to caller, fallback?
- No progress detected across N iterations: escalate, abort?
- Partial results exist when the loop aborts: return them or discard?

Failure handling inside the loop is distinct from infrastructure error handling (which is Harness Engineering). Loop-level failure handling decides what the agent *does next* when something goes wrong mid-task.

---

## Harness Engineering: the five responsibilities

### 1. Tool routing and credential management

Which tools the agent can access, how access is scoped per agent, and how credentials are injected without leaking into the Model's context.

### 2. Memory and context management

What goes into the context window on each turn: retrieved episodic memory, relevant semantic chunks, conversation history, injected state. Harness Engineering also prevents context overflow — deciding what to compress or drop as context grows.

### 3. Input/output pipelines

How tasks reach the agent (synchronous call, queue, webhook, schedule) and how outputs are delivered (return value, database write, event, notification). The agent is agnostic to this; the Harness owns the envelope.

### 4. Observability

Logs, traces, and dashboards that make agent behavior visible. At minimum: what prompt the Model received, what tools it called, what outputs it produced, and how long each step took. Without this, Loop Engineering failures are invisible in production.

### 5. Error handling and security

Infrastructure-level error handling: circuit breakers on tool calls, rate limiting, credential rotation, access controls. This is distinct from loop-level failure handling — it governs whether tools are reachable at all, not what the loop does when a reachable tool returns an error.

---

## Failure modes by discipline

| | Loop Engineering | Harness Engineering |
|---|---|---|
| **Typical failure** | Agent loops forever, stops too early, or exits with wrong output | Tools unavailable, state lost between turns, no visibility into what happened |
| **Symptom** | Wrong or incomplete results | Production breaks, unrecoverable errors, invisible failures |
| **Debugging tool** | Traces of Model outputs per iteration | Infrastructure logs, tool call metrics |
| **Fix** | Tighten completion criteria, add progress detection, clarify action schema | Improve retry logic, instrument observability, scope credentials correctly |

---

## When to prioritize each

**Lead with Loop Engineering when:**
- Building a task-completion agent where "done" is the main challenge
- An existing agent is looping indefinitely or stopping too early
- Adding a self-evaluation or correction step (Reflection pattern)
- The agent makes sequential decisions where each depends on the last

**Lead with Harness Engineering when:**
- Moving a working prototype to production
- Integrating multiple tools or external systems
- Adding observability to a system that is already working but invisible
- Building a multi-agent system where agents exchange data

**Build in this order:**

```
1. Build the loop first with simplified inputs
       ↓
2. Validate that the loop behavior is correct
       ↓
3. Build the full Harness once behavior stabilizes
       ↓
4. Harden both through edge cases and real workloads
```

Building Loop Engineering and Harness Engineering simultaneously makes bugs hard to diagnose: when the system misbehaves, you cannot tell whether the problem is in what the agent does (loop) or in the environment it operates in (harness).

---

## How this relates to the three loop patterns

Each loop pattern has a characteristic Loop Engineering challenge:

| Pattern | Typical Loop Engineering challenge | Typical Harness Engineering challenge |
|---|---|---|
| **ReAct** | Exit conditions — when does the Model stop reasoning and return a final answer? | Tool execution reliability — the loop depends on tool results being fast and accurate |
| **Plan-Execute** | Plan quality — vague plans produce vague execution; step schema must be explicit | Parallelism — steps that can run concurrently require Harness coordination |
| **Reflection** | Convergence — critic must have measurable criteria; otherwise revisions never converge | State management — draft versions must be tracked across iterations |

---

## Relationship to ADD

Loop Engineering and Harness Engineering are not replacements for the Model/Harness split — they are refinements within the Harness side of that split.

```
ADD
├── Agent = Model + Harness
│     └── Harness
│           ├── Loop Engineering   ← the inner layer: what happens per iteration
│           └── Harness Engineering ← the outer layer: what enables operation
├── Harness-Driven Design (HDD)    ← when the problem is in the Harness (either layer)
└── LLM-Driven Design (LLMDD)      ← when the problem is in the Model
```

When an agent fails, ask:
1. Is the Model receiving the right context and tools? → Harness Engineering gap
2. Is the loop's action schema, trigger, or completion criterion wrong? → Loop Engineering gap
3. Is the Model reasoning incorrectly given correct context and a correct loop? → LLMDD

See also: [HDD vs LLMDD](./hdd-vs-ldd.md) · [Agentic Loop Patterns](../patterns/loops/README.md) · [Agent Topology Patterns](../core/docs/04-topology.md) · [Harness Engineering Patterns](../core/docs/05-harness-patterns.md) · [Human On the Loop](./human-on-the-loop.md)
