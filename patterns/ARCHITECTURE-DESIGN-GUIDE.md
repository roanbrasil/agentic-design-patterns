# How to Design an Agentic Architecture from Requirements

*A practical, requirements-driven progression from **Level 1 (Simple)** → **Level 2 (Medium)** → **Level 3 (Advanced Enterprise Multi-Agent)** — with concrete examples, exact pattern stacks, benefits, drawbacks, and graduation triggers.*

---

![Agentic Architecture Complexity Ladder — progressive graduation from Level 1 Simple to Level 2 Medium to Level 3 Advanced Enterprise Multi-Agent](../img/architecture-complexity-ladder.png)

---

## The Golden Rule: Earn Your Complexity

The #1 architectural mistake in agentic AI is jumping straight to a 6-agent graph with a vector database and custom event bus for a problem that a single well-prompted model + 2 tools could solve at 10× lower latency and cost.

Follow **Agent-Driven Design (ADD)**:
1. **Separate Model vs. Harness:** Reasoning/judgment → Model; structure, validation, routing, security, state → Harness.
2. **Start at the lowest level that satisfies your requirements.**
3. **Graduate to the next level only when evals or non-functional requirements (latency, cost, security, compliance, multi-team scale) prove the current level is insufficient.**

---

## Step 0: Map Your Requirements First

Before picking patterns, answer six concrete engineering questions:

| Requirement Axis | Questions to Ask | Architectural Impact |
|---|---|---|
| **1. Determinism vs. Open-Endedness** | Are the steps fixed or discovered at runtime? | Fixed → [Pipeline](integration/routing/pipeline.md) · Dynamic → [Planning](cognitive/planning.md) / ReAct |
| **2. Knowledge Source** | Small/live (<30k tokens), large prose, or multi-hop relations? | See [RAG & Context Guide](RAG-AND-CONTEXT-GUIDE.md) |
| **3. Side Effects & Blast Radius** | Read-only, reversible writes, or irreversible financial/prod actions? | High impact → [HITL](operations/human-in-the-loop.md) + [Policy-as-Code](operations/policy-as-code-governance.md) + [Idempotent Agent](integration/implementation/idempotent-agent.md) |
| **4. Latency & Unit Economics** | Interactive (<2s) or async background (minutes)? High volume? | High volume → [Resource-Aware Optimization](operations/resource-aware-optimization.md) + [AI Gateway](operations/ai-gateway.md) |
| **5. Security & Regulation** | Untrusted inputs? Multi-tenant? Code exec? ISO 42001 / EU AI Act? | [Layered Guardrails](integration/security/layered-guardrails.md) + [Delegated Identity](integration/security/delegated-identity.md) + [Execution Sandbox](integration/security/execution-sandbox.md) + [Governance Crosswalk](GOVERNANCE-STANDARDS.md) |
| **6. Team & Domain Boundaries** | One cohesive domain or multiple independent teams/bounded contexts? | Multiple teams → Multi-agent ([Agent-as-a-Tool](integration/coordination/agent-as-a-tool.md), [Orchestrator](integration/coordination/orchestrator.md), or [Choreography](integration/coordination/choreography.md)) |

---

## Level 1 — Simple: Single Agent + Clean Harness

**Example Use Case:** Internal Engineering Q&A / Support Draft Assistant (read-only lookup over live ticket + 3 internal APIs).

**Pattern Stack:**
- **1 Model + Harness** ([ADD Foundations](../agent-driven-design/core/docs/01-foundations.md))
- [Context Injection](integration/context/context-injection.md) (inject live ticket/user record directly)
- [Tool Provider](integration/context/tool-provider.md) (3–6 read-only typed MCP tools)
- [Least-Privilege Tool Scope](integration/security/least-privilege-tool-scope.md)
- Basic Output Evals ([ADD Evals](../agent-driven-design/production/evals/README.md))

**Runnable Starting Samples:**
- [`agent-driven-design/examples/single-agent/claude/`](../agent-driven-design/examples/single-agent/claude/README.md)
- [`samples/python/context/context_injection.py`](../samples/python/context/context_injection.py) · [`tool_provider.py`](../samples/python/context/tool_provider.py)

| Benefits | Drawbacks |
|---|---|
| ✅ Lowest latency (1–2 LLM hops) and lowest token cost | ❌ Struggles when tool count grows >15 or prompts bloat |
| ✅ Trivial to debug and trace | ❌ No automated quality verification or human approval gates |
| ✅ Ships in days, establishes eval baseline immediately | ❌ Single point of failure on one LLM provider |

**When to Graduate to Level 2:** Accuracy plateaus on evals due to noisy retrieval, multi-step tasks drift, you add write/mutating tools, or API spend/latency needs active control.

---

## Level 2 — Medium: Structured Workflows, Hybrid RAG & Production Guardrails

**Example Use Case:** Customer Billing & Fraud Triage Agent (reads policy knowledge base, inspects transactions, drafts or executes bounded refunds, escalates high-value cases).

**Pattern Stack (adds to Level 1):**
- **Workflow & Routing:** [Content-Based Router](integration/routing/content-based-router.md) + [Pipeline](integration/routing/pipeline.md) or [Planning](cognitive/planning.md)
- **Retrieval & Context:** Hybrid RAG ([RAG Guide](RAG-AND-CONTEXT-GUIDE.md)) + [Context Compaction](integration/context/context-compaction.md) + [Progressive Skill Disclosure](integration/context/progressive-skill-disclosure.md)
- **Quality & Oversight:** [Reflection Loop](integration/evaluation/reflection-loop.md) + [Human-in-the-Loop (HITL)](operations/human-in-the-loop.md) + [Goal Setting & Monitoring](operations/goal-setting-monitoring.md)
- **Safety & Reliability:** [Layered Guardrails](integration/security/layered-guardrails.md) + [Interceptor Pipeline](integration/implementation/interceptor-pipeline.md) + [Circuit Breaker](integration/resilience/circuit-breaker.md) + [Checkpoint & Resume](integration/resilience/checkpoint-resume.md)
- **Cost & Tracing:** [Resource-Aware Optimization](operations/resource-aware-optimization.md) + [Observability](../agent-driven-design/examples/observability/README.md)

**Runnable Reference Implementations:**
- Complete end-to-end Fraud Agent (v1 → v2 → v3 HDD progression): [`agent-driven-design/reference/`](../agent-driven-design/reference/README.md)
- [`samples/python/operations/human_in_the_loop.py`](../samples/python/operations/human_in_the_loop.py) · [`resource_aware_optimization.py`](../samples/python/operations/resource_aware_optimization.py) · [`samples/python/security/layered_guardrails.py`](../samples/python/security/layered_guardrails.py)

| Benefits | Drawbacks |
|---|---|
| ✅ Predictable, auditable, safe for real customer-facing writes | ❌ Higher engineering overhead (tracing, evals, checkpoint store) |
| ✅ 50–80% lower unit cost via caching & model tier routing | ❌ Added latency on Reflection / HITL branches |
| ✅ Hard Harness guarantees independent of model quirks | ❌ Still coupled to a single deployment unit / team lifecycle |

**When to Graduate to Level 3:** Multiple independent teams own distinct domain agents, workloads require async event-driven scale, strict regulatory audits (ISO 42001 / EU AI Act / SOC 2), or cross-organizational A2A/MCP federation.

---

## Level 3 — Advanced: Enterprise Multi-Agent Platform & Defense-in-Depth Governance

**Example Use Case:** Regulated Financial / Enterprise Operations Mesh (multiple domain agents — Fraud, Billing, Compliance, Research, Coding — collaborating across teams with strict auditability, zero-trust identity, and multi-provider resilience).

**Pattern Stack (adds to Level 2):**
- **Multi-Agent Coordination:**
  - Synchronous bounded sub-agents → [Agent-as-a-Tool](integration/coordination/agent-as-a-tool.md)
  - Centralized stateful flows → [Orchestrator](integration/coordination/orchestrator.md) + [Saga](integration/coordination/saga.md)
  - High-scale async decoupled teams → [Choreography](integration/coordination/choreography.md) + [Broker](integration/discovery/broker.md) (e.g., [Chaski](https://github.com/roanbrasil/chaski)) + [Dead Letter Agent](integration/resilience/dead-letter-agent.md)
  - Open-ended research/synthesis → [Magentic](integration/coordination/magentic.md) + [Blackboard](integration/messaging/blackboard.md) + [Exploration & Discovery](cognitive/exploration-discovery.md)
- **Control Plane & Governance:**
  - [AI Gateway](operations/ai-gateway.md) (multi-provider failover, tenant quotas, DLP, centralized telemetry)
  - [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md) (deterministic rules + hash-chained audit ledger)
  - [Declarative Generative UI](operations/declarative-generative-ui.md) (A2UI / AG-UI for rich native human approval UX)
- **Zero-Trust Security & Cryptography:**
  - [Delegated Agent Identity (OBO)](integration/security/delegated-identity.md) (anti-Confused-Deputy)
  - [Cryptographic Attestation & Signed Messages](integration/security/cryptographic-attestation.md) (mTLS, nonces, SHA-256 manifest pinning)
  - [Execution Sandbox](integration/security/execution-sandbox.md) (for any code/shell execution)
- **Continuous Assurance:**
  - [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md) + [Ensemble Judge](integration/evaluation/ensemble-judge.md) + [ISO / OWASP Crosswalk](GOVERNANCE-STANDARDS.md)

**Reference Ecosystem Projects:**
- [Chaski](https://github.com/roanbrasil/chaski) (Event-driven Rust broker + AI Gateway + A2A/MCP)
- [AI Security Shield (AISecS)](https://github.com/roanbrasil/ai-security-shield) (Defense-in-depth AI Gateway, firewall, authorization & audit ledger)
- [AML Triage Agent](https://github.com/roanbrasil/aml-triage-agent) · [Sandbox Coding Agent Lab](https://github.com/roanbrasil/sandbox-coding-agent-lab)

| Benefits | Drawbacks |
|---|---|
| ✅ Independent team deployment, blast-radius containment, and horizontal scale | ❌ Significant distributed-systems operational complexity (F11) |
| ✅ Audit-ready compliance for ISO 42001, ISO 27001, EU AI Act, SOC 2, OWASP 2026 | ❌ Multi-hop latency and harder cross-agent debugging without full OTel tracing |
| ✅ Zero-trust cryptographic identity & multi-provider resilience | ❌ Overkill for small teams or low-risk internal tools |

---

## Quick Decision Cheat Sheet

| If your primary pain is... | Reach for... |
|---|---|
| *Prompts are huge & tool accuracy is dropping* | [Progressive Skill Disclosure](integration/context/progressive-skill-disclosure.md) + [Context Compaction](integration/context/context-compaction.md) |
| *RAG misses exact IDs or multi-hop links* | [RAG & Context Guide](RAG-AND-CONTEXT-GUIDE.md) (Hybrid RAG → GraphRAG) |
| *Specialist agent shouldn't hijack user chat* | [Agent-as-a-Tool](integration/coordination/agent-as-a-tool.md) instead of Handoff |
| *API bill is exploding* | [Resource-Aware Optimization](operations/resource-aware-optimization.md) + [AI Gateway](operations/ai-gateway.md) |
| *Agent took an unauthorized or risky action* | [Policy-as-Code](operations/policy-as-code-governance.md) + [HITL](operations/human-in-the-loop.md) + [Delegated Identity](integration/security/delegated-identity.md) |
| *Prompt tweaks keep breaking production silently* | [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md) |
