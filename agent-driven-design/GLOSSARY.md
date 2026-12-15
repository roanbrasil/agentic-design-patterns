# Glossary

Core vocabulary for Agent-Driven Design. Where a concept maps to an existing DDD term, the mapping is noted — but the ADD definition stands on its own.

---

## Agent

The fundamental unit of composition in ADD. An agent is always `Model + Harness`. Neither part alone constitutes an agent.

---

## Model

The LLM inside an agent. Responsible for reasoning, language understanding, generation, and judgment. Operates exclusively within its context window. Has no direct access to tools, memory, or other agents — only what the Harness provides.

---

## Harness

All the code surrounding the Model. Responsible for constructing context, defining and executing tools, parsing outputs, managing state, routing, and observability. Does not reason about domain problems. Does not substitute for Model capability.

---

## Agent Context Boundary

The conceptual limit of what an agent knows, can do, and owns. Within the boundary, vocabulary and tools have precise meaning. Crossing the boundary requires explicit translation.

*DDD analog: Bounded Context*

---

## Agent Contract

The formal interface of an agent: the input schema it accepts and the output schema it produces. Defined and maintained by the Harness. Versioned independently of the Model.

*DDD analog: Ubiquitous Language — the shared vocabulary made explicit at the boundary*

---

## Agent Topology

The arrangement of agents in a system: how they connect, who orchestrates whom, and how information flows. Common topologies: Pipeline, Hierarchical, Event-Driven (Mesh), and Specialist Pool.

*DDD analog: Context Map*

---

## Pipeline Topology

Agents arranged in sequence. Each agent processes and passes its output to the next. Simple, predictable, and appropriate when tasks are naturally sequential and each step depends on the prior. The simplest topology — prefer it when it fits.

---

## Hierarchical Topology

One Orchestrator agent coordinates multiple Worker agents. The Orchestrator reasons about task decomposition and result assembly; Workers execute focused sub-tasks within their own context boundaries. The Orchestrator is a Universal Agent; Workers are Conditional Agents.

---

## Event-Driven (Mesh) Topology

Agents communicate through events, passing work based on capability rather than hierarchy. No single coordinator — routing is dynamic. Adds significant coordination and observability complexity; use sparingly and only when routing cannot be predetermined.

---

## Specialist Pool Topology

Multiple specialist agents each scoped to a distinct domain, fronted by a Router. The Router directs incoming work to the appropriate specialist. The Router should be deterministic code when routing criteria are structural; an LLM router is only justified when routing requires content-level judgment.

---

## Context Translation

The deliberate process of converting data or instructions from one agent's vocabulary into another's. Always the Harness's responsibility. Never done implicitly or through natural language alone.

*DDD analog: Anti-Corruption Layer*

---

## Tool

A capability made available to the Model by the Harness. The Model requests tool execution; the Harness executes it. The Model never executes tools directly.

*DDD analog: Domain Service*

---

## Memory Store

Persistent or session-scoped storage that the Harness reads from and writes to on behalf of the Model. Types include episodic (interaction history), semantic (embeddings / vector retrieval), and working (short-term, scoped to a task).

*DDD analog: Repository*

---

## Orchestrator

An agent whose primary responsibility is coordinating other agents: decomposing tasks, routing work, and assembling results. Does not do domain work itself.

---

## Worker

An agent that executes a focused sub-task delegated by an Orchestrator. Has a narrow context boundary and a well-defined contract.

---

## Agent Cluster

A group of agents that together fulfill a coherent capability — typically one Orchestrator and its Workers. Treated as a unit from outside the cluster.

*DDD analog: Aggregate*

---

## Handoff

The act of one agent completing its work and passing control or data to another. A handoff crosses an Agent Context Boundary and must go through a defined contract, not informal natural language.

*DDD analog: Domain Event*

---

## Universal Agent

An agent that participates in every execution path. Load-bearing. Removing it causes system failure. Requires high reliability design in the Harness (retries, fallbacks, circuit breakers).

---

## Conditional Agent

An agent activated by context, not always in the execution path. Enhancement rather than load-bearing. Can fail without breaking the system; failure degrades quality, not availability.

---

## Attention Dilution

Degradation in Model output quality caused by a context window that contains too much irrelevant or loosely related information. A primary motivation for Agent Context Boundaries and focused tool surfaces.

---

## Prompt Schema

The structured template the Harness uses to construct the Model's context. Part of the Agent Contract. Changes to the prompt schema are versioned changes to the agent's interface.

---

## Infra

Everything that serves the Harness without reasoning about domain problems. Includes vector databases, queues, execution environments, HTTP clients, and logging infrastructure. The Harness depends on Infra through interfaces; Infra does not contain agent logic.

---

## God Agent

Anti-pattern. A single agent with an unbounded context, a large mixed tool surface, and multiple unrelated objectives. The agentic equivalent of a god class. Symptoms: long system prompts with conditional sections, mixed tool domains, difficulty writing evals.

---

## Loop Engineering

The discipline of designing the internal behavior of an agentic loop: what the agent does per iteration, what triggers the next cycle, what constitutes completion, and how the loop responds to failures. Loop Engineering produces four explicit decisions:

1. **Action schema** — the structure of what the agent does on each iteration (single tool call, multi-step reasoning, structured output)
2. **Iteration triggers** — what signals the Harness to start the next cycle (tool result, event, timeout, external callback)
3. **Completion criteria** — the specific, measurable conditions under which the loop exits successfully (not "when done" — a rubric with checkable properties)
4. **Failure handling** — how the loop responds when a tool fails, a model call errors, or no progress is detected

Loop Engineering is a Harness concern — the loop is always code. But it is a distinct design layer from the rest of the Harness: it sits at the boundary between the Harness and the Model, and its decisions directly shape Model behavior.

*See: [Loop vs Harness Engineering](guides/loop-vs-harness.md)*

---

## Harness Engineering

The discipline of designing the infrastructure that surrounds and enables agentic loops: tool routing and credential management, memory and context management, input/output pipelines, observability, error handling, and security. Harness Engineering produces a production-ready agent — one that is resilient, observable, and trustworthy — as distinct from a working prototype.

Where Loop Engineering asks "what does the agent do and when does it stop?", Harness Engineering asks "what access does it have and how does it operate safely at scale?"

*See: [Loop vs Harness Engineering](guides/loop-vs-harness.md)*

---

## Harness-Driven Design (HDD)

A design strategy where improvements to an agent are made by changing the Harness — prompts, tools, context construction, routing, memory — while keeping the Model constant. HDD is the default approach: most agent failures are Harness failures, and Harness changes are faster, cheaper, and more reversible than Model changes.

*See: [HDD vs LLMDD](guides/hdd-vs-ldd.md)*

---

## On the Loop

A human positioning strategy where the practitioner designs and continuously improves the harness that governs agent behavior, rather than inspecting every artifact the agent produces. Contrasts with *In the Loop* (inspecting each output) and *Out of the Loop* (fully automated, no oversight). On the Loop is the recommended default for production agent systems.

*See: [Human On the Loop](guides/human-on-the-loop.md)*

---

## In the Loop

A human positioning strategy where the practitioner manually inspects and approves each artifact an agent produces before it proceeds. Creates a bottleneck when agents produce faster than humans can review. Appropriate for high-stakes, low-volume tasks; not sustainable at production scale.

*See: [Human On the Loop](guides/human-on-the-loop.md)*

---

## Out of the Loop

A human positioning strategy where the agent handles all implementation details autonomously, with the human only specifying outcomes. Also called "vibe coding." Risks: code entropy, undetected architectural drift, agents spiraling in resource consumption. Requires a mature harness to be safe.

*See: [Human On the Loop](guides/human-on-the-loop.md)*

---

## Agentic Flywheel

A self-improving cycle where agents evaluate their own loop performance, propose improvements to the harness, and submit them for human review. High-confidence improvements can be auto-approved. Over time the system converges toward reliability without requiring constant human intervention. The human remains *on the loop* as the final arbiter.

*See: [Human On the Loop](guides/human-on-the-loop.md)*

---

## AGENTS.md

A convention for a README file placed at the repository root and written specifically for AI agents rather than human developers. Contains build steps, testing commands, coding conventions, architectural constraints, and common pitfalls. Unlike static documentation, AGENTS.md functions as living feedback infrastructure: it is updated whenever an agent fails or struggles. Serves as the entry point for Progressive Disclosure.

---

## Mechanical Enforcement

A Harness Engineering pattern where architectural rules are encoded into automated tooling — custom linters, structural tests, CI/CD checks — rather than expressed as natural language instructions in a prompt. When the agent violates a rule, it receives an immediate, deterministic error. Advanced variant: the error message simultaneously flags the violation and provides remediation instructions, teaching the agent during execution.

---

## Progressive Disclosure

A context management pattern where project guidelines, documentation, and files are organized into a navigational hierarchy. The agent pulls relevant context on demand rather than receiving a monolithic instruction set upfront. Reduces attention dilution and prevents context overflow in long-running tasks. AGENTS.md serves as the entry point.

---

## Pre-Pass Re-Grounding

A loop pattern where the Harness re-injects the current architectural constraints, objectives, and task state at the start of each sub-task iteration. Prevents the agent from losing sight of its goal across long loops with many steps. Analogous to Iteration Triggers but focused on context coherence rather than cycle timing.

---

## Reasoning Sandwich

A resource allocation pattern where the Harness assigns high-compute model calls to the planning phase and the verification phase, and a standard-compute model call to the implementation phase. Optimizes the cost-to-accuracy ratio by concentrating compute where judgment matters most (deciding what to do and checking whether it was done correctly) and reducing it where execution is more mechanical.

---

## Attended Parallelization

A mode of operating multiple simultaneous agent sessions (typically 3–10) where the practitioner actively switches context between sessions, monitors progress, and intervenes early when an agent drifts. High cognitive load. Appropriate when harnesses are not yet mature enough for unattended operation.

---

## Unattended Parallelization

A mode of operating agent sessions where the practitioner posts tasks and disengages; agents proceed autonomously through CI/CD pipelines, and the practitioner re-enters only at the review stage. Requires mature harnesses, tight tooling integration, and reliable stopping conditions. The production model for high-throughput engineering teams.

---

## LLM-Driven Design (LLMDD)

A design strategy where improvements to an agent are made by changing the Model — selecting a better base model or fine-tuning — while keeping the Harness constant. LLMDD is applied only after HDD has been exhausted and evals confirm the failure is in the Model's reasoning, not in the context it receives.

*See: [HDD vs LLMDD](guides/hdd-vs-ldd.md)*
