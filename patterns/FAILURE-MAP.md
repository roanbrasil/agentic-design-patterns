# Failure Map

*Which pattern do I reach for when I see this failure?*

This is the catalog's most distinctive artifact. It maps the **14 empirically-observed failure modes** of the Multi-Agent System Failure Taxonomy (MAST; Cemri et al., NeurIPS 2025, arXiv:2503.13657) to the patterns that mitigate them.

MAST analyzed **1,600+ execution traces across 7 multi-agent frameworks** and found **41–86.7% failure rates**. Its central finding bears repeating:

> Failures stem from **system-design issues**, not just model limitations. Better base models will *not* close the full taxonomy — these are architecture problems.

That is the entire thesis of this catalog: integration patterns are how you engineer reliability that scaling the model cannot buy. This map is how you navigate from a *symptom you observed* to a *pattern that addresses it*.

> **How to read this:** A ✅ means the pattern directly addresses that failure mode. A ◐ means it helps partially or as a secondary effect. Mitigation is not elimination — patterns reduce the probability and blast radius of a failure; they do not guarantee its absence.

---

## The 14 MAST failure modes

### Category 1 — Specification & System Design (FM-1.x)

| Mode | Failure | Mitigated by |
|------|---------|--------------|
| FM-1.1 | Disobey task specification | Orchestrator ◐, LLM-as-Judge ✅, Ensemble Judge ✅ |
| FM-1.2 | Disobey role specification | Content-Based Router ✅, Supervised Delegation ◐ |
| FM-1.3 | Step repetition | Checkpoint & Resume ✅, Idempotent Agent ✅, Orchestrator ◐ |
| FM-1.4 | Loss of conversation history / context | Blackboard ✅, Context Injection ✅, Checkpoint & Resume ✅ |
| FM-1.5 | Unaware of termination conditions | Orchestrator ✅, Reflection Loop ✅, LLM-as-Judge ◐ |

### Category 2 — Inter-Agent Misalignment (FM-2.x)

| Mode | Failure | Mitigated by |
|------|---------|--------------|
| FM-2.1 | Conversation reset | Checkpoint & Resume ✅, Blackboard ◐ |
| FM-2.2 | Fail to ask for clarification | Dead Letter Agent ◐, Supervised Delegation ◐ |
| FM-2.3 | Task derailment | Orchestrator ✅, Content-Based Router ✅, Trust Boundary ◐ |
| FM-2.4 | Information withholding | Blackboard ✅, Broadcast Message ✅ |
| FM-2.5 | Ignored other agent's input | Mediator Agent ✅, Group Chat ✅, Orchestrator ◐ |
| FM-2.6 | Reasoning–action mismatch | LLM-as-Judge ✅, Reflection Loop ✅ |

### Category 3 — Task Verification & Termination (FM-3.x)

| Mode | Failure | Mitigated by |
|------|---------|--------------|
| FM-3.1 | Premature termination | Orchestrator ✅, Ensemble Judge ✅ |
| FM-3.2 | No or incomplete verification | LLM-as-Judge ✅, Ensemble Judge ✅, Dead Letter Agent ◐ |
| FM-3.3 | Incorrect verification | Ensemble Judge ✅, Trust Boundary ◐ |

---

## Inverse view — what each pattern defends against

The same data, indexed by pattern. Useful when evaluating whether a pattern earns its place in your architecture.

| Pattern | Primary failure modes addressed |
|---------|-------------------------------|
| **Orchestrator** | FM-1.5 (termination conditions), FM-3.1 (premature termination), FM-2.3 (derailment), FM-1.3 (step repetition) |
| **Trust Boundary** | FM-2.3 (derailment via injection), FM-3.3 (incorrect verification by compromised agent); plus AiTM/impersonation threats from the security literature |
| **Ensemble Judge** | FM-3.2 (incomplete verification), FM-3.3 (incorrect verification), FM-3.1 (premature termination), FM-1.1 (disobey task spec) |
| **LLM-as-Judge** | FM-3.2, FM-2.6, FM-1.1 |
| **Checkpoint & Resume** | FM-2.1 (conversation reset), FM-1.3, FM-1.4 |
| **Blackboard** | FM-1.4 (context loss), FM-2.4 (information withholding) |
| **Content-Based Router** | FM-1.2 (role disobedience), FM-2.3 (derailment) |
| **Group Chat** | FM-3.2 (incomplete verification, via maker-checker), FM-2.5 (ignored input), FM-2.6 (reasoning–action mismatch) |
| **Magentic** | FM-1.3 (step repetition, via ledger), FM-1.5 (termination, via stall detection) — note: also *introduces* derailment/termination risk |
| **Reflection Loop** | FM-2.6 (reasoning–action mismatch), FM-1.1 (disobey task spec), FM-3.1 (premature termination), FM-3.2 (incomplete verification) |
| **Planning** | FM-1.1 (disobey task spec), FM-1.3 (step repetition), FM-2.3 (task derailment), FM-3.1 (premature termination) |
| **Reasoning Techniques** | FM-2.6 (reasoning–action mismatch, via ReAct/PAL), FM-3.2 (incomplete verification, via Self-Consistency/ToT), FM-1.1 |
| **Learning & Adaptation** | FM-1.1 (disobey task spec), FM-1.3 (step repetition across sessions), FM-2.6 |
| **Exploration & Discovery** | FM-1.3 (step repetition, via Knowledge Frontier), FM-1.5 (termination, via exploration budget), FM-3.2 |
| **Human-in-the-Loop (HITL)** | FM-2.2 (fail to ask for clarification), FM-2.6 (reasoning–action mismatch), FM-3.3 (incorrect verification) |
| **Resource-Aware Optimization** | FM-1.5 (termination, via hard token/USD budget guard), FM-1.3 (step repetition, via response caching) |
| **Goal Setting & Monitoring** | FM-1.5 (termination conditions), FM-2.3 (task derailment), FM-3.1 (premature termination) |
| **Prioritization** | FM-2.3 (task derailment), FM-1.1 (dependency ordering) |
| **AI Gateway** | FM-1.5 (hard tenant quota cap), provider outage failover, OWASP LLM02 PII leakage |
| **Policy-as-Code & Audit Provenance** | FM-1.1 (disobey policy spec), FM-2.6 (reasoning–action mismatch), OWASP Excessive Agency |
| **Delegated Agent Identity (OBO)** | Confused Deputy / privilege escalation (OWASP ASI03), A2A+MCP relay abuse |

---

## Security failures beyond MAST — OWASP Top 10 for Agentic Applications (2026)

MAST focuses on *capability and coordination* failures. For **adversarial and security** failures, this catalog maps the complete **OWASP Top 10 for Agentic Applications (2026 — ASI01–ASI10)** to the mitigating patterns in this repository:

| OWASP ID | Agentic Risk | Mitigated by |
|---|---|---|
| **ASI01** | **Agent Goal Hijack** | [Prompt Firewall](integration/security/prompt-firewall.md) ✅, [Interceptor / Middleware Pipeline](integration/implementation/interceptor-pipeline.md) ✅, [Planning](cognitive/planning.md) ◐ |
| **ASI02** | **Tool Misuse & Exploitation** | [Least-Privilege Tool Scope](integration/security/least-privilege-tool-scope.md) ✅, [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md) ✅, [Execution Sandbox](integration/security/execution-sandbox.md) ✅ |
| **ASI03** | **Identity & Privilege Abuse** | [Delegated Agent Identity (OBO)](integration/security/delegated-identity.md) ✅, [Least-Privilege Tool Scope](integration/security/least-privilege-tool-scope.md) ✅ |
| **ASI04** | **Agentic Supply Chain Vulnerabilities** | [Agent Card Registry](integration/discovery/agent-card-registry.md) ◐, [Trust Boundary](integration/security/trust-boundary.md) ✅, [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md) ◐ |
| **ASI05** | **Unexpected Code Execution (RCE)** | [Execution Sandbox](integration/security/execution-sandbox.md) ✅, [Human-in-the-Loop (HITL)](operations/human-in-the-loop.md) ◐ |
| **ASI06** | **Memory & Context Poisoning** | [Context Compaction & Handoff Filter](integration/context/context-compaction.md) ✅, [Prompt Firewall](integration/security/prompt-firewall.md) ✅, [Learning & Adaptation](cognitive/learning-adaptation.md) (Validation Gate) ✅ |
| **ASI07** | **Insecure Inter-Agent Communication** | [Trust Boundary](integration/security/trust-boundary.md) ✅, [Agent Proxy](integration/discovery/agent-proxy.md) ✅, [Delegated Agent Identity (OBO)](integration/security/delegated-identity.md) ✅ |
| **ASI08** | **Cascading Failures** | [Circuit Breaker](integration/resilience/circuit-breaker.md) ✅, [AI Gateway](operations/ai-gateway.md) ✅, [Resource-Aware Optimization](operations/resource-aware-optimization.md) ✅, [Execution Sandbox](integration/security/execution-sandbox.md) ◐ |
| **ASI09** | **Human-Agent Trust Exploitation** | [Human-in-the-Loop (HITL)](operations/human-in-the-loop.md) ✅, [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md) ✅ |
| **ASI10** | **Improper Error Handling & Info Disclosure** | [Exception Handler Chain](integration/implementation/exception-handler-chain.md) ✅, [Interceptor / Middleware Pipeline](integration/implementation/interceptor-pipeline.md) ✅ |

Exception-handling failures are grounded in SHIELDA (arXiv:2508.07935), and A2A+MCP protocol security threats in arXiv:2505.03864.

---

## Caveats

- **Mitigation ≠ elimination.** Patterns lower probability and contain blast radius. A system using every pattern can still fail.
- **Patterns interact.** Applying *Ensemble Judge* without *Dead Letter Agent* leaves rejected outputs nowhere to go. Read the **Related Patterns** section of each.
- **The map evolves with the taxonomy.** MAST is empirical and will be revised; so will this map. Contributions that add known-use evidence for a mitigation are especially welcome.

---

## References

- Cemri, M. et al. (2025). *Why Do Multi-Agent LLM Systems Fail?* arXiv:2503.13657. (NeurIPS 2025 Datasets & Benchmarks.)
- *SHIELDA: Structured Handling of Exceptions in LLM-Driven Agentic Workflows.* arXiv:2508.07935.
- Lee, D. & Tiwari, M. (2024). *Prompt Infection: LLM-to-LLM Prompt Injection within Multi-Agent Systems.* arXiv:2410.07283.
- *From Glue-Code to Protocols: A Critical Analysis of A2A and MCP Security.* arXiv:2505.03864.
