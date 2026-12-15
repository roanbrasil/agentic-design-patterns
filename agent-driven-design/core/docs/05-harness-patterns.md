# 05 — Harness Engineering Patterns

Harness Engineering is the discipline of designing the environment that surrounds an agent: the tools, constraints, feedback mechanisms, state management, and verification systems that transform a model into a reliable production system.

This document catalogs the recurring patterns of Harness Engineering, organized by the problem they solve.

---

## The foundational principle

> "Anytime an agent makes a mistake, engineer a solution such that the agent never makes that mistake again."
> — Mitchell Hashimoto

This principle defines how a harness evolves. Each failure is not a one-time fix — it is evidence that the harness has a gap. The response is not to correct the artifact but to improve the system that produces artifacts. Over time, the harness accumulates the institutional knowledge of every failure the agent has encountered.

This is the operational complement to Harness-Driven Design (HDD): HDD identifies *that* the problem is in the Harness; the foundational principle defines *what to do* with that knowledge.

---

## Pattern categories

- [Architectural & Preventive](#1-architectural--preventive-patterns) — keep agents from hallucinating, drifting, or overreaching
- [State & Detective](#2-state--detective-patterns) — maintain coherence across long-running, multi-step tasks
- [Corrective & Autonomous](#3-corrective--autonomous-patterns) — handle errors, allocate compute, and enable autonomous self-improvement

---

## 1. Architectural & Preventive Patterns

### Mechanical Enforcement

**Problem:** Natural language instructions in a prompt are interpreted probabilistically. Architectural rules stated in text will occasionally be ignored.

**Pattern:** Encode architectural invariants in automated tooling — custom linters, structural tests, pre-commit hooks, CI/CD checks. When the agent violates a rule, it receives an immediate, deterministic error rather than a probabilistic warning.

**Advanced variant:** Design error messages to simultaneously flag the violation and provide remediation instructions. The agent receives feedback that is both a rejection and a correction prompt. This closes the feedback loop without requiring a human to intervene.

```
Agent writes code violating layered architecture
    → Custom linter fires
    → Error: "Import from domain layer into infra layer is forbidden.
               Move this dependency to a port interface in domain/ports/."
    → Agent receives this as its next observation
    → Agent self-corrects
```

**ADD implication:** Mechanical Enforcement is the Harness enforcing what the Agent Contract promises. Rules that cannot be expressed as linter checks may not be specific enough to be enforced at all.

---

### Scope Enforcers

**Problem:** Without constraints, agents expand scope — rewriting related files, "fixing" adjacent issues, or restructuring code that was not in the task.

**Pattern:** The Harness restricts the agent to one specific objective at a time. Enforcement mechanisms include: file-level write permissions scoped to the task, test suites that detect unintended changes outside the target scope, and explicit task boundaries in the system prompt with mechanical checks.

**ADD implication:** Scope Enforcers are a direct application of Agent Context Boundaries — the Harness enforces the boundary mechanically, not just conceptually.

---

### Progressive Disclosure

**Problem:** Injecting all project context upfront causes attention dilution and context overflow, especially in long tasks or large codebases.

**Pattern:** Organize project documentation, conventions, and guidelines into a navigational hierarchy. The agent pulls what it needs on demand rather than receiving a monolithic block. AGENTS.md at the repository root serves as the entry point — it tells the agent what exists and where to find it, not everything at once.

```
AGENTS.md                      ← entry point: what exists, where to look
├── docs/architecture.md       ← pulled when making structural decisions
├── docs/testing-conventions.md ← pulled when writing tests
├── docs/api-contracts.md      ← pulled when touching API boundaries
└── docs/security-guidelines.md ← pulled when handling credentials or user data
```

**ADD implication:** Progressive Disclosure is the Harness's answer to Attention Dilution — not by shortening context, but by making it navigable.

---

### AGENTS.md

**Problem:** Standard README files are written for humans. They assume background knowledge, omit mechanical details, and are rarely updated when behavior changes. Agents need different information than developers.

**Pattern:** Place an AGENTS.md file at the repository root, written specifically for AI agents. Contents: build and test commands, architectural constraints, coding conventions, common pitfalls, known failure modes, and the locations of domain-specific documentation.

Crucially, AGENTS.md is not static documentation — it is **living feedback infrastructure**. It is updated whenever an agent fails or struggles. Each update encodes a failure into the harness, implementing the foundational principle.

**Content structure:**
```markdown
# AGENTS.md

## Build & Test
- How to run tests: `pytest tests/ -x`
- Lint: `ruff check . && mypy .`

## Architecture
- Layered: domain → application → infra. No reverse imports.
- All external calls go through ports in `domain/ports/`.

## Conventions
- No print statements in production code; use the logger.
- All public functions have type annotations.

## Common Pitfalls
- The `UserRepository` is read-only from the agent's perspective; writes go through `UserService`.
- Integration tests require a running Postgres instance; don't mock it.
```

**ADD implication:** AGENTS.md is the canonical expression of the Agent Contract for a codebase — the rules the Harness cannot yet enforce mechanically but the agent must follow.

---

## 2. State & Detective Patterns

### State Lives on Disk

**Problem:** Context windows are finite and ephemeral. A long-running agent that holds all intermediate state in context risks losing it on reset, timeout, or session end.

**Pattern:** The Harness writes persistent state to disk immediately — task registries, intermediate findings, progress markers, partial results. The agent can resume after any interruption by reading the state file rather than relying on memory.

```python
# Harness writes state after every iteration
def run_loop(task):
    state = load_state(TASK_STATE_FILE) or initial_state(task)
    while not state.is_complete():
        observation = model.call(build_context(state))
        state = apply_observation(state, observation)
        save_state(TASK_STATE_FILE, state)  # persist immediately
    return state.result
```

**ADD implication:** State Lives on Disk externalizes the Memory Store — it moves working state from the context window into a Harness-controlled store. The Model only sees what the Harness retrieves and injects per turn.

---

### Continuous Garbage Collection

**Problem:** Agents working on long tasks accumulate entropy: redundant code, broken references, inconsistent state, orphaned files. The agent is often unaware of this drift because it doesn't review its full output history.

**Pattern:** A background process runs on a cadence, independently of the main agent loop, to detect and correct inconsistencies — broken imports, duplicate implementations, test files referencing deleted functions, configuration drift. When it finds issues, it either corrects them directly or adds them to the task registry for the main agent to address.

**ADD implication:** Garbage Collection is a Conditional Agent by nature — it enhances quality without being load-bearing. Its failure degrades cleanliness, not functionality.

---

### Pre-Pass Re-Grounding

**Problem:** In loops with many steps, agents lose track of constraints defined early in the task. The context window fills with intermediate results; original objectives and constraints become distant.

**Pattern:** Before each sub-task iteration, the Harness re-injects the current architectural constraints, task objectives, and relevant state. This is not a retry — it is a deliberate reset of the agent's attention to what matters.

```
Iteration N-1 completes
    → Harness: save result
    → Harness: reload objectives + constraints + current state
    → Harness: build context for iteration N with re-grounded preamble
    → Model: sees iteration N context anchored to original goals
```

**Relationship to Loop Engineering:** Pre-Pass Re-Grounding is an implementation of Iteration Triggers — the trigger includes re-grounding as a required step before each new cycle.

---

## 3. Corrective & Autonomous Patterns

### Autonomous Review Loop

**Problem:** Human review of every agent output creates a bottleneck. Agents produce faster than humans can review; requiring approval at each step negates the productivity benefit.

**Pattern:** The agent generates output, runs the available test suite and linters, evaluates the results, and revises until the checks pass — without human intervention in the inner loop. The human re-enters at a higher level: reviewing that the completed work is architecturally sound, not mechanically correct.

**Relationship to existing patterns:** This is the Reflection loop (Generate-Critique-Revise) where the Critic is replaced by automated tooling. The Harness-level stopping condition is "tests pass and linter is clean" rather than "a second Model call approves."

**ADD implication:** The autonomous review loop is only reliable when Mechanical Enforcement is in place. Without it, the agent can satisfy the loop's stopping condition while violating architectural constraints that the test suite does not cover.

---

### Reasoning Sandwich

**Problem:** LLM inference costs scale with model size. Using the most capable model for every step of a loop is expensive and often unnecessary — implementation steps are more mechanical than planning or verification steps.

**Pattern:** Allocate compute asymmetrically across loop phases:

```
Phase 1 — Planning:       high-compute model
    ↓
Phase 2 — Implementation: standard-compute model
    ↓
Phase 3 — Verification:   high-compute model
```

The high-compute model reasons about what to do and whether it was done correctly. The standard-compute model executes. This concentrates expensive inference where judgment matters most and reduces cost where execution is mechanical.

**ADD implication:** Reasoning Sandwich is a Harness decision — the Model does not know which tier it is. The Harness selects the model for each phase based on the phase's role in the loop.

---

### Initializer Agent

**Problem:** Agents tend to declare success prematurely, especially on large tasks. Without an explicit representation of what "done" means, the loop exits when the agent feels finished rather than when the task is complete.

**Pattern:** Before the main loop begins, an Initializer Agent decomposes the task into an explicit registry of sub-tasks, each marked as `status: failing`. The main agent loop runs against this registry. A task is only marked complete when its associated tests or checks pass — not when the agent says so. The loop exits only when the registry contains no failing items.

```
Initializer:
    input: project goal
    output: task registry
        ├── feature-A: failing
        ├── feature-B: failing
        └── feature-C: failing

Main loop:
    while any(task.status == "failing" for task in registry):
        task = pick_next(registry)
        agent.run(task)
        task.status = verify(task)  # Harness checks, not Model assertion
```

**Relationship to Loop Engineering:** The Initializer Agent implements Completion Criteria as a pre-computed, mechanically checkable artifact. The loop's exit condition is not a judgment call — it is a query against a state file.

---

## How these patterns compose

These patterns are not mutually exclusive — production harnesses combine several. A common composition for a long-running coding agent:

```
AGENTS.md                ← Progressive Disclosure entry point
    +
Mechanical Enforcement   ← architectural rules as tooling
    +
Pre-Pass Re-Grounding    ← re-inject constraints per iteration
    +
State Lives on Disk      ← persist progress across sessions
    +
Initializer Agent        ← completion criteria as a registry
    +
Autonomous Review Loop   ← inner loop without human bottleneck
    +
Reasoning Sandwich       ← right compute per phase
    +
Garbage Collection       ← background entropy management
```

Each pattern addresses a different failure mode. Adding them incrementally — in response to observed failures — is the application of the foundational principle.

---

**Back to:** [04 — Agent Topology Patterns](./04-topology.md)

**See also:** [Loop vs Harness Engineering](../../guides/loop-vs-harness.md) · [Human On the Loop](../../guides/human-on-the-loop.md) · [HDD vs LLMDD](../../guides/hdd-vs-ldd.md)
