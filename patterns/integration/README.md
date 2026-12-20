# Agents Integration Patterns

> 40 integration patterns for multi-agent AI systems — the missing vocabulary between *Enterprise Integration Patterns* (Hohpe & Woolf, 2003) and the agentic era.

Part of the unified [**Agentic Design Patterns**](../../README.md) catalog. Each pattern is written in the canonical Alexandrian/GoF/EIP template with shared [**Forces**](../FORCES.md), empirical [**MAST & OWASP Agentic Top 10 Failure Mode**](../FAILURE-MAP.md) mappings, [**Transport Considerations**](../TRANSPORT.md), and runnable multi-language code in [`samples/`](../../samples/).

---

## Pattern Index (40 Patterns across 9 Categories)

### 🔌 Messaging
| Pattern | Intent |
|---|---|
| [Direct Message](messaging/direct-message.md) | Point-to-point task delegation between two specific agents |
| [Broadcast Message](messaging/broadcast-message.md) | Publish-subscribe fan-out to all interested agents |
| [Blackboard](messaging/blackboard.md) | Shared mutable workspace where agents collaboratively read and write state |

### 🔍 Discovery
| Pattern | Intent |
|---|---|
| [Agent Card Registry](discovery/agent-card-registry.md) | Capability manifest discovery (e.g., A2A `/.well-known/agent.json`) |
| [Agent Proxy](discovery/agent-proxy.md) | Gateway façade handling auth, retries, protocol translation, and telemetry |
| [Broker](discovery/broker.md) | Capability- and load-aware intermediary matching tasks to agent providers |

### 🧠 Context
| Pattern | Intent |
|---|---|
| [Context Injection](context/context-injection.md) | Host-assembled read-only context from external resources (MCP Resources) |
| [Tool Provider](context/tool-provider.md) | Standardized vertical tool discovery and invocation (MCP Tools) |
| [Context Compaction & Handoff Filter](context/context-compaction.md) | Prune, summarize, sanitize, and provenance-tag history across turns and handoffs |
| [Progressive Skill & Tool Disclosure](context/progressive-skill-disclosure.md) | Expose a lightweight index upfront and lazy-load full tool schemas and skills on demand |

### 🔀 Routing
| Pattern | Intent |
|---|---|
| [Content-Based Router](routing/content-based-router.md) | Classify incoming tasks and dispatch to the matching specialist agent |
| [Pipeline](routing/pipeline.md) | Sequential stage-by-stage transformation (Prompt Chaining / Pipes & Filters) |
| [Scatter-Gather](routing/scatter-gather.md) | Parallel fan-out across agents followed by result aggregation |

### 🎯 Coordination
| Pattern | Intent |
|---|---|
| [Orchestrator](coordination/orchestrator.md) | Centralized state machine controlling multi-agent execution flow |
| [Choreography](coordination/choreography.md) | Event-driven decentralized coordination with no central controller |
| [Contract Net](coordination/contract-net.md) | Invite qualified agents to bid and verify the winning artifact |
| [Supervised Delegation](coordination/supervised-delegation.md) | Hierarchical supervisor delegating to and reviewing subordinate agents |
| [Peer-to-Peer Delegation](coordination/peer-to-peer-delegation.md) | Direct agent-to-agent handoffs over A2A without a central supervisor |
| [Group Chat](coordination/group-chat.md) | Multi-agent roundtable, maker-checker, or debate over a shared thread |
| [Magentic Orchestration](coordination/magentic.md) | Emergent planning with dual task and progress ledgers |
| [Mediator](coordination/mediator.md) | Central interaction hub decoupling many-to-many agent communication |
| [Saga / Compensating Action](coordination/saga.md) | Distributed multi-agent transactions with explicit rollback compensations |
| [Agent-as-a-Tool](coordination/agent-as-a-tool.md) | Encapsulate a specialist agent behind a synchronous tool interface without transferring control |

### 🛡️ Resilience
| Pattern | Intent |
|---|---|
| [Circuit Breaker](resilience/circuit-breaker.md) | Fail-fast isolation when a downstream agent or model degrades |
| [Dead Letter Agent](resilience/dead-letter-agent.md) | Dedicated escalation sink for exhausted retries and unprocessable tasks |
| [Checkpoint & Resume](resilience/checkpoint-resume.md) | Durable state snapshots enabling crash recovery and async pause/resume |

### 🔐 Security
| Pattern | Intent |
|---|---|
| [Prompt Firewall](security/prompt-firewall.md) | Sanitize and screen untrusted inputs/outputs against prompt injection |
| [Trust Boundary](security/trust-boundary.md) | Enforce explicit trust tiers across A2A and MCP protocol boundaries |
| [Least-Privilege Tool Scope](security/least-privilege-tool-scope.md) | Grant each agent only the minimal tool and credential set required |
| [Delegated Agent Identity (OBO)](security/delegated-identity.md) | Propagate attenuated user + agent delegation chains to prevent Confused Deputy attacks |
| [Execution Sandbox](security/execution-sandbox.md) | Run agent-generated code in ephemeral, deny-by-default sandboxes with zero ambient credentials |
| [Cryptographic Attestation & Signed Messages](security/cryptographic-attestation.md) | Verify mTLS/Ed25519/HMAC signatures, freshness nonces, and SHA-256 tool-manifest pins |
| [Layered Guardrails](security/layered-guardrails.md) | Defense-in-depth Input, Tool/Policy, and Output safety rails across all boundaries |

### 📊 Evaluation
| Pattern | Intent |
|---|---|
| [LLM-as-Judge](evaluation/llm-as-judge.md) | Automated rubric-based quality verification of agent outputs |
| [Ensemble Judge](evaluation/ensemble-judge.md) | Multi-judge voting/consensus to reduce single-evaluator bias |
| [Reflection Loop](evaluation/reflection-loop.md) | Iterative Generator → Critic → Revise loop with explicit exit rubric |
| [Trajectory & Red-Team Eval Gate](evaluation/trajectory-redteam-eval.md) | CI/CD release gate enforcing output, tool-trajectory, and adversarial red-team thresholds |

### ⚙️ Implementation
| Pattern | Intent |
|---|---|
| [Idempotent Agent](implementation/idempotent-agent.md) | At-most-once execution guard for side-effecting agent actions |
| [Exception Handler Chain](implementation/exception-handler-chain.md) | Typed chain of responsibility for structured agent error recovery |
| [Interceptor / Middleware Pipeline](implementation/interceptor-pipeline.md) | Composable Harness lifecycle hooks (`before/after_model`, `before/after_tool`) for guardrails, policy, and tracing |

---

## See Also

- [**Cognitive & Reasoning Patterns**](../cognitive/planning.md) — Planning, Reasoning Techniques, Learning & Adaptation, Exploration & Discovery
- [**Operational & Governance Patterns**](../operations/human-in-the-loop.md) — Human-in-the-Loop, Resource-Aware Optimization, Goal Setting & Monitoring, Prioritization
- [**Agent-Driven Design (ADD)**](../../agent-driven-design/README.md) — Conceptual framework (`Agent = Model + Harness`, `HDD vs LLMDD`, reference system)
