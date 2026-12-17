# How This Catalog Relates to Other Work

*Where Agents Integration Patterns sits among the existing vocabularies — and what gap it fills.*

Several excellent resources describe agent patterns. They serve different purposes and overlap only partially. This page maps the landscape honestly: what each source does well, and why a dedicated *integration* catalog is still needed.

---

## At a glance

| Source | Scope | Structure | Empirical grounding | Lineage to EIP |
|--------|-------|-----------|--------------------|----------------|
| **This catalog (Agentic Design Patterns)** | Unified: **Agent-Driven Design (ADD)** methodology + **45 patterns** across Integration (35), Cognitive (4), and Operations & Governance (6) | Full pattern template (Intent → **Forces** → Solution → Consequences → **Failure modes** → Known uses → Related) + runnable code in 6 languages | Patterns mapped to **MAST (14)** + **OWASP Agentic Top 10 (2026)** + reference system with evals | Systematic, explicit mapping table |
| **Semantic Kernel** | Plugins and invocation filters | Kernel functions and prompt rendering | Existing plugin integrations | [Harness guide](agentic-domain-driven-design/frameworks.md) |
| **Microsoft Agent Framework** | Agents, middleware and workflows | Tools and approval requests | Agent orchestration and runtime integration | [Migration notes](agentic-domain-driven-design/frameworks.md) |
| **OpenAI Agents SDK** | Lightweight multi-agent SDK: Handoffs (`handoff_filters`), Agents-as-Tools, Input/Output/Tool Guardrails | Minimalist Python-first SDK primitives | Practitioner-driven | None |
| **Google ADK (Agent Development Kit)** | Code-first orchestration (`Sequential`, `Parallel`, `Loop`), `AgentTool`, `SessionService`, Lifecycle Callbacks, Model Armor | Structured SDK primitives optimized for Gemini / Vertex AI | Enterprise cloud integration | None |
| **Antonio Gulli — *Agentic Design Patterns* (2025)** | 21 chapters covering core workflows, memory, learning, MCP/A2A, HITL, RAG, resource optimization, reasoning, prioritization, discovery | Practical hands-on guide with Python/ADK/LangGraph code per chapter | Practitioner & Google OCTO experience; no MAST failure mapping | Not mapped to EIP |
| **Microsoft — Azure Architecture Center** | Coordination only: 5 orchestration patterns | "Intent + when to use / when to avoid + example" | "Proven approaches"; no failure data | Mentioned in passing ("resembles Pipes and Filters") |
| **Anthropic — Building Effective Agents** | Workflows vs. agents; ~5 building blocks | Prose + diagrams, principle-driven | Practitioner experience | None |
| **LangChain/LangGraph docs** | Multi-agent architectures (supervisor, swarm, network) | Framework-specific how-to | Usage-driven | None |
| **12-Factor Agents (HumanLayer)** | Operational principles (12 factors) | Numbered principles | Practitioner experience | Borrowed framing from 12-factor apps |
| **Academic surveys** (arXiv:2501.06322, 2502.14321, 2506.05364) | Taxonomies of communication/collaboration | Descriptive dimensions | Literature synthesis | Re-evaluates classical GoF patterns |
| **Enterprise Integration Patterns** (Hohpe & Woolf, 2003) | 65 messaging patterns | The canonical pattern template | 20 years of middleware practice | *is* the origin |

---

## Microsoft — AI Agent Orchestration Patterns

The closest peer, and the most directly comparable. Microsoft's catalog is prescriptive, technology-agnostic, and production-grounded. Its five patterns map cleanly onto this catalog:

| Microsoft pattern | This catalog |
|---|---|
| Sequential (pipeline, prompt chaining) | **Pipeline** |
| Concurrent (fan-out/fan-in, scatter-gather, map-reduce) | **Scatter-Gather** |
| Group Chat (roundtable, debate, council) | **Group Chat** |
| Handoff (routing, triage, dispatch) | **Content-Based Router** + **Peer-to-Peer Delegation** |
| Magentic (dynamic task ledger) | **Magentic** |
| Maker-Checker (sub-pattern) | **Group Chat** (turn-based variant) / **Reflection Loop** |

**What Microsoft does better, and this catalog adopts:**

- **The complexity-ladder.** Microsoft opens by asking *do you even need multiagent?* (direct model call → single agent with tools → multiagent). That honesty belongs at the front of any agent catalog. See the README's "Do you need this?" section, credited to them.
- **Crisp "when to avoid" lists.** Fast decision triggers an architect reads first. This catalog now includes a **When to avoid** section per pattern.
- **Aggressive "also known as."** Microsoft lists synonyms generously — exactly the vocabulary-unification work this catalog exists to do.

**What this catalog adds beyond Microsoft:**

- **Six more categories.** Microsoft covers coordination only. Security, resilience, discovery, context, and evaluation have no equivalent there — yet these are where the MAST data says production systems actually break.
- **Empirical failure grounding.** Microsoft says "proven"; this catalog says *which of the 14 MAST failure modes each pattern mitigates*, with a citation.
- **Named forces.** Microsoft has prose "considerations"; this catalog has a referenceable force vocabulary (F1–F11).
- **EIP lineage.** Microsoft mentions it in passing; this catalog maps every pattern to its 2003 ancestor (or marks it genuinely new).

---

## Anthropic — Building Effective Agents

A principles piece, not a catalog. Its enduring contribution is the **workflows vs. agents** distinction and a handful of building blocks (prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer). This catalog cites it as a known use for **Pipeline**, **Content-Based Router**, **Scatter-Gather**, **Orchestrator**, and **Group Chat / Reflection**. Anthropic tells you *when to reach for agents at all*; this catalog tells you *how to wire them together once you do*.

---

## LangChain / LangGraph

Framework documentation, not a framework-agnostic catalog. Its supervisor / swarm / network taxonomy maps to **Supervised Delegation**, **Peer-to-Peer Delegation**, and **Choreography**. LangGraph is cited throughout as a known use (StateGraph → Orchestrator, checkpointers → Checkpoint & Resume). The difference: this catalog names patterns independently of any one framework, so the vocabulary survives a framework migration.

---

## 12-Factor Agents

Operational principles ("own your control flow," "own your context window"), not integration patterns. Complementary, not overlapping: 12-factor tells you how to *build a reliable agent*; this catalog tells you how to *connect agents to each other and to tools*. Cited as a known use for **Checkpoint & Resume**.

---

## Academic surveys

The surveys (multi-agent collaboration mechanisms, communication-centric reviews, the MCP design-pattern review) are *descriptive taxonomies* — they classify the space along dimensions. They are invaluable as grounding and this catalog cites them throughout, but they stop short of *prescriptive, named patterns* with intent/forces/solution/consequences. The MCP-centric review (arXiv:2506.05364) is the bridge: it re-evaluates classical GoF patterns (Mediator, Observer, Broker) for agents — directly supporting this catalog's **Mediator** and **Broker** entries.

---

## Antonio Gulli — *Agentic Design Patterns* (2025)

A comprehensive hands-on book (21 chapters + 7 appendices) from Google's Office of the CTO covering single-agent, cognitive, operational, and multi-agent patterns with runnable code (ADK, LangGraph, CrewAI). Every one of Gulli's 21 chapters maps cleanly onto this unified repository:

| Gulli Chapter | Location in this repository |
|---|---|
| Ch. 1 Prompt Chaining | [Pipeline](patterns/integration/routing/pipeline.md) |
| Ch. 2 Routing | [Content-Based Router](patterns/integration/routing/content-based-router.md) + [ADD Router](agent-driven-design/examples/loops/router/manual/README.md) |
| Ch. 3 Parallelization | [Scatter-Gather](patterns/integration/routing/scatter-gather.md) + [ADD Map-Reduce](agent-driven-design/examples/multi-agent/map-reduce/README.md) |
| Ch. 4 Reflection | [Reflection Loop](patterns/integration/evaluation/reflection-loop.md) |
| Ch. 5 Tool Use | [Tool Provider](patterns/integration/context/tool-provider.md) |
| Ch. 6 Planning | [Planning](patterns/cognitive/planning.md) + [Magentic](patterns/integration/coordination/magentic.md) |
| Ch. 7 Multi-Agent | [Integration Coordination (8 patterns)](patterns/integration/README.md#-coordination) |
| Ch. 8 Memory Management | [ADD Memory Patterns](agent-driven-design/patterns/memory/README.md) |
| Ch. 9 Learning and Adaptation | [Learning and Adaptation](patterns/cognitive/learning-adaptation.md) + [HDD vs LLMDD](agent-driven-design/guides/hdd-vs-ldd.md) |
| Ch. 10 MCP | [Tool Provider](patterns/integration/context/tool-provider.md) & [Context Injection](patterns/integration/context/context-injection.md) |
| Ch. 11 Goal Setting & Monitoring | [Goal Setting and Monitoring](patterns/operations/goal-setting-monitoring.md) |
| Ch. 12 Exception Handling & Recovery | [Exception Handler Chain](patterns/integration/implementation/exception-handler-chain.md) + [Resilience](patterns/integration/README.md#%EF%B8%8F-resilience) |
| Ch. 13 Human-in-the-Loop | [Human-in-the-Loop](patterns/operations/human-in-the-loop.md) + [Human-on-the-Loop Guide](agent-driven-design/guides/human-on-the-loop.md) |
| Ch. 14 Knowledge Retrieval (RAG) | [ADD RAG Patterns](agent-driven-design/patterns/rag/README.md) |
| Ch. 15 Inter-Agent Communication (A2A) | [Discovery](patterns/integration/README.md#-discovery) & [Messaging](patterns/integration/README.md#-messaging) |
| Ch. 16 Resource-Aware Optimization | [Resource-Aware Optimization](patterns/operations/resource-aware-optimization.md) |
| Ch. 17 Reasoning Techniques | [Reasoning Techniques](patterns/cognitive/reasoning-techniques.md) |
| Ch. 18 Guardrails / Safety Patterns | [Security Patterns](patterns/integration/README.md#-security) (Prompt Firewall, Trust Boundary, Least-Privilege) |
| Ch. 19 Evaluation & Monitoring | [Evaluation Patterns](patterns/integration/README.md#-evaluation) + [ADD Evals & Observability](agent-driven-design/production/evals/README.md) |
| Ch. 20 Prioritization | [Prioritization](patterns/operations/prioritization.md) |
| Ch. 21 Exploration & Discovery | [Exploration and Discovery](patterns/cognitive/exploration-discovery.md) |

**What this catalog adds beyond Gulli:** explicit **Forces (F1–F16)**, empirical **MAST failure-mode mapping**, **EIP lineage**, **Transport layer analysis** (`TRANSPORT.md`), the **Agent-Driven Design (ADD)** conceptual framework (`Model + Harness`, `HDD vs LLMDD`), and **6-language runnable code** (Python, Java, TypeScript, C#, Rust, Go).

---

## The gap this catalog fills

No existing resource combines all five of:

1. **Breadth** — integration across all seven concern categories, not coordination alone.
2. **Prescriptive structure** — the full Alexander/GoF/Hohpe template, including **Forces**.
3. **Empirical grounding** — patterns tied to the MAST failure taxonomy.
4. **Framework neutrality** — vocabulary that outlives any one SDK.
5. **Explicit EIP lineage** — continuity with two decades of integration practice.

Microsoft has (2) and partial (4); Anthropic has principle-level (2); the surveys have (3) descriptively; EIP has (2) and (5) but predates agents. **The combination is the contribution** — the aim is to be the *Enterprise Integration Patterns* of the agentic era, not to replace any of the above.

---

## References

- Microsoft (2026). *AI Agent Orchestration Patterns.* Azure Architecture Center.
- Anthropic (2024). *Building Effective Agents.*
- LangChain. *Multi-agent architectures.* LangGraph documentation.
- HumanLayer (2025). *12-Factor Agents.*
- Sarkar, A. & Sarkar, S. (2025). *Survey of LLM Agent Communication with MCP.* arXiv:2506.05364.
- Cemri, M. et al. (2025). *Why Do Multi-Agent LLM Systems Fail?* arXiv:2503.13657.
- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Springer.
- Hohpe, G. & Woolf, B. (2003). *Enterprise Integration Patterns.*
