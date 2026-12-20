# Agentic Design Patterns

[![daath.ai](img/daath.webp)](https://daath.ai) [Developed by daath.ai](https://daath.ai) · [Releases](https://github.com/roanbrasil/agentic-design-patterns/releases) · [Tags](https://github.com/roanbrasil/agentic-design-patterns/tags)

Try [Contract Net](patterns/integration/coordination/contract-net.md) offline with `python3 samples/python/coordination/contract_net.py`. Compare two agents on identical inputs and see how verified results change who gets the next task.

> A unified, framework-agnostic catalog of **51 design patterns** and architectural methodology for building reliable AI agent systems — uniting **Agent-Driven Design (ADD)**, **Agents Integration Patterns**, **Cognitive & Reasoning Patterns**, and **Operational & Governance Patterns** with runnable multi-language code.

[![CI](https://github.com/roanbrasil/agentic-design-patterns/actions/workflows/ci.yml/badge.svg)](https://github.com/roanbrasil/agentic-design-patterns/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/Docs-GitHub%20Pages-2e7d32.svg)](https://roanbrasil.github.io/agentic-design-patterns/)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Contributions Welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## Repository Architecture

This repository consolidates two complementary layers of agentic systems engineering into one navigable reference:

```text
agentic-design-patterns/
├── agent-driven-design/       # Conceptual framework (Model + Harness, HDD vs LLMDD, Fraud Agent v1→v3, RAG, Memory, Evals, Observability)
├── patterns/
│   ├── integration/                 # 40 Agents Integration Patterns across 9 categories (EIP for the agentic era)
│   ├── cognitive/                   # 4 Cognitive & Reasoning Patterns (Planning, Reasoning Techniques, Learning & Adaptation, Exploration & Discovery)
│   ├── operations/                  # 7 Operational & Governance Patterns (HITL, Resource-Aware Optimization, Goal Monitoring, Prioritization, AI Gateway, Policy-as-Code, Declarative UI)
│   ├── ARCHITECTURE-DESIGN-GUIDE.md # Step-by-step guide: Level 1 (Simple) → Level 2 (Medium) → Level 3 (Advanced Multi-Agent) from requirements
│   ├── RAG-AND-CONTEXT-GUIDE.md     # Vector RAG vs Hybrid RAG vs GraphRAG vs Context Injection + Chunking Strategies
│   ├── AGENTICOPS-GUIDE.md          # AgenticOps lifecycle: immutable release bundles, CI eval gates, FinOps, SLOs, kill-switches & replay
│   ├── PRODUCTION-PLAYBOOK.md       # SLM vs Frontier, Orchestration Tax, AI FinOps, Specs as Leverage, Scaling without Lock-In, ROI & Readiness
│   ├── FORCES.md                    # Shared vocabulary of 16 design tensions (F1–F16)
│   ├── FAILURE-MAP.md               # 14 empirical MAST failure modes + OWASP Agentic Top 10 (2026) mapped to mitigating patterns
│   ├── GOVERNANCE-STANDARDS.md      # ISO/IEC 42001, 23894, 27001, 42005, NIST AI RMF, EU AI Act, MITRE ATLAS & SOC 2 crosswalk
│   ├── ZERO-TRUST-SECURITY-GUIDE.md # BIC model, Atomic Privileges, Effective Authority, Zero Trust (NIST 800-207), 7-Level Autonomy & SIEM logging
│   ├── AI-THREAT-MODELING-GUIDE.md  # Probabilistic threat modeling: 6 AI trust boundaries, Capability-Risk Curve, multimodal surfaces & operator decay
│   └── TRANSPORT.md                 # Transport layer guide (HTTP/2, HTTP/3/QUIC, WebSocket, gRPC, Kafka, Iggy, Chaski, NATS, RabbitMQ)
└── samples/                         # Runnable implementations in Python (51 patterns), Java, TypeScript, C#, Rust, and Go
```

| Layer | Where to start | Core question answered |
|---|---|---|
| **Start Here (Architecture Guide)** | [`patterns/ARCHITECTURE-DESIGN-GUIDE.md`](patterns/ARCHITECTURE-DESIGN-GUIDE.md) · [`RAG-AND-CONTEXT-GUIDE.md`](patterns/RAG-AND-CONTEXT-GUIDE.md) | *How do I design an agentic system from requirements (Simple → Medium → Advanced)? Vector RAG vs. GraphRAG vs. Context Injection?* |
| **Methodology (ADD)** | [`agent-driven-design/README.md`](agent-driven-design/README.md) | *What belongs in the Model vs. the Harness? Where are agent boundaries? When do you do HDD vs. LLMDD?* |
| **Domain boundaries (ADDD)** | [Agentic Domain-Driven Design](agentic-domain-driven-design/README.md) | *Who owns each decision, and what can agents propose across contexts?* |
| **Integration Patterns (40)** | [`patterns/integration/README.md`](patterns/integration/README.md) | *How do agents communicate, discover, route, coordinate, isolate, attest, guard, eval, and recover across MCP and A2A?* |
| **Cognitive Patterns (4)** | [`patterns/cognitive/`](patterns/cognitive/planning.md) | *How do agents plan, allocate inference-time reasoning compute, learn from feedback, and explore open domains?* |
| **Operational & Governance (7)** | [`patterns/operations/`](patterns/operations/ai-gateway.md) · [`AGENTICOPS-GUIDE.md`](patterns/AGENTICOPS-GUIDE.md) · [`GOVERNANCE-STANDARDS.md`](patterns/GOVERNANCE-STANDARDS.md) | *How do you operate and govern agents in production (AgenticOps, AI Gateways, Policy-as-Code, ISO 42001/27001, HITL, A2UI/AG-UI, FinOps)?* |
| **Reference System & Code** | [`agent-driven-design/reference/`](agent-driven-design/reference/README.md) · [`samples/`](samples/README.md) | *How does this actually run in Python, Java, TypeScript, C#, Rust, and Go?* |

---

## Why This Exists

In 2003, Gregor Hohpe and Bobby Woolf published *Enterprise Integration Patterns* — a vocabulary of 65 named patterns that gave architects a shared language for connecting distributed systems. In 2004, Eric Evans published *Domain-Driven Design* — a conceptual framework for drawing system boundaries around domain complexity.

In 2025–2026, we are building a new class of distributed systems: **autonomous AI agents and multi-agent networks** communicating through [Model Context Protocol (MCP)](https://modelcontextprotocol.io) and [Agent-to-Agent (A2A)](https://a2a-protocol.org), orchestrated by frameworks like LangGraph, AutoGen, CrewAI, Google ADK, and Spring AI.

Yet teams still reinvent patterns with different names, debate the same trade-offs without shared vocabulary, and conflate Model problems with Harness problems.

**This repository fills that gap.**

It synthesizes and extends:
- *Enterprise Integration Patterns* (Hohpe & Woolf, 2003)
- *Agentic Design Patterns* (Antonio Gulli, 2025) — all 21 chapters mapped in [`COMPARISON.md`](COMPARISON.md)
- [**Agent-Driven Design (ADD)**](agent-driven-design/README.md) — `Agent = Model + Harness`, `HDD vs LLMDD`, and full Fraud Detection reference application
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) (HumanLayer, 2025)
- Google's A2A protocol specification & Anthropic's MCP specification (v2025-11-25)
- Empirical multi-agent failure research: **MAST** (Cemri et al., NeurIPS 2025) and **SHIELDA** (2025)

---

## The Protocol Foundation

Before patterns, the two protocols that define the integration surface of modern agent systems:

### Model Context Protocol (MCP) — Vertical Integration
> *"The USB-C port for AI"*

MCP (Anthropic, 2024) is built on JSON-RPC 2.0, inspired by the Language Server Protocol. It standardizes how agents connect **downward** to tools, data sources, and resources.

![MCP Protocol](img/mcp.png)

**What MCP provides:** Tool invocation, resource access, prompt templates, sampling.

### Agent-to-Agent (A2A) — Horizontal Integration
> *"The HTTP for agents"*

A2A (Google, April 2025) enables agents to discover and delegate tasks to **other agents** without exposing internal state, memory, or tools. Discovery happens through **Agent Cards** — capability manifests served at `/.well-known/agent.json`.

![A2A Protocol](img/a2a.png)

**What A2A provides:** Agent discovery, task delegation, capability negotiation, multi-framework interoperability.

### The Complementary Axis & Full 2026 Protocol Stack

Both MCP and A2A co-exist under the Linux Foundation's Agentic AI Foundation (AAIF). In 2025–2026, two additional protocol axes emerged to complete the full agentic stack:

- **Vertical ↑ (Agent ⇄ User Interface):** **AG-UI** (*Agent-User Interaction Protocol* — real-time event streaming over SSE/WebSocket) and **A2UI** (*Google Agent-to-User Interface*, Apache 2.0 — declarative JSON mapped to pre-approved native UI component catalogs without raw HTML/JS/XSS), complemented by sandboxed **MCP Apps**. See [Declarative Generative UI](patterns/operations/declarative-generative-ui.md).
- **Transactional (Agentic Commerce & Payments):** **UCP / ACP** (*Universal / Agentic Commerce Protocols*) for standardized discovery/checkout and **AP2** (*Agent Payments Protocol*) for cryptographic human consent and spending guardrails.

![The Agentic Protocol Stack (2026) — MCP downward to tools/MCP Apps, A2A horizontally to peer agents, AG-UI and A2UI upward to user interfaces, and UCP/AP2 to commerce and payments](img/protocol-stack-2026.png)

### Linux Foundation AAIF Open Stack Recommendations

The [**Agentic AI Foundation (AAIF)**](https://aaif.io) (Linux Foundation, founded Dec 2025 by AWS, Anthropic, Block, Bloomberg, Cloudflare, Google, Microsoft, and OpenAI) governs the vendor-neutral "Internet of Agents" stack. Every AAIF project maps directly to patterns in this catalog:

| AAIF Project | Role in the Open Stack | Corresponding Patterns in This Catalog |
|---|---|---|
| **MCP** | Vertical Agent ⇄ Tools & Data (+ MCP Apps) | [Tool Provider](patterns/integration/context/tool-provider.md), [Context Injection](patterns/integration/context/context-injection.md) |
| **A2A** | Horizontal Agent ⇄ Agent discovery & delegation | [Agent Card Registry](patterns/integration/discovery/agent-card-registry.md), [Peer-to-Peer Delegation](patterns/integration/coordination/peer-to-peer-delegation.md) |
| **AGENTS.md** | Standardized repo-level instructions ("README for agents") | [`AGENTS.md`](AGENTS.md), [Progressive Skill & Tool Disclosure](patterns/integration/context/progressive-skill-disclosure.md) |
| **Agent Skills (`SKILL.md`)** | Portable progressive-disclosure skills (`description` ≤ 1024 chars + `scripts/`) | [Progressive Skill & Tool Disclosure](patterns/integration/context/progressive-skill-disclosure.md) |
| **agentgateway / Agent Router** | Envoy-based open AI Gateway & multi-provider routing | [AI Gateway](patterns/operations/ai-gateway.md), [Resource-Aware Optimization](patterns/operations/resource-aware-optimization.md) |
| **Open Responses** | Vendor-neutral LLM response API format | [AI Gateway](patterns/operations/ai-gateway.md) (prevents provider lock-in) |
| **OpenSandbox** | Neutral isolated execution environment for agent code & tools | [Execution Sandbox](patterns/integration/security/execution-sandbox.md) |
| **OpenEnv** | Standardized agent training & evaluation environments | [Trajectory & Red-Team Eval Gate](patterns/integration/evaluation/trajectory-redteam-eval.md) |
| **goose** | Local-first open-source modular agent runtime | [Agent-Driven Design (ADD)](agent-driven-design/README.md) Harness architecture |

![Complementary Axis — A2A horizontal, MCP vertical](img/complementary-axis.png)

> **Security Note:** Combining A2A and MCP introduces compounded risks — confusion, downgrade, and relay-abuse attacks arise because the two protocols operate under different trust assumptions. See [Security Patterns](#-security-patterns). (arXiv:2505.03864, arXiv:2602.11327)

---

## Two Engineering Disciplines

Building reliable agent systems requires two distinct disciplines that are easy to conflate but must be designed separately:

| Discipline | Focus | Core question | Failure symptom |
|---|---|---|---|
| **Loop Engineering** | The iterative cycle an agent runs toward its goal | What does the agent do each pass, and when does it stop? | Runaway loops, premature stops, stalling |
| **Harness Engineering** | Everything surrounding the agent — scaffolding, plumbing, infrastructure | What can the agent access, and how does it operate safely? | Production crashes, invisible failures, unrecoverable errors |

**Loop Engineering** designs what happens *inside* each iteration: what tools are called, how progress is evaluated, what triggers the next cycle, and — most critically — the **completion criteria**. Vague exit conditions are the leading cause of loop failure: "the report is written" is not a criterion; "the report contains an executive summary, three supporting sections each with at least two data citations, and passes a relevance check" is.

**Harness Engineering** designs what happens *around* the loop: tool routing and credential management, memory and context handoffs, output pipelines, observability, error recovery, and security. A common failure mode is **context pollution** — accumulated errors and irrelevant information passing between sessions without pruning, degrading later iterations.

### Pattern alignment

| Loop Engineering patterns | Harness Engineering patterns |
|---|---|
| Reflection Loop, LLM-as-Judge, Ensemble Judge | Checkpoint & Resume, Circuit Breaker, Dead Letter Agent |
| Orchestrator, Choreography, Saga | Exception Handler Chain, Idempotent Agent, Trust Boundary |
| Content-Based Router, Pipeline | Blackboard, Context Injection, Tool Provider |

> **Build sequence:** establish the loop first (iteration logic, completion signal, basic failure handling), test with simplified inputs until behavior stabilizes, then add the harness. Building both together makes failures harder to attribute — did the wrong output come from faulty iteration logic or unsanitized tool data?

*Source: MindStudio (2025). [Loop Engineering vs Harness Engineering](https://www.mindstudio.ai/blog/loop-engineering-vs-harness-engineering) and [What is Harness Engineering?](https://www.mindstudio.ai/blog/what-is-harness-engineering-ai-coding)*

---

## How to Read These Patterns

Each pattern follows this structure:

| Field | Description |
|---|---|
| **Intent** | One-sentence purpose |
| **Problem** | What forces this pattern resolves |
| **Solution** | The structural approach |
| **Diagram** | Visual representation |
| **Consequences** | Trade-offs (forces resolved vs. introduced) |
| **Known Uses** | Where this appears in production systems |
| **Related Patterns** | What to use before/after/instead |

---

## Pattern Catalog

### 🔌 Messaging Patterns

These patterns govern how agents exchange information.

---

#### 1. Direct Message

**Intent:** Send a task from one agent to exactly one other agent through a point-to-point channel.

**Problem:** An agent needs to delegate a specific subtask to another agent with known capabilities, without broadcasting to others.

**Solution:** Establish a dedicated channel between two agents. The sender pushes a structured message (task + context) to the receiver's endpoint. The receiver acknowledges receipt and returns a result.

![Direct Message — Agent A sends Task Request to Agent B and receives Task Result](img/direct-message.png)

**Consequences:**
- ✅ Simple, predictable, easy to trace
- ✅ Low latency — no intermediary
- ❌ Tight coupling — sender must know receiver's address
- ❌ No load balancing or failover without additional infrastructure

**Known Uses:** A2A task delegation, LangGraph node-to-node edges, tool calls in ReAct agents.

**Related Patterns:** [Agent Card Registry](#4-agent-card-registry) (for discovery), [Supervised Delegation](#11-supervised-delegation) (for reliability).

See full pattern: [patterns/integration/messaging/direct-message.md](patterns/integration/messaging/direct-message.md)

---

#### 2. Broadcast Message

**Intent:** Send information from one agent to all interested agents simultaneously without knowing who they are.

**Problem:** An agent produces information (an observation, a state change, a completed subtask result) that multiple downstream agents need to act upon.

**Solution:** Publish the message to a shared channel or topic. Interested agents subscribe and react independently. The publisher has no knowledge of subscribers.

![Broadcast Message — Agent A (Publisher) publishes to Agent B, Agent C, and Agent D simultaneously](img/broadcast-message.png)

**Consequences:**
- ✅ Decoupled — publisher unaware of subscribers
- ✅ Easily extensible — add agents without modifying publisher
- ❌ No delivery guarantee without infrastructure
- ❌ Risk of message storms if subscribers produce new messages

**Known Uses:** Event-driven CrewAI flows, AutoGen group chat broadcasts, Kafka-backed agent pipelines.

**Related Patterns:** [Scatter-Gather](#9-scatter-gather) (when you need results back), [Choreography](#13-choreography) (event-driven coordination).

See full pattern: [patterns/integration/messaging/broadcast-message.md](patterns/integration/messaging/broadcast-message.md)

---

#### 3. Blackboard

**Intent:** Share a structured, mutable context space that multiple agents read from and write to asynchronously.

**Problem:** Multiple agents work on parts of the same problem. No single agent has the full picture, but they all need to read each other's intermediate results.

**Solution:** Maintain a shared "blackboard" — a structured key-value or document store. Agents read relevant state, contribute their results, and observe changes. An optional controller monitors the blackboard and triggers agents when relevant conditions are met.

![Blackboard — shared context space read and written concurrently by Agent A, Agent B, and Agent C](img/blackboard-shared-context.png)

**Consequences:**
- ✅ Natural for parallel, loosely-coupled agents
- ✅ Agents contribute at their own pace
- ❌ Requires conflict resolution when agents write to same key
- ❌ Hard to reason about causality without event ordering

**Known Uses:** AutoGen shared memory, multi-agent research workflows (e.g., multi-agent RAG with shared document store).

**Related Patterns:** [Context Injection](#6-context-injection) (for read-only context), [Orchestrator](#12-orchestrator) (for centralized control).

See full pattern: [patterns/integration/messaging/blackboard.md](patterns/integration/messaging/blackboard.md)

---

### 🗺️ Discovery Patterns

How agents find each other without hardcoded addresses.

---

#### 4. Agent Card Registry

**Intent:** Allow agents to advertise their capabilities and be discovered by other agents at runtime without prior configuration.

**Problem:** In a dynamic multi-agent system, you cannot hardcode which agent handles which task. New agents join the system, capabilities change, and routing decisions need to happen at runtime.

**Solution:** Each agent publishes an **Agent Card** — a structured capability manifest — at a well-known endpoint (`/.well-known/agent.json`). A registry (or peer-to-peer discovery) indexes these cards. Agents query the registry for capabilities they need, then establish direct connections.

![Agent Card Registry — Agent A queries registry for capability, discovers Agent B via Agent Cards, then connects directly](img/agent-card.png)

**Consequences:**
- ✅ Dynamic composition — agents join/leave without reconfiguration
- ✅ Capability-based routing
- ❌ Registry becomes a single point of failure
- ❌ Stale cards if agents don't update their capabilities

**Known Uses:** A2A Agent Cards specification, AWS Bedrock Agent Aliases, Azure AI Foundry agent catalog.

**Related Patterns:** [Content-Based Router](#8-content-based-router) (routing after discovery), [Agent Proxy](#5-agent-proxy) (abstraction layer).

See full pattern: [patterns/integration/discovery/agent-card-registry.md](patterns/integration/discovery/agent-card-registry.md)

---

#### 5. Agent Proxy

**Intent:** Provide a stable interface to an agent (or group of agents) while hiding implementation details, protocol differences, or versioning.

**Problem:** Consumers of an agent's capabilities should not need to know whether the agent is a single LLM call, a sub-graph of agents, an external API, or which protocol it speaks.

**Solution:** Introduce a proxy agent that presents a uniform interface. The proxy translates protocols (e.g., A2A ↔ MCP), routes to appropriate backend agents, and handles versioning.

![Agent Proxy — Consumer Agent sends A2A to Agent Proxy, which forwards via A2A, MCP, or REST to backend agents](img/agent-proxy.png)

**Consequences:**
- ✅ Decouples consumers from implementation
- ✅ Enables A/B testing and gradual migration
- ❌ Adds a network hop and latency
- ❌ Proxy becomes a bottleneck if not stateless

**Known Uses:** LangGraph remote agent nodes, API gateway patterns for agent endpoints, MCP proxy servers.

**Related Patterns:** [Agent Card Registry](#4-agent-card-registry), [Circuit Breaker](#16-circuit-breaker).

See full pattern: [patterns/integration/discovery/agent-proxy.md](patterns/integration/discovery/agent-proxy.md)

---

#### 25. Broker

**Intent:** Dynamically match tasks to capability providers at runtime by selecting the best available candidate based on quality scores and load — going beyond a static registry lookup to active routing.

**Problem:** A static registry returns all agents with a matching capability but does not answer: *which one should I call right now?* When multiple providers exist, selection logic (load balancing, quality routing, version preference) gets duplicated across every caller.

**Solution:** A **broker** maintains a registry of providers with declared capabilities and quality scores. On each task, it filters by capability, ranks by score and load, routes to the best candidate, and updates scores based on outcomes. Callers express *what* they need; the broker decides *who* delivers it.

**Consequences:**
- ✅ Callers decoupled from specific provider instances
- ✅ Quality-aware routing improves average answer quality
- ❌ Broker is a single point of failure and potential bottleneck
- ❌ Quality scores require outcome feedback — adds instrumentation

**Known Uses:** MCP multi-server capability selection, LangChain tool selection (LLM-driven broker), Buschmann POSA1 Broker pattern, AWS API Gateway routing.

**Related Patterns:** [Agent Card Registry](#4-agent-card-registry) (passive lookup; Broker is the active selector built on top of it), [Circuit Breaker](#18-circuit-breaker) (Broker excludes providers the breaker has opened), [Content-Based Router](#8-content-based-router) (routes by task content; Broker routes by provider quality).

See full pattern: [patterns/integration/discovery/broker.md](patterns/integration/discovery/broker.md)

---

### ⚡ Context Patterns

How agents share, inject, and manage contextual information — inspired by MCP primitives.

---

#### 6. Context Injection

**Intent:** Supply an agent with relevant external context (documents, database records, user state) before it reasons, without the agent needing to fetch it.

**Problem:** An agent's reasoning quality depends on context. Requiring agents to actively fetch every piece of context they need is slow, couples them to data sources, and often exceeds context window limits.

**Solution:** Before invoking an agent, a host or orchestrator retrieves relevant context from data sources (via MCP Resources) and injects it into the agent's prompt or message. The agent reasons over pre-assembled context.

![Context Injection — MCP Resources feed into Context Assembler inside Host, which injects context into Agent before reasoning](img/context-injection.png)

**Consequences:**
- ✅ Agents stay stateless and focused on reasoning
- ✅ Context is controlled and auditable
- ❌ Host must know what context is relevant (retrieval quality matters)
- ❌ Large contexts consume tokens; retrieval must be precise

**Known Uses:** RAG pipelines, Anthropic's contextual retrieval, MCP Resources in Claude Desktop.

**Related Patterns:** [Blackboard](#3-blackboard) (shared mutable context), [Tool Provider](#7-tool-provider) (active tool use vs. passive injection).

See full pattern: [patterns/integration/context/context-injection.md](patterns/integration/context/context-injection.md)

---

#### 7. Tool Provider

**Intent:** Expose capabilities (functions, APIs, data queries) to agents as invocable tools through a standardized interface.

**Problem:** Agents need to take actions in the world — query databases, call APIs, execute code, search the web. Hardcoding these capabilities into agents makes them brittle and non-reusable.

**Solution:** Wrap capabilities as MCP Tools with structured schemas. Agents discover available tools via the MCP `tools/list` endpoint and invoke them via `tools/call`. The tool provider handles execution and returns structured results.

![Tool Provider — Agent issues tools/list and tools/call to MCP Tool Server exposing search_web, query_db, and run_code](img/tool-provider.png)

**Consequences:**
- ✅ Agents are decoupled from specific tool implementations
- ✅ Tools can be versioned, replaced, or mocked independently
- ❌ Tool schemas must be well-designed; poor schemas confuse LLMs
- ❌ Tool explosion — too many tools degrades agent performance

**Known Uses:** MCP Tool Servers, LangChain Tools, OpenAI Function Calling.

**Related Patterns:** [Context Injection](#6-context-injection), [Least-Privilege Tool Scope](#18-least-privilege-tool-scope).

See full pattern: [patterns/integration/context/tool-provider.md](patterns/integration/context/tool-provider.md)

---

### 🔀 Routing Patterns

How tasks are distributed across agents.

---

#### 8. Content-Based Router

**Intent:** Route an incoming task to the appropriate agent based on the content, type, or attributes of the task itself.

**Problem:** A system receives diverse tasks that require different specialized agents. A human (or caller) should not need to know which agent handles which type of task.

**Solution:** A router agent examines the content, metadata, or intent of each incoming task and forwards it to the appropriate specialist agent. The router may use LLM-based intent classification, rule-based matching, or embedding similarity.

![Content-Based Router — Incoming Task enters Router Agent (LLM classifier), routed to Coding Agent, Research Agent, or Data Agent](img/content-based-router.png)

**Consequences:**
- ✅ Single entry point for callers
- ✅ Specialists can evolve independently
- ❌ Router is a bottleneck and single point of failure
- ❌ Classification errors misroute tasks

**Known Uses:** AWS Bedrock Supervisor mode, LangGraph conditional edges, semantic routing in CrewAI.

**Related Patterns:** [Orchestrator](#12-orchestrator) (when routing is just the first step of coordination), [Agent Card Registry](#4-agent-card-registry) (capability-based routing).

See full pattern: [patterns/integration/routing/content-based-router.md](patterns/integration/routing/content-based-router.md)

---

#### 9. Scatter-Gather

**Intent:** Send the same task to multiple agents in parallel, then aggregate their responses into a single coherent result.

**Problem:** Complex questions benefit from multiple independent perspectives. Sequential querying is slow. The best answer may require synthesizing diverse outputs.

**Solution:** A dispatcher sends the task to N agents simultaneously. Each agent processes independently. A gatherer/aggregator waits for responses, then synthesizes them — via voting, merging, or a synthesis agent.

![Scatter-Gather — Dispatch fans out to Agent A, B, and C in parallel; all results flow into Aggregate](img/Scatter-Gather.png)

**Consequences:**
- ✅ Parallel execution reduces latency vs. sequential
- ✅ Multiple perspectives improve quality (useful for factual tasks)
- ❌ N× token cost
- ❌ Aggregation is non-trivial; requires a synthesis step

**Known Uses:** Multi-agent debate (Google DeepMind), parallel tool calls, ensemble agent evaluation.

**Related Patterns:** [Orchestrator](#12-orchestrator) (coordinates the scatter-gather), [Broadcast Message](#2-broadcast-message) (when you don't need results back).

See full pattern: [patterns/integration/routing/scatter-gather.md](patterns/integration/routing/scatter-gather.md)

---

#### 10. Pipeline

**Intent:** Pass a task through a sequence of agents, where each agent transforms or enriches the result before passing it to the next.

**Problem:** A complex task requires a series of transformations — each step depends on the previous result.

**Solution:** Chain agents as pipeline stages. The output of agent N becomes the input of agent N+1. Each agent has a focused responsibility.

![Pipeline — Input passes through Agent A (Plan), Agent B (Execute), and Agent C (Verify) to produce Output](img/pipeline.png)

**Consequences:**
- ✅ Clear separation of concerns; each agent is testable in isolation
- ✅ Easy to insert, remove, or replace stages
- ❌ Sequential — total latency = sum of all stages
- ❌ Early errors propagate through all downstream stages

**Known Uses:** LangGraph linear graphs, CrewAI sequential process, Anthropic's "prompt chaining" workflow.

**Related Patterns:** [Scatter-Gather](#9-scatter-gather) (parallelize stages when independent), [Checkpoint & Resume](#17-checkpoint--resume) (for long pipelines).

See full pattern: [patterns/integration/routing/pipeline.md](patterns/integration/routing/pipeline.md)

---

### 🎭 Coordination Patterns

How multiple agents decide who does what.

---

#### 11. Supervised Delegation

**Intent:** A supervisor agent decomposes a goal into subtasks, delegates each to a specialist agent, monitors execution, and intervenes on failure.

**Problem:** Complex goals exceed any single agent's capacity. Tasks need to be distributed, but the overall goal must remain coherent and failures must be handled.

**Solution:** The supervisor maintains the high-level plan, assigns tasks to worker agents (via Direct Message or A2A), monitors their progress, and retries, reassigns, or escalates on failure. The supervisor never executes domain tasks itself — it only coordinates.

![Supervised Delegation — Supervisor Agent decomposes goal and delegates to Worker A, Worker B, and Worker C](img/Supervised-Delegation.png)

**Consequences:**
- ✅ Clear accountability; supervisor owns the goal
- ✅ Fault tolerance — supervisor can retry or reassign
- ❌ Supervisor is a bottleneck
- ❌ Supervisor quality determines overall quality

**Known Uses:** AWS Bedrock Multi-Agent Supervisor, AutoGen GroupChatManager, LangGraph supervisor pattern.

**Related Patterns:** [Orchestrator](#12-orchestrator) (lighter-weight, no monitoring loop), [Circuit Breaker](#16-circuit-breaker) (for worker failures).

See full pattern: [patterns/integration/coordination/supervised-delegation.md](patterns/integration/coordination/supervised-delegation.md)

---

#### 12. Orchestrator

**Intent:** A central coordinator defines the execution flow, sequences agent calls, and manages state — without monitoring individual agents at runtime.

**Problem:** A workflow requires coordinating multiple agents in a defined sequence, but you need a single place that defines the execution plan and holds shared state.

**Solution:** The orchestrator holds the workflow graph. It calls agents in sequence or parallel according to the plan, passes state between steps, and handles branching logic. Unlike a supervisor, it follows a pre-defined plan rather than dynamically deciding based on monitoring.

![Orchestrator — central workflow executes step1→step2→step3 calling Agent A, Agent B, Agent C with centralized state](img/orchestrator.png)

**Consequences:**
- ✅ Predictable execution; easy to audit and test
- ✅ Centralized state management
- ❌ Orchestrator must be updated when workflow changes
- ❌ Less adaptive than choreography for dynamic scenarios

**Known Uses:** LangGraph StateGraph, Azure Semantic Kernel planners, Anthropic's "orchestrator-subagents" pattern.

**Related Patterns:** [Choreography](#13-choreography) (decentralized alternative), [Supervised Delegation](#11-supervised-delegation) (when monitoring is needed).

See full pattern: [patterns/integration/coordination/orchestrator.md](patterns/integration/coordination/orchestrator.md)

---

#### 13. Choreography

**Intent:** Agents coordinate through events without a central controller — each agent knows what to do when it receives a specific event.

**Problem:** Centralized orchestration creates bottlenecks and single points of failure. In high-scale or highly dynamic systems, you need agents to coordinate without depending on a coordinator being alive.

**Solution:** Each agent subscribes to events relevant to its role and publishes events when it completes. No agent knows the global flow — each only knows its own triggers and outputs. The workflow emerges from the interaction of locally-rational agents.

![Choreography — task_created triggers Agent A, emitting data_extracted; Agent B reacts; Agent C emits done — no central coordinator](img/coreography.png)

**Consequences:**
- ✅ Highly decoupled — agents can be developed and deployed independently
- ✅ No single point of failure
- ❌ Global workflow is implicit; hard to understand and debug
- ❌ Distributed transactions and compensation are complex

**Known Uses:** Kafka-based agent pipelines, CrewAI event-driven process, agent-based saga patterns.

**Related Patterns:** [Orchestrator](#12-orchestrator) (centralized alternative), [Dead Letter Agent](#17-dead-letter-agent) (for unhandled events).

See full pattern: [patterns/integration/coordination/choreography.md](patterns/integration/coordination/choreography.md)

---

#### 14. Peer-to-Peer Delegation (A2A)

**Intent:** An agent directly delegates a subtask to another agent through a capability-negotiated channel, without involving a central coordinator.

**Problem:** An agent discovers mid-execution that a subtask requires capabilities it does not possess. It needs to find and delegate to a capable peer without involving a supervisor.

**Solution:** Using Agent Card discovery, the agent identifies a peer with the required capability, establishes an A2A channel, sends the task, and awaits the result. The delegating agent resumes once the result is received.

![Peer-to-Peer Delegation (A2A) — Agent A discovers Agent B via registry, then delegates task directly via A2A without a central coordinator](img/peer-to-peer-delegation-a2a.png)

**Consequences:**
- ✅ No coordinator needed; scales horizontally
- ✅ Agents remain autonomous; can delegate dynamically
- ❌ Discovery overhead per delegation
- ❌ Trust must be established between every agent pair

**Known Uses:** Google A2A protocol, multi-agent Salesforce Agentforce flows.

**Related Patterns:** [Agent Card Registry](#4-agent-card-registry), [Supervised Delegation](#11-supervised-delegation) (when a supervisor should control delegation).

See full pattern: [patterns/integration/coordination/peer-to-peer-delegation.md](patterns/integration/coordination/peer-to-peer-delegation.md)

---

#### 15. Group Chat

**Intent:** Let multiple agents solve a problem or validate work by participating in a shared conversation thread, coordinated by a chat manager that decides who speaks next.

**Problem:** Some decisions require agents to react to each other, challenge claims, and converge. A fixed pipeline cannot capture this cross-talk, and parallel scatter-gather discards the back-and-forth that produces the insight.

**Solution:** A **chat manager** coordinates an accumulating conversation thread, deciding which agent responds next. The **Maker-Checker loop** is the canonical specialization: a maker proposes, a checker evaluates against acceptance criteria and either approves or returns specific feedback — the loop repeats under an iteration cap to prevent runaway threads.

![Group Chat — chat manager drives a maker-checker loop between Maker and Checker agents](img/group-chat.png)

**Consequences:**
- ✅ Captures cross-agent reasoning that pipelines and scatter-gather miss
- ✅ Single accumulating thread is transparent and auditable; ideal for human-in-the-loop
- ❌ Token cost and latency grow with turns × participants
- ❌ Flow control degrades past ~3 agents; requires iteration caps

**When to avoid:** Real-time latency budgets, when a simpler pipeline already suffices, or when the chat manager has no objective way to decide the task is complete.

**Known Uses:** Microsoft Agent Framework Group Chat / Maker-Checker, AutoGen GroupChatManager, Google DeepMind multi-agent debate.

**Related Patterns:** [Scatter-Gather](#9-scatter-gather) (parallel, no cross-talk), [Ensemble Judge](#24-ensemble-judge) (when discussion reduces to independent verdicts).

See full pattern: [patterns/integration/coordination/group-chat.md](patterns/integration/coordination/group-chat.md)

---

#### 16. Magentic Orchestration

**Intent:** Solve open-ended problems with no predetermined plan by having a manager agent build and continuously refine a **task ledger** in collaboration with specialized agents, adapting the plan as the context evolves.

**Problem:** A pre-defined plan (Orchestrator) cannot express a workflow whose very structure is unknown until work begins. Pure event-driven coordination gives no global view to reason about progress.

**Solution:** A **manager agent** maintains a *task ledger* — a living document of facts gathered, the current plan, completed steps, and open questions. It assigns tasks to specialists, incorporates their results, and **re-plans** each round. An iteration/stall limit prevents unbounded looping.

![Magentic — manager maintains task ledger, re-plans each round, dispatches to registered specialists](img/magentic.png)

**Consequences:**
- ✅ Handles open-ended goals with no upfront plan — the only pattern that does
- ✅ The task ledger keeps an emergent process inspectable
- ❌ Non-deterministic: different runs may diverge; hard to test and reproduce
- ❌ Highest operational complexity; demands strict stall/iteration limits

**When to avoid:** When the workflow can be specified in advance (use Orchestrator), regulated domains requiring reproducible runs, or when the problem decomposes into a known set of specialists.

**Known Uses:** Microsoft Magentic-One / Agent Framework, AutoGen Magentic orchestration.

**Related Patterns:** [Orchestrator](#12-orchestrator) (fixed plan; use it whenever the plan is knowable), [Supervised Delegation](#11-supervised-delegation) (monitored but pre-decomposed).

See full pattern: [patterns/integration/coordination/magentic.md](patterns/integration/coordination/magentic.md)

---

### 🛡️ Resilience Patterns

How agent systems fail gracefully and recover.

---

#### 17. Dead Letter Agent

**Intent:** Route tasks that cannot be processed (failed, unroutable, or timed out) to a dedicated agent or human for inspection and resolution.

**Problem:** In any distributed system, some messages cannot be processed. Without a safety net, failed tasks are silently dropped.

**Solution:** Any unprocessable task is forwarded to a Dead Letter Agent — typically a human-in-the-loop interface, an alert system, or a queue for manual review. The dead letter agent logs the failure, notifies operators, and optionally enables reprocessing.

![Dead Letter Agent — Agent A failure routes to Dead Letter Agent, which triggers Human review and alert queue](img/dead-letter-agent.png)

**Consequences:**
- ✅ No silent data loss
- ✅ Human-in-the-loop safety net
- ❌ Requires monitoring and human attention
- ❌ Dead letter volume is a system health signal that must be tracked

**Known Uses:** HITL patterns in Anthropic's agent cookbook, LangGraph interrupt/resume, CrewAI human-input tool.

**Related Patterns:** [Circuit Breaker](#16-circuit-breaker) (prevent cascading failures), [Checkpoint & Resume](#17-checkpoint--resume) (retry from last known state).

See full pattern: [patterns/integration/resilience/dead-letter-agent.md](patterns/integration/resilience/dead-letter-agent.md)

---

#### 18. Circuit Breaker

**Intent:** Stop making calls to a failing agent or tool, allow recovery time, and automatically resume when it becomes healthy.

**Problem:** When an agent or tool dependency fails, continued retries amplify load, cascade failures, and consume resources without producing results.

**Solution:** Wrap calls to external agents/tools with a circuit breaker. After N consecutive failures, the circuit opens — all subsequent calls fail fast without attempting the downstream call. After a timeout, a probe call tests recovery. On success, the circuit closes.

![Circuit Breaker — call enters Circuit Breaker: CLOSED passes to healthy Agent B, OPEN fast-fails, HALF-OPEN probes for recovery](img/circuit-break.png)

**Consequences:**
- ✅ Prevents cascade failures
- ✅ Fast failure gives callers a chance to try alternatives
- ❌ Requires tuning of thresholds and recovery timeouts
- ❌ False positives may block healthy agents temporarily

**Known Uses:** Spring AI resilience patterns, LangChain RetryWithError, Temporal workflow retry policies.

**Related Patterns:** [Agent Proxy](#5-agent-proxy) (circuit breaker is often implemented in the proxy), [Dead Letter Agent](#17-dead-letter-agent) (route failures).

See full pattern: [patterns/integration/resilience/circuit-breaker.md](patterns/integration/resilience/circuit-breaker.md)

---

#### 19. Checkpoint & Resume

**Intent:** Persist intermediate agent state so that long-running tasks can be paused and resumed without restarting from scratch.

**Problem:** Long agent workflows take minutes or hours. Network failures, context window limits, cost constraints, or human review requirements may interrupt execution. Restarting from zero is expensive and may produce inconsistent results.

**Solution:** After each significant step, serialize and persist the agent's state (memory, task progress, accumulated context). On failure or interruption, load the last checkpoint and resume from that point.

![Checkpoint & Resume — Step 1 → Checkpoint → Step 2 → Checkpoint → Step 3, with resume arrow on failure pointing back to last checkpoint](img/checkpoint-and-resume.png)

**Consequences:**
- ✅ Survives failures; enables long-horizon tasks
- ✅ Enables human-in-the-loop review at checkpoints
- ❌ Checkpoint storage and schema versioning complexity
- ❌ Non-idempotent operations may produce duplicates on resume

**Known Uses:** LangGraph memory/persistence (SQLite/Postgres checkpointers), AWS Step Functions for agent workflows, 12-factor-agents principle "Own your control flow."

**Related Patterns:** [Idempotent Agent](#idempotent-agent), [Dead Letter Agent](#17-dead-letter-agent).

See full pattern: [patterns/integration/resilience/checkpoint-resume.md](patterns/integration/resilience/checkpoint-resume.md)

---

### 🔐 Security Patterns

How to establish trust, limit blast radius, and detect attacks in agent networks.

---

#### 20. Least-Privilege Tool Scope

**Intent:** Grant each agent access only to the minimum set of tools and resources it needs to complete its task.

**Problem:** Agents with access to powerful tools (code execution, database writes, external APIs) can cause irreversible damage through prompt injection, misconfiguration, or bugs.

**Solution:** Define tool scopes at the MCP server level. Each agent receives a connection to an MCP server configured with only the tools relevant to its role. Scope is enforced at the MCP layer, not in the agent's prompt.

![Least-Privilege Tool Scope — Research Agent connects to read-only MCP scope (search_web, read_document); Execution Agent connects to write MCP scope (write_file, run_code)](img/least-privilege-tool-scope.png)

**Consequences:**
- ✅ Limits blast radius of compromised or confused agents
- ✅ Auditable: tool access is declared, not emergent
- ❌ Requires upfront design of tool scope per agent role
- ❌ Overly restrictive scopes block legitimate agent actions

**Known Uses:** Claude's MCP permission model, AWS IAM for agent roles, Anthropic's guidance on minimal footprint.

**Related Patterns:** [Trust Boundary](#19-trust-boundary), [Least-Privilege Tool Scope](#18-least-privilege-tool-scope).

See full pattern: [patterns/integration/security/least-privilege-tool-scope.md](patterns/integration/security/least-privilege-tool-scope.md)

---

#### 21. Trust Boundary

**Intent:** Explicitly define which agents trust which other agents, and at what level, preventing unauthorized task delegation or data access.

**Problem:** In a multi-agent system using A2A, an attacker (or a compromised agent) may attempt to impersonate a trusted agent or inject malicious tasks through agent-to-agent channels.

**Solution:** Define trust tiers explicitly. Agents verify the identity of callers via Agent Card authentication (OAuth/bearer tokens) before accepting tasks. Internal agents that call each other are in a higher trust zone than externally-facing agents.

![Trust Boundary — External requests enter Untrusted Zone, pass through Gateway Zone (authenticated A2A), and reach Trusted Zone with Core Agent A and Core Agent B](img/trust-boundary.png)

**Consequences:**
- ✅ Defense in depth — perimeter + internal trust levels
- ✅ Limits lateral movement on compromise
- ❌ Trust decisions must be updated as the system evolves
- ❌ Overly strict internal trust zones slow down legitimate agent collaboration

**Known Uses:** A2A authentication via Agent Cards, enterprise agent mesh security patterns.

**Related Patterns:** [Least-Privilege Tool Scope](#18-least-privilege-tool-scope), [Agent Proxy](#5-agent-proxy) (gateway role).

See full pattern: [patterns/integration/security/trust-boundary.md](patterns/integration/security/trust-boundary.md)

---

#### 22. Prompt Firewall

**Intent:** Inspect and sanitize content flowing into agent context to prevent prompt injection attacks from external data sources.

**Problem:** When agents process external content (web pages, user documents, API responses), adversaries can embed instructions in that content to hijack the agent's behavior — a prompt injection attack.

**Solution:** Insert a firewall layer between external data sources and agent context. The firewall uses a separate, constrained LLM (or rule-based filter) to identify and neutralize embedded instructions before the content reaches the main agent.

![Prompt Firewall — External Data (untrusted) passes through Prompt Firewall (sanitize/flag) to reach Agent Context (trusted input)](img/prompt-firewall.png)

**Consequences:**
- ✅ Reduces risk of prompt injection from external content
- ✅ Can be tuned independently of agent logic
- ❌ Firewall itself may be bypassable; not a complete solution
- ❌ Overly aggressive filtering may strip legitimate content

**Known Uses:** Invariant Labs' guardrails, NeMo Guardrails, LlamaGuard for agent pipelines.

**Related Patterns:** [Least-Privilege Tool Scope](#18-least-privilege-tool-scope), [Trust Boundary](#19-trust-boundary).

See full pattern: [patterns/integration/security/prompt-firewall.md](patterns/integration/security/prompt-firewall.md)

---

### ⚖️ Evaluation Patterns

How agents assess output quality and enforce automated quality gates.

---

#### 23. LLM-as-Judge

**Intent:** Route an agent's output through a dedicated judge agent that evaluates quality and decides whether to approve, reject, or escalate.

**Problem:** An agent produces output that may be incorrect, incomplete, or unsafe. Human review of every response is too slow and expensive. You need an automated quality gate between production and consumption.

**Solution:** A separate Judge Agent evaluates the producer's output against defined criteria and routes accordingly: approved outputs proceed; rejected outputs retry or escalate to the Dead Letter Agent.

![LLM-as-Judge — Agent A produces output, Judge Agent evaluates: APPROVED flows to next step, REJECTED triggers retry or Dead Letter Agent](img/llm-as-judge.png)

**Consequences:**
- ✅ Automated quality gate — no human review on every request
- ✅ Judge is independently tunable without changing the producer
- ❌ Extra LLM call adds latency and cost
- ❌ Judge verdicts are probabilistic — critical paths may still need human review

**Known Uses:** LangSmith evaluators, Anthropic agent cookbook, OpenAI Evals framework.

**Related Patterns:** [Ensemble Judge](#24-ensemble-judge) (more reliable multi-judge variant), [Dead Letter Agent](#17-dead-letter-agent) (escalation target for rejections).

See full pattern: [patterns/integration/evaluation/llm-as-judge.md](patterns/integration/evaluation/llm-as-judge.md)

---

#### 24. Ensemble Judge

**Intent:** Send an agent's output to multiple independent judge agents simultaneously and determine the final verdict by majority vote.

**Problem:** A single LLM judge is unreliable for high-stakes quality gates — it can be biased, inconsistent, or systematically wrong for certain output types.

**Solution:** Fan out the output to N independent judge agents in parallel, each evaluating with a specific rubric or lens (correctness, safety, relevance). Apply majority vote: ≥ M/N approvals → accepted. Disagreement triggers escalation.

![Ensemble Judge — output fans out to Judge 1, 2, and 3 in parallel; results flow into Majority Vote to produce Final Verdict](img/ensemble-judge.png)

**Consequences:**
- ✅ Significantly more reliable than single judge — systematic bias requires corrupting the majority
- ✅ Disagreement rate signals uncertainty and drives human escalation
- ❌ N× cost and latency of single LLM-as-Judge
- ❌ Majority vote can still be wrong if all judges share the same blind spot

**Known Uses:** Multi-agent debate (Google DeepMind), HELM evaluation (Stanford), Constitutional AI (Anthropic).

**Related Patterns:** [LLM-as-Judge](#21-llm-as-judge) (single-judge building block), [Scatter-Gather](#9-scatter-gather) (generic pattern this specializes).

See full pattern: [patterns/integration/evaluation/ensemble-judge.md](patterns/integration/evaluation/ensemble-judge.md)

---

#### 27. Reflection Loop

**Intent:** Generate output, evaluate it against an explicit rubric, revise based on structured critique, and repeat until criteria are met or an iteration limit is reached.

**Problem:** Single-pass generation fails complex criteria-bound tasks. The agent cannot know upfront whether its output satisfies structural, factual, or rubric requirements that are only assessable *after* generation.

**Solution:** Pair a **Generator** with a **Critic**. The Critic evaluates output against a precise rubric (not a vague "is it good?" but verifiable criteria) and returns pass/fail + structured feedback. If the output fails, the Generator revises with the critique. An **Iteration Guard** enforces a maximum cycle count; exhausted loops escalate to Dead Letter Agent.

The critical design surface is the exit condition. Vague criteria produce runaway loops or premature stops. Precise, verifiable criteria are what make the loop terminate reliably.

**Consequences:**
- ✅ Output quality improves measurably over single-pass on criteria-bound tasks
- ✅ Rubric makes quality objective and loggable — failure patterns become visible
- ❌ Each revision cycle adds latency (F1) and token cost (F3)
- ❌ Generator and Critic sharing the same base model share blind spots — correlated errors survive the loop

**Known Uses:** LangChain Self-Critique Chain, AutoGen two-agent reflection, Anthropic Constitutional AI, Self-Refine (Madaan et al., NeurIPS 2023).

**Related Patterns:** [LLM-as-Judge](#23-llm-as-judge) (the Critic role), [Ensemble Judge](#24-ensemble-judge) (use when high-confidence exit criteria are required), [Dead Letter Agent](#17-dead-letter-agent) (escalation on iteration exhaustion).

See full pattern: [patterns/integration/evaluation/reflection-loop.md](patterns/integration/evaluation/reflection-loop.md)

---

---

### 🔧 Implementation Patterns

These patterns address how individual agents are built to be robust — not how agents integrate with each other. They are prerequisites for reliable integration, not integration patterns themselves.

---

#### 25. Idempotent Agent

**Intent:** Ensure every agent action can be safely retried without causing duplicate side effects, by keying each operation on a stable identifier and skipping already-completed steps.

**Problem:** When a multi-step workflow retries a failed step, the agent cannot always know whether the previous attempt succeeded before the connection dropped. Re-executing a non-idempotent action (send email, charge payment, write record) causes duplicates and corrupts state.

**Solution:** Assign a stable idempotency key to each operation (hash of step name + run ID + inputs). Before executing, check the idempotency store; if the key exists, return the cached result. Otherwise execute, record the key and result, and return.

**Consequences:**
- ✅ Retries are safe — no duplicate side effects
- ✅ Composes cleanly with Checkpoint & Resume
- ❌ Requires a durable idempotency store across restarts
- ❌ Does not help with LLM inference steps — only side-effecting tool calls

**Known Uses:** LangGraph checkpoint resume, Temporal activity idempotency, Stripe idempotency keys, 12-Factor Agents ("own your control flow").

**Related Patterns:** [Checkpoint & Resume](#19-checkpoint--resume) (persists state; Idempotent Agent makes re-execution safe), [Saga / Compensating Action](#saga--compensating-action) (saga steps must be idempotent).

See full pattern: [patterns/integration/implementation/idempotent-agent.md](patterns/integration/implementation/idempotent-agent.md)

---

#### 26. Exception Handler Chain

**Intent:** Give each category of agent failure its own structured handler — retry, fallback, human escalation — arranged as a chain of responsibility so that unhandled exceptions propagate to progressively higher-severity handlers.

**Problem:** A single try/except block at the workflow level loses the structure needed to recover correctly: a transient rate-limit error warrants a brief retry; a malformed LLM output warrants a prompt correction; a policy violation warrants immediate human escalation. Treating all exceptions the same wastes recovery opportunities.

**Solution:** Define a chain of typed ExceptionHandler objects (RetryHandler, FallbackHandler, EscalateHandler). When an agent action raises an exception, the chain is traversed in order; the first matching handler executes its recovery logic. Based on SHIELDA (arXiv:2508.07935).

**Consequences:**
- ✅ Each failure mode has a targeted, recoverable response
- ✅ Typed handler events are loggable and analyzable
- ❌ More code than a single catch block
- ❌ Handler ordering matters; wrong order can shadow exceptions

**Known Uses:** SHIELDA arXiv:2508.07935, LangChain `RunnableWithFallbacks`, AutoGen human-in-the-loop escalation, CrewAI task retry.

**Related Patterns:** [Dead Letter Agent](#17-dead-letter-agent) (EscalateHandler's ultimate target), [Circuit Breaker](#18-circuit-breaker) (prevents calls; EHC handles failures that get through).

See full pattern: [patterns/integration/implementation/exception-handler-chain.md](patterns/integration/implementation/exception-handler-chain.md)

---

### 🧩 Cognitive & Reasoning Patterns

Patterns governing how an agent plans, allocates inference-time reasoning compute, adapts from experience, and explores open-ended problem spaces (synthesizing Gulli 2025 Ch. 6, 9, 17, 21 and academic literature).

| Pattern | Intent | Full Doc | Python Sample |
|---|---|---|---|
| **Planning** | Decompose a high-level goal into an explicit, dynamically revisable task plan before acting | [planning.md](patterns/cognitive/planning.md) | [planning.py](samples/python/cognitive/planning.py) |
| **Reasoning Techniques** | Allocate inference-time compute via CoT, ReAct, Tree-of-Thoughts, Self-Consistency, or PAL | [reasoning-techniques.md](patterns/cognitive/reasoning-techniques.md) | [reasoning_techniques.py](samples/python/cognitive/reasoning_techniques.py) |
| **Learning & Adaptation** | Capture validated lessons from execution feedback to improve across sessions without retraining | [learning-adaptation.md](patterns/cognitive/learning-adaptation.md) | [learning_adaptation.py](samples/python/cognitive/learning_adaptation.py) |
| **Exploration & Discovery** | Proactively generate hypotheses and probe unknown domains under a bounded exploration budget | [exploration-discovery.md](patterns/cognitive/exploration-discovery.md) | [exploration_discovery.py](samples/python/cognitive/exploration_discovery.py) |

---

### 🎛️ Operational & Governance Patterns

Patterns governing production control, human accountability, unit economics, objective convergence, and task scheduling (synthesizing Gulli 2025 Ch. 11, 13, 16, 20 and ADD).

| Pattern | Intent | Full Doc | Python Sample |
|---|---|---|---|
| **Human-in-the-Loop (HITL)** | Enforce risk-tiered human approval gates in the Harness before high-impact side effects | [human-in-the-loop.md](patterns/operations/human-in-the-loop.md) | [human_in_the_loop.py](samples/python/operations/human_in_the_loop.py) |
| **Resource-Aware Optimization** | Combine response caching, complexity-based model routing, confidence cascading, and USD budget guards | [resource-aware-optimization.md](patterns/operations/resource-aware-optimization.md) | [resource_aware_optimization.py](samples/python/operations/resource_aware_optimization.py) |
| **Goal Setting & Monitoring** | Track measurable completion predicates and detect stalls/drift objectively across iterations | [goal-setting-monitoring.md](patterns/operations/goal-setting-monitoring.md) | [goal_setting_monitoring.py](samples/python/operations/goal_setting_monitoring.py) |
| **Prioritization** | Dynamically rank ready tasks by urgency, impact, dependencies, and starvation-free aging | [prioritization.md](patterns/operations/prioritization.md) | [prioritization.py](samples/python/operations/prioritization.py) |
| **AI Gateway** | Centralize multi-provider failover, tenant quotas, PII redaction, caching, and cost telemetry behind one control plane | [ai-gateway.md](patterns/operations/ai-gateway.md) | [ai_gateway.py](samples/python/operations/ai_gateway.py) |
| **Policy-as-Code & Audit Provenance** | Enforce deterministic governance rules (`ALLOW`/`REQUIRE_HITL`/`DENY`) outside the prompt with hash-chained audit logs | [policy-as-code-governance.md](patterns/operations/policy-as-code-governance.md) | [policy_as_code_governance.py](samples/python/operations/policy_as_code_governance.py) |
| **Delegated Agent Identity (OBO)** | Propagate attenuated user + agent delegation chains across hops to prevent Confused Deputy attacks | [delegated-identity.md](patterns/integration/security/delegated-identity.md) | [delegated_identity.py](samples/python/security/delegated_identity.py) |
| **Execution Sandbox** | Execute agent-generated code in ephemeral, deny-by-default sandboxes with zero ambient credentials (OWASP ASI05) | [execution-sandbox.md](patterns/integration/security/execution-sandbox.md) | [execution_sandbox.py](samples/python/security/execution_sandbox.py) |
| **Context Compaction & Handoff Filter** | Prune, summarize, sanitize, and provenance-tag history across turns and handoffs (OWASP ASI06) | [context-compaction.md](patterns/integration/context/context-compaction.md) | [context_compaction.py](samples/python/context/context_compaction.py) |
| **Agent-as-a-Tool** | Encapsulate a specialist agent behind a synchronous tool interface without transferring conversation control | [agent-as-a-tool.md](patterns/integration/coordination/agent-as-a-tool.md) | [agent_as_a_tool.py](samples/python/coordination/agent_as_a_tool.py) |
| **Interceptor / Middleware Pipeline** | Composable Harness lifecycle hooks (`before/after_model`, `before/after_tool`) for guardrails, policy, and tracing | [interceptor-pipeline.md](patterns/integration/implementation/interceptor-pipeline.md) | [interceptor_pipeline.py](samples/python/implementation/interceptor_pipeline.py) |
| **Declarative Generative UI** | Emit catalog-validated declarative UI JSON (A2UI / AG-UI / MCP Apps) without text walls or client XSS | [declarative-generative-ui.md](patterns/operations/declarative-generative-ui.md) | [declarative_generative_ui.py](samples/python/operations/declarative_generative_ui.py) |
| **Cryptographic Attestation & Signed Messages** | Verify mTLS/Ed25519/HMAC signatures, freshness nonces, and SHA-256 tool-manifest pins (OWASP ASI04/ASI07) | [cryptographic-attestation.md](patterns/integration/security/cryptographic-attestation.md) | [cryptographic_attestation.py](samples/python/security/cryptographic_attestation.py) |
| **Layered Guardrails** | Defense-in-depth Input, Tool/Policy, and Output safety rails across all boundaries | [layered-guardrails.md](patterns/integration/security/layered-guardrails.md) | [layered_guardrails.py](samples/python/security/layered_guardrails.py) |
| **Trajectory & Red-Team Eval Gate** | CI/CD release gate enforcing output, tool-trajectory, and adversarial red-team thresholds (ISO 42001 / NIST Measure) | [trajectory-redteam-eval.md](patterns/integration/evaluation/trajectory-redteam-eval.md) | [trajectory_redteam_eval.py](samples/python/evaluation/trajectory_redteam_eval.py) |
| **Progressive Skill & Tool Disclosure** | Expose a lightweight index upfront and lazy-load full tool schemas and skills on demand | [progressive-skill-disclosure.md](patterns/integration/context/progressive-skill-disclosure.md) | [progressive_skill_disclosure.py](samples/python/context/progressive_skill_disclosure.py) |

---

## Pattern Map

![Agentic Design Patterns — unified 50-pattern catalog map across ADD Methodology & Guides, Integration (39), Cognitive & Reasoning (4), and Operations & Governance (7)](img/agentic-design-patterns-map.png)

---

## Relation to Enterprise Integration Patterns

| EIP Pattern | Agent Analog | Notes |
|---|---|---|
| Message Channel | Direct Message (A2A channel) | 1:1 |
| Publish-Subscribe | Broadcast Message | 1:N |
| Shared Database | Blackboard | Agents instead of applications |
| Message Router | Content-Based Router | LLM-based classification |
| Scatter-Gather | Scatter-Gather | Direct mapping |
| Pipes and Filters | Pipeline | Agents as filters |
| Process Manager | Orchestrator | Explicit state machine |
| Event-Driven Consumer | Choreography | Agents react to events |
| Dead Letter Channel | Dead Letter Agent | HITL as the "channel" |
| Message Endpoint | Agent Card | Capability manifest |
| Circuit Breaker | Circuit Breaker | Direct mapping |

**What's new (no EIP equivalent):**
- Context Injection — prompt context management is unique to LLMs
- Tool Provider — MCP's tool protocol has no EIP analog
- Supervised Delegation — recursive agent hierarchies
- Prompt Firewall — injection attacks are agent-specific
- Trust Boundary — the A2A/MCP split trust model is new
- Checkpoint & Resume — context window management

---

## The Literature Gap

This catalog addresses a gap confirmed by academic survey literature (June 2026):

> *"No single work yet provides a comprehensive catalog of integration patterns for LLM-based agents at the level of specificity and prescriptiveness of the Enterprise Integration Patterns book."*
>
> — Research synthesis across arXiv:2501.06322, arXiv:2502.14321, arXiv:2508.01186, arXiv:2604.02369

The closest existing work:
- **arXiv:2501.06322** — 5-dimension taxonomy (actors, types, structures, strategies, protocols) — descriptive, not prescriptive
- **arXiv:2502.14321** — Communication paradigms survey (message passing, speech act, blackboard)
- **arXiv:2508.01186** — 2-axis workflow classification (IEEE ICAIBD 2025)
- **arXiv:2604.02369** — Protocol gap analysis across 18 agent protocols
- **12-Factor Agents** (HumanLayer) — operational principles, not integration patterns

---

## Code Samples

Runnable implementations across multiple languages and frameworks:

| Language | Framework | Status |
|---|---|---|
| Python | LangChain / LangGraph + stdlib | ✅ 51 patterns (CI-tested, no API key needed) |
| Java | Spring AI 1.0.0 + Java 21 | ✅ 50 samples + 66 JUnit/Mockito tests (CI-tested) |
| TypeScript | LangChain.js / LangGraph.js + strict TS | ✅ 50 samples + 26 offline tests (CI-typechecked & tested) |
| C# | Microsoft Semantic Kernel + .NET 9 | ✅ 50 samples + 68 xUnit tests (CI-tested) |
| Rust | tokio + serde (stdlib-like, no LLM SDK) | ✅ 50 samples (CI-checked, no API key needed) |
| Go | stdlib only (no external deps) | ✅ 50 samples + unit tests (CI-tested, no API key needed) |

See [`samples/`](samples/README.md) for setup instructions and all source code, and [`agent-driven-design/reference/`](agent-driven-design/reference/README.md) for the complete end-to-end Fraud Detection reference application (v1 → v2 → v3 with evals and tracing).

---

## Catalog Reference Documents

| Document | Description |
|---|---|
| [`agent-driven-design/README.md`](agent-driven-design/README.md) | **Agent-Driven Design (ADD)** — conceptual framework (`Model + Harness`, `HDD vs LLMDD`, RAG, Memory, Evals, Observability) |
| [`patterns/integration/README.md`](patterns/integration/README.md) | Complete index of all **29 Agents Integration Patterns** across 9 categories |
| [`patterns/ARCHITECTURE-DESIGN-GUIDE.md`](patterns/ARCHITECTURE-DESIGN-GUIDE.md) | **How to design an agentic architecture from requirements** — Level 1 (Simple) → Level 2 (Medium) → Level 3 (Advanced) with benefits, drawbacks & samples |
| [`patterns/RAG-AND-CONTEXT-GUIDE.md`](patterns/RAG-AND-CONTEXT-GUIDE.md) | **RAG, GraphRAG, Chunking & Context Injection Guide** — when to use direct injection vs. Vector/Hybrid RAG vs. GraphRAG + chunking strategies |
| [`patterns/AGENTICOPS-GUIDE.md`](patterns/AGENTICOPS-GUIDE.md) | **AgenticOps Production Guide** — MLOps → LLMOps → AgenticOps, 6 operational pillars, SLOs, FinOps cost-per-task, kill-switches & incident replay |
| [`patterns/PRODUCTION-PLAYBOOK.md`](patterns/PRODUCTION-PLAYBOOK.md) | **Production Engineering Playbook** — SLM vs. Frontier models, Orchestration Tax, AI FinOps, Specs as Leverage, Scaling without Lock-In, ROI & Agentic Readiness |
| [`patterns/FORCES.md`](patterns/FORCES.md) | Shared vocabulary of **16 design tensions (F1–F16)** referenced by all patterns |
| [`patterns/FAILURE-MAP.md`](patterns/FAILURE-MAP.md) | **14 MAST failure modes** + **OWASP Agentic Top 10 (2026)** mapped to mitigating patterns — the catalog's empirical differentiator |
| [`patterns/GOVERNANCE-STANDARDS.md`](patterns/GOVERNANCE-STANDARDS.md) | Engineering crosswalk mapping **ISO/IEC 42001, 23894, 27001, 42005**, **NIST AI RMF**, **EU AI Act**, **MITRE ATLAS**, and **SOC 2** to executable Harness patterns |
| [`patterns/ZERO-TRUST-SECURITY-GUIDE.md`](patterns/ZERO-TRUST-SECURITY-GUIDE.md) | **Zero Trust & Secure AI System Design** — BIC model (*Behavior/Identity/Controls*), Atomic Privileges, Effective Authority, NIST 800-207 stack, 7-level Graduated Autonomy & SIEM vs. APM logging |
| [`patterns/AI-THREAT-MODELING-GUIDE.md`](patterns/AI-THREAT-MODELING-GUIDE.md) | **AI Threat Modeling & Capability-Risk Guide** — 6 AI trust boundaries, non-linear Capability-Risk Curve, attack surfaces by architecture, multimodal threats & operator decay |
| [`patterns/TRANSPORT.md`](patterns/TRANSPORT.md) | Transport layer guide: HTTP/2, HTTP/3/QUIC, WebSocket, gRPC, Kafka, Iggy, NATS, RabbitMQ — mapped to patterns |
| [`COMPARISON.md`](COMPARISON.md) | How this catalog relates to **Antonio Gulli's *Agentic Design Patterns***, Microsoft, Anthropic, LangChain, EIP, and academic surveys |
| [`ROADMAP.md`](ROADMAP.md) | Engineering roadmap: Forces, MAST grounding, CI gates, site |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Pattern template requirements and contribution guidelines |

---

## Reference Ecosystem & Companion Projects

Open-source reference implementations that put these **Agentic Architectural Patterns**, **Event-Driven Agentic AI Patterns**, and **Defense-in-Depth Security Patterns** into production-grade code:

| Project | Focus | Key Patterns Implemented |
|---|---|---|
| [**Chaski**](https://github.com/roanbrasil/chaski) *(Rust)* | Open-source **event broker built for AI agents** — durable event log, schema registry, agent routing, AI Gateway, Web Console, and native A2A & MCP gateways | Choreography, Broker, Broadcast Message, AI Gateway, Dead Letter Agent, Checkpoint & Resume |
| [**AI Security Shield (AISecS)**](https://github.com/roanbrasil/ai-security-shield) | **Defense-in-depth AI Gateway**, runtime firewall, execution-bound agent authorization, and tamper-evident audit ledger | AI Gateway, Prompt Firewall, Trust Boundary, Policy-as-Code & Audit Provenance, Delegated Agent Identity (OBO) |
| [**Semantic Kernel RS**](https://github.com/roanbrasil/semantic-kernel-rs) *(Rust + PyO3/JNI)* | Modular Rust runtime inspired by Microsoft Semantic Kernel with MCP client, SSE streaming, and multi-agent orchestration | Tool Provider, Agent-as-a-Tool, Interceptor Pipeline, Orchestrator |
| [**AML Triage Agent**](https://github.com/roanbrasil/aml-triage-agent) | Money-laundering alert triage agent through a gateway: tool registry, call budget, human-only actions, immutable audit event per call, and isolated ground-truth vault | AI Gateway, Human-in-the-Loop (HITL), Policy-as-Code & Audit Provenance, Resource-Aware Optimization, Prioritization |
| [**Sandbox Coding Agent Lab**](https://github.com/roanbrasil/sandbox-coding-agent-lab) | Hands-on isolation lab for coding agents using `bubblewrap` and Docker Compose | Execution Sandbox, Least-Privilege Tool Scope, Trust Boundary |
| [**AI Orchestrator Choreography**](https://github.com/roanbrasil/ai-orchestrator-choreography) | Event-driven multi-agent orchestrator built with FastAPI + Qdrant + Ollama | Choreography, Scatter-Gather, LLM-as-Judge, Circuit Breaker, Dead Letter Agent |

---

## Related Resources

### Protocols
- [A2A Protocol](https://a2a-protocol.org) — Agent-to-Agent specification
- [Model Context Protocol](https://modelcontextprotocol.io) — Anthropic MCP spec (v2025-11-25)
- [Agentic AI Foundation (AAIF)](https://linuxfoundation.org) — Linux Foundation, both protocols

### Frameworks
- [LangGraph](https://github.com/langchain-ai/langgraph) — Stateful agent orchestration
- [AutoGen](https://github.com/microsoft/autogen) — Microsoft multi-agent framework
- [CrewAI](https://github.com/crewAIInc/crewAI) — Role-based agent coordination
- [Spring AI](https://spring.io/projects/spring-ai) — Enterprise Java agent framework
- [Google ADK](https://google.github.io/adk-docs/) — Agent Development Kit

### Academic Papers
- [arXiv:2502.14321](https://arxiv.org/abs/2502.14321) — Communication-Centric Survey of LLM-Based Multi-Agent Systems
- [arXiv:2501.06322](https://arxiv.org/abs/2501.06322) — Multi-Agent Collaboration Mechanisms Survey
- [arXiv:2508.01186](https://arxiv.org/abs/2508.01186) — Survey on Agent Workflow (IEEE ICAIBD 2025)
- [arXiv:2505.03864](https://arxiv.org/abs/2505.03864) — From Glue-Code to Protocols (A2A+MCP security)
- [arXiv:2604.02369](https://arxiv.org/pdf/2604.02369) — Protocol gap analysis across 18 agent protocols

### Prior Art
- *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems* — Antonio Gulli (2025, Springer)
- [Enterprise Integration Patterns](https://www.enterpriseintegrationpatterns.com) — Hohpe & Woolf (2003)
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) — HumanLayer (2025)
- [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) — Anthropic (2024)
- [Choosing the Right Multi-Agent Architecture](https://www.langchain.com/blog/choosing-the-right-multi-agent-architecture) — LangChain

---

## Contributing

This is a living catalog. Patterns evolve as the field does.

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on:
- Proposing new patterns
- Challenging existing patterns
- Adding known uses and implementation examples
- Translating to other languages

---

## License

[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

You are free to share and adapt this material for any purpose, provided you give appropriate credit.

---

*Maintained by the community. Not affiliated with Anthropic, Google, or HumanLayer.*

[Operational changes, verification and limitations](RELIABILITY.md)

[AI priorities and evaluation criteria](AI-STRATEGY.md)
