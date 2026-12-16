# AI Threat Modeling & Capability-Risk Guide

*A repeatable, architecture-first method for threat modeling probabilistic AI and multi-agent systems — mapping AI-specific trust boundaries, non-linear blast radius, multimodal attack surfaces, and operator degradation.*

---

![AI Threat Modeling & Capability-Risk Curve — non-linear escalation from No Tools to Read Tools to Write/External Comms to Admin Tools alongside the 4-step AI Threat Modeling methodology](../img/ai-threat-modeling.png)

---

## 1. Why AI Systems Require Calibrated Threat Modeling

Classic methods (STRIDE, PASTA, attack trees) assume deterministic execution: a permission check either exists or it does not. LLM-based systems bend three foundational assumptions:

1. **Stochastic Execution Paths:** The same input can yield different tool calls or interpretations across runs. A 0.05% edge case looks "safe" in a 50-test prototype, yet triggers **100,000 times/day** at 200M requests.
2. **Collapsed Data and Control Planes:** System prompts, user text, retrieved RAG documents, tool responses, and multimodal inputs all enter the same token context. Every untrusted data source is a potential instruction channel.
3. **Over-Broad Latent Capability:** A support agent's base model still knows how to write SQL, shell scripts, and phishing emails. Threat models must evaluate **what the model + tools can execute**, not merely what the prompt intended.

---

## 2. The Six AI-Specific Trust Boundaries

Every AI threat model should inspect six boundaries where trust assumptions shift — and verify which ones rely on probabilistic model compliance vs. deterministic Harness enforcement:

| Trust Boundary | What Fails When Unenforced | Hard Control Pattern |
|---|---|---|
| **1. System Prompt ↔ User Input** | Crafted user input overrides or leaks behavioral instructions | [Layered Guardrails](integration/security/layered-guardrails.md), [Prompt Firewall](integration/security/prompt-firewall.md) |
| **2. Model Reasoning ↔ Tool Execution** | Manipulated model intent turns directly into side effects | [Policy-as-Code](operations/policy-as-code-governance.md), [HITL](operations/human-in-the-loop.md), [Execution Sandbox](integration/security/execution-sandbox.md) |
| **3. Training / Model Updates ↔ Inference** | Upstream model snapshot changes shift refusal/tool behavior; poisoned fine-tuning persists in weights | Pinned model snapshots + [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md) |
| **4. Retrieved Context (RAG) ↔ Instructions** | Writable wikis, tickets, or drives inject indirect instructions into every user's context | Ingestion validation + [Context Compaction & Handoff Filter](integration/context/context-compaction.md) (provenance tagging) |
| **5. Agent ↔ Agent (Multi-Agent)** | Compromised upstream agent forwards poisoned tasks or causes transitive privilege inheritance | [Delegated Identity (OBO)](integration/security/delegated-identity.md), [Cryptographic Attestation](integration/security/cryptographic-attestation.md) |
| **6. Operator ↔ Model (Cognitive)** | Automation bias turns human approval into rubber-stamping over time | Automated pre-controls + [Declarative Generative UI](operations/declarative-generative-ui.md) + [Graduated Autonomy](ZERO-TRUST-SECURITY-GUIDE.md#5-seven-level-graduated-autonomy--automated-pre-controls) |

---

## 3. Attack Surfaces by Architecture

Scope threat modeling to your actual architecture — and always enumerate **multimodal channels** (embedded text in images/PDFs, audio, video frames) as separate injection surfaces:

| Architecture | Primary Attack Surface | Commonly Missed Surface |
|---|---|---|
| **Single-Model API** | Direct user prompt | Downstream consumer rendering model output (XSS, SQL, templates) |
| **RAG Pipeline** | Writable knowledge sources (wikis, shared drives, tickets) | Chunking/ingestion pipeline preserving adversarial instructions intact |
| **Tool-Augmented Agent** | Tool capabilities & parameter bounds | **Tool outputs** (web/API/DB data) re-entering context as indirect injection |
| **Multi-Agent Orchestrator** | Orchestrator authority & inter-agent messages | **Emergent exfiltration chains** (Agent A reads + Agent B formats + Agent C emails) |
| **Fine-Tuned / Self-Hosted** | Training/fine-tuning data sourced from untrusted feedback | Unverified upstream base-model weights from public registries |

---

## 4. The Capability-Risk Curve (Non-Linear Blast Radius)

Risk does not scale linearly as you add tools — each capability tier multiplies the impact of every existing injection or reasoning flaw:

| Capability Tier | Dominant Risk | Required Minimum Controls |
|---|---|---|
| **No Tools (Text Only)** | Reputational / policy embarrassment | Input/output guardrails + downstream output encoding |
| **Read Tools / RAG** | Data exposure & indirect injection | Scoped read ACLs, rate limits per session, provenance tagging |
| **Write Tools (+ External Comms)** | Data integrity, fraud & exfiltration | Fixed templates (no free-text external emails), aggregate daily caps, idempotency, Policy-as-Code |
| **Admin / Infra Tools** | Catastrophic system compromise | PAM / JIT credentials, mandatory multi-party HITL, ephemeral sandboxes, immutable SIEM audit |

> **Day-One Contractor Heuristic:** Do not grant an autonomous agent permissions you would not hand to a brand-new external contractor on their first morning.

### The Lethal Trifecta (Fast Red-Team Shortcut)
Coined by Simon Willison (2025), an agentic system has all preconditions for a data-exfiltration incident whenever three traits coexist simultaneously:
1. **Access to private/sensitive data** (DBs, internal docs, secrets, PII)
2. **Exposure to untrusted input** (web pages, emails, tickets, third-party tool outputs)
3. **Ability to communicate externally** (outbound HTTP, email, Slack, external APIs — or even a chat reply rendered to an attacker)

**Architectural rule:** Break at least one leg of the trifecta (or place hard deterministic controls — egress allowlists, fixed templates, Policy-as-Code, HITL — across the boundary).

### AI Supply Chain: Slopsquatting & Shared Skills
- **Slopsquatting:** Attackers register frequently hallucinated package names in public registries (PyPI/npm) to hijack AI-generated code installations. Always verify SBOMs, lockfiles, and run automated dependency/secret scanners in CI.
- **Shared Prompt / Skill Libraries:** Treat third-party `SKILL.md` files and MCP servers as executable supply-chain artifacts — scan for embedded prompt injections and pin manifest hashes ([Cryptographic Attestation](integration/security/cryptographic-attestation.md)).

---

## 5. Calibrating Likelihood, Actors & Operator Decay

When scoring a **Risk Matrix (`Likelihood × Impact`)** for AI systems:

- **Recalibrate Likelihood Upward:** Natural-language payloads have near-zero exploit development cost, and vulnerabilities chain easily (e.g., prompt leak → tool discovery → exfiltration). Account for both deliberate adversaries and **accidental attackers** (legitimate users triggering compound tool actions at scale).
- **Model the Operator as a Degrading Control:** Plan for *approval fatigue*, *monitoring fatigue*, *copy-paste injection*, and *gradual trust creep* (read → write → prod credentials). Measure human override rates in [AgenticOps](AGENTICOPS-GUIDE.md) and ensure deterministic Harness controls hold even when human review weakens.

---

## 6. Crosswalk with CSA MAESTRO (7-Layer Agentic Threat Model)

The **Cloud Security Alliance (CSA) MAESTRO** framework complements BICO and OWASP ASI by decomposing agentic threat modeling into seven explicit architectural layers:

| MAESTRO Layer | Primary Threats | Defending Patterns in This Catalog |
|---|---|---|
| **L1 — Foundation Models** | Jailbreaks, model poisoning, snapshot drift | [Layered Guardrails](integration/security/layered-guardrails.md), [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md) |
| **L2 — Data Operations** | RAG indirect injection, vector/memory poisoning, PII leakage | [Context Compaction & Handoff Filter](integration/context/context-compaction.md), [AI Gateway](operations/ai-gateway.md) |
| **L3 — Agent Frameworks** | Tool misuse, runaway loops, prompt hijacking | [Least-Privilege Tool Scope](integration/security/least-privilege-tool-scope.md), [Circuit Breaker](integration/resilience/circuit-breaker.md) |
| **L4 — Deployment & Infrastructure** | Container escape, RCE, lateral egress | [Execution Sandbox](integration/security/execution-sandbox.md), [Trust Boundary](integration/security/trust-boundary.md) |
| **L5 — Evaluation & Observability** | Unmonitored drift, missing forensic traces, eval gaming | [Goal Setting & Monitoring](operations/goal-setting-monitoring.md), [AgenticOps Guide](AGENTICOPS-GUIDE.md) |
| **L6 — Security & Compliance** | Over-broad Effective Authority, missing audit provenance | [Delegated Identity (OBO)](integration/security/delegated-identity.md), [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md) |
| **L7 — Agent Ecosystem** | Malicious MCP servers, rogue A2A peers, poisoned `SKILL.md` | [Cryptographic Attestation](integration/security/cryptographic-attestation.md), [Agent Card Registry](integration/discovery/agent-card-registry.md) |

---

## References

- Borges, D., Campbell, D., & Dawson, A. (2026). *Securing AI Systems*, Chapters 1 & 3. O'Reilly Media.
- Cloud Security Alliance (2025). *MAESTRO: Agentic AI Threat Modeling Framework.*
- Willison, S. (2025). *The Lethal Trifecta for AI Agents.* simonwillison.net.
- Wallace, E. et al. (2024). *The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions.* arXiv:2404.13208.
- Parasuraman, R. & Riley, V. (1997). *Humans and Automation: Use, Misuse, Disuse, Abuse.* Human Factors.
- [`ZERO-TRUST-SECURITY-GUIDE.md`](ZERO-TRUST-SECURITY-GUIDE.md) · [`FAILURE-MAP.md`](FAILURE-MAP.md) · [`GOVERNANCE-STANDARDS.md`](GOVERNANCE-STANDARDS.md).
