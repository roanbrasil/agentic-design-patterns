# Governance, Security & Compliance Standards Crosswalk

*How international ISO standards, regulatory frameworks, and security taxonomies map directly to executable Harness patterns in this catalog.*

Governance in agentic AI fails when it lives only in PDF policies or system prompts. Every control in major international standards — **ISO/IEC 42001**, **ISO/IEC 23894**, **ISO/IEC 27001**, **ISO/IEC 42005**, **NIST AI RMF**, **EU AI Act**, **OWASP Agentic Top 10 (2026)**, and **MITRE ATLAS** — maps to concrete, testable architectural patterns enforced inside the **Harness**.

---

## 1. Standards Overview

| Standard / Framework | Scope | Core Engineering Demand for Agentic Systems |
|---|---|---|
| **ISO/IEC 42001:2023** | AI Management System (AIMS) | Lifecycle governance, risk controls, human oversight, impact documentation, and continuous monitoring of AI systems |
| **ISO/IEC 23894:2023** | AI Risk Management | Systematic identification, assessment, and mitigation of AI-specific operational and safety risks |
| **ISO/IEC 42005:2025** | AI System Impact Assessment | Evaluating societal, individual, and organizational impacts before deploying autonomous decision systems |
| **ISO/IEC 27001 / 27002** | Information Security Management (ISMS) | Access control, least privilege, cryptographic identity, network isolation, audit logging, and supply-chain security |
| **NIST AI RMF 1.0 + AI 600-1** | AI Risk Management & GenAI Profile | Four operational functions — *Govern, Map, Measure, Manage* — including evals, red-teaming, provenance, and incident response |
| **EU AI Act (2024/1689)** | Legal Regulation (High-Risk AI) | Art. 9 (Risk Mgmt), Art. 12 (Automatic Record-Keeping / Logging), Art. 14 (Effective Human Oversight), Art. 15 (Accuracy, Robustness & Cybersecurity) |
| **OWASP Top 10 for Agentic Apps (2026)** | Agentic Threat Taxonomy (ASI01–ASI10) | Concrete mitigations for Goal Hijack, Tool Misuse, Identity Abuse, Supply Chain, RCE, Memory Poisoning, Inter-Agent Comm, Cascading Failures |
| **MITRE ATLAS** | Adversarial Threat Matrix for AI | Defense against prompt injection, data/memory poisoning, model evasion, and agentic tool exfiltration |
| **CSA MAESTRO** | 7-Layer Agentic AI Threat Modeling (Cloud Security Alliance) | Layer-by-layer threat modeling across Foundation Models, Data Ops, Agent Frameworks, Deployment Infra, Evaluation/Observability, Security/Compliance, and Agent Ecosystems |
| **IETF WIMSE** | Workload Identity in Multi-System Environments | Standardized cryptographic workload identity tokens (WIT/WPT) and cross-domain delegation chains for multi-agent workloads |
| **NIST CAISI** | Center for AI Standards and Innovation (evolution of US AISI) | Standardized red-teaming, agentic safety evaluations, and autonomous system security benchmarks |
| **SOC 2 (Trust Services Criteria)** | Enterprise Operational Controls | Security, availability, processing integrity, confidentiality, and tamper-evident audit trails |

---

## 2. Control-to-Pattern Crosswalk

Use this matrix during architecture reviews, security threat modeling, and compliance audits to trace every standard requirement directly to its implementing pattern(s):

| Control Domain | Standards / Articles | Implementing Patterns in This Catalog |
|---|---|---|
| **Deterministic Governance & Policy Enforcement** | ISO 42001 (A.6, A.8) · NIST Govern · EU AI Act Art. 9 | [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md), [Interceptor / Middleware Pipeline](integration/implementation/interceptor-pipeline.md) |
| **Effective Human Oversight & Stop Mechanisms** | ISO 42001 (A.9) · EU AI Act Art. 14 · OWASP ASI09 | [Human-in-the-Loop (HITL)](operations/human-in-the-loop.md), [Declarative Generative UI](operations/declarative-generative-ui.md), [Human-on-the-Loop Guide](../agent-driven-design/guides/human-on-the-loop.md) |
| **Tamper-Evident Logging & Provenance** | ISO 42001 (A.6.2.8) · ISO 27001 (A.8.15) · EU AI Act Art. 12 · SOC 2 | [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md), [AI Gateway](operations/ai-gateway.md), [ADD Observability](../agent-driven-design/production/observability/README.md) |
| **Access Control, Least Privilege & Identity** | ISO 27001 (A.5.15, A.8.2) · OWASP ASI02, ASI03 · IETF WIMSE | [Least-Privilege Tool Scope](integration/security/least-privilege-tool-scope.md), [Delegated Agent Identity (OBO)](integration/security/delegated-identity.md), [Trust Boundary](integration/security/trust-boundary.md) |
| **Prompt Injection & Adversarial Defense** | EU AI Act Art. 15 · MITRE ATLAS · CSA MAESTRO · OWASP ASI01, ASI06 | [Layered Guardrails](integration/security/layered-guardrails.md), [Prompt Firewall](integration/security/prompt-firewall.md), [Context Compaction & Handoff Filter](integration/context/context-compaction.md), [AI Gateway](operations/ai-gateway.md) |
| **Cryptography, Attestation & Supply-Chain Pinning** | ISO 27001 (A.8.24) · OWASP ASI04, ASI07 · IETF WIMSE | [Cryptographic Attestation & Signed Messages](integration/security/cryptographic-attestation.md), [Delegated Agent Identity (OBO)](integration/security/delegated-identity.md) |
| **Code Execution Isolation (RCE Prevention)** | ISO 27001 (A.8.9, A.8.22) · OWASP ASI05 | [Execution Sandbox](integration/security/execution-sandbox.md), [Trust Boundary](integration/security/trust-boundary.md) |
| **Data Privacy, PII Redaction & Residency** | ISO 27001 / 27701 · GDPR · EU AI Act Art. 10 | [AI Gateway](operations/ai-gateway.md) (ingress DLP), [Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md) (region rules) |
| **Accuracy, Evaluation & Continuous Monitoring** | ISO 42001 (Cl. 9) · NIST Measure / CAISI · EU AI Act Art. 15 | [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md), [LLM-as-Judge](integration/evaluation/llm-as-judge.md), [Ensemble Judge](integration/evaluation/ensemble-judge.md), [Goal Setting & Monitoring](operations/goal-setting-monitoring.md), [ADD Evals](../agent-driven-design/production/evals/README.md) |
| **Resilience, Availability & Cascading Failure Control** | ISO 23894 · ISO 27001 (A.5.30) · OWASP ASI08 · SOC 2 | [Circuit Breaker](integration/resilience/circuit-breaker.md), [Checkpoint & Resume](integration/resilience/checkpoint-resume.md), [Dead Letter Agent](integration/resilience/dead-letter-agent.md), [Idempotent Agent](integration/implementation/idempotent-agent.md), [Saga](integration/coordination/saga.md), [Resource-Aware Optimization](operations/resource-aware-optimization.md) |
| **Structured Error Handling & Non-Disclosure** | ISO 27001 · OWASP ASI10 · SHIELDA | [Exception Handler Chain](integration/implementation/exception-handler-chain.md), [Interceptor / Middleware Pipeline](integration/implementation/interceptor-pipeline.md) |

---

## 3. Practical Compliance Architecture Principle

> **Never rely on the Model to satisfy an ISO, SOC 2, or regulatory control.**

In **Agent-Driven Design (ADD)** terms:
- **Probabilistic controls** (system prompts, model alignment) reduce error rates but **cannot be audited as hard guarantees**.
- **Deterministic Harness controls** (AI Gateway, Policy-as-Code, OBO Delegated Identity, Execution Sandbox, HITL Gates, Immutable Audit Logs) produce verifiable evidence that auditors and security teams can test in CI.

See [`ZERO-TRUST-SECURITY-GUIDE.md`](ZERO-TRUST-SECURITY-GUIDE.md), [`agent-driven-design/guides/hdd-vs-ldd.md`](../agent-driven-design/guides/hdd-vs-ldd.md), and [`patterns/FAILURE-MAP.md`](FAILURE-MAP.md) for the full reliability + security engineering picture.

---

## References

- ISO/IEC 42001:2023 — *Information technology — Artificial intelligence — Management system.*
- ISO/IEC 23894:2023 — *Information technology — Artificial intelligence — Guidance on risk management.*
- ISO/IEC 42005:2025 — *Information technology — Artificial intelligence — AI system impact assessment.*
- ISO/IEC 27001:2022 — *Information security, cybersecurity and privacy protection.*
- NIST (2023/2024). *AI Risk Management Framework (AI RMF 1.0) & Generative AI Profile (NIST AI 600-1).*
- European Union (2024). *Regulation (EU) 2024/1689 (EU AI Act).*
- OWASP (2026). *OWASP Top 10 for Agentic Applications (ASI01–ASI10).*
- MITRE (2025). *ATLAS — Adversarial Threat Landscape for Artificial-Intelligence Systems.*
- Cloud Security Alliance (2025). *MAESTRO: Agentic AI Threat Modeling Framework.*
- IETF WIMSE Working Group (2025/2026). *Workload Identity in Multi-System Environments (`draft-ietf-wimse-arch`).*
- NIST CAISI (2025/2026). *Center for AI Standards and Innovation — Agentic Evaluation & Security Guidance.*
