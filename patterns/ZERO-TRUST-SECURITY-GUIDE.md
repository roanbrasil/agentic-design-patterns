# Zero Trust & Secure AI System Design Principles

*Separating **Behavior, Identity, and Controls (BIC)**, decomposing **Atomic Privileges**, measuring **Effective Authority**, enforcing independent **Identity & Execution Boundaries**, and applying **Graduated Autonomy** across agentic systems.*

---

![Zero Trust Agentic Architecture (BIC Model) — separating Behavior (Untrusted Planner), Identity & Policy (Identity Boundary), and Controls & Runtime (Fail-Closed Execution Boundary) with Purposeful Audit & SIEM](../img/bic-zero-trust-architecture.png)

---

## 1. The Core Principle: Separation of Cognition and Action (BICO Model)

> **Treat the Model as an untrusted planner.** Prompts shape *behavior*; they are **never** security boundaries.

A secure agentic system strictly separates four reinforcing layers — the **BICO Model** (*Behavior · Identity · Controls · Observability*):

| Domain | Components | Security Rule |
|---|---|---|
| **Behavior (Cognition)** | Mission, system prompts, agent files, LLM reasoning | Proposes intent and plans — **never decides authorization** |
| **Identity** | Human principal (`sub`), agent identity (`act`), Data Scope / Policy Engine, short-lived credentials (IAM / PAM) | Determines *who* is acting, on whose behalf, and what authority is delegated |
| **Controls (Action)** | Runtime environment, OS/container/microVM isolation, narrow tools, network egress, target APIs | Independently enforces **fail-closed** boundaries *outside* the model |
| **Observability** | End-to-end traces, SIEM security events, policy/approval records | Provides forensic evidence reconstructing *what happened, under whose authority, and why it was allowed* |

> **Critical Harness Distinction:** A Harness provides orchestration, state, logging, and tool wrappers — but **a Harness is not a full security control if the agent can still act outside it** (e.g., spawning arbitrary shells, reading host env vars, or making direct outbound network calls).

> **Control Decay & Default-Deny:** Security controls decay over time as ad-hoc exceptions accumulate (*control decay*). Always start **default-deny → incremental enablement → continuous auditing**, and layer independent controls (**Defense in Depth**) so no single failure compromises the system. For AI-assisted coding, keep CI test suites **out-of-band** from the agent's write scope so the agent cannot reward-hack its own verification tests.

### Alignment Governs Generation; Systems Govern Execution (ACE)
Training-time alignment (SFT, RLHF, DPO, Constitutional AI, adversarial training) shifts output token probabilities *before runtime* — it never enforces what an agent can **Access, Change, or Execute (ACE)**. Two operational consequences follow:
1. **Agents can cause harm without violating alignment:** A fully aligned model operating with over-broad authority (or retaining short-lived credentials inside long-lived memory/logs) causes incidents purely through excess permissions (e.g., `CVE-2025-53773`, where indirect prompt injection in a README abused unapproved disk-write/execution authority).
2. **Alignment Tax & Defensive Refusal Bias:** Pushing model refusal thresholds too high degrades legitimate authorized workflows (such as blue-team hardening or security analysis). Always evaluate **both** *harmful compliance* and *false-positive over-refusal* in your [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md) rather than relying on model refusals as your access control layer.

---

## 2. Effective Authority & Atomic Privileges

Most enterprise agent failures stem from **over-permissioned Effective Authority** — what an agent can *actually* do once all OAuth grants, inherited host user rights, and downstream entitlements resolve (not merely what the developer intended).

To apply **Least Privilege**, decompose every agent capability into indivisible **Atomic Privileges** and enforce each across an independent security boundary:

| Category | Atomic Privilege Examples | Primary Mitigating Pattern |
|---|---|---|
| **Filesystem R/W** | Read dir, read file, append, delete | [Execution Sandbox](integration/security/execution-sandbox.md) (read-only mounts, no host FS/Docker socket) |
| **Network & Egress** | Connect to host, resolve DNS, bind port | [Trust Boundary](integration/security/trust-boundary.md) (deny-by-default egress allowlist) |
| **Secrets & Env Vars** | Read API token, decrypt key, mint short-lived token | Dedicated Secrets Manager + [AI Gateway](operations/ai-gateway.md) (zero ambient host secrets) |
| **Database & APIs** | `SELECT` specific table vs. `UPDATE`/`DELETE`/migration | Narrow [Tool Provider](integration/context/tool-provider.md) + [Least-Privilege Tool Scope](integration/security/least-privilege-tool-scope.md) |
| **Binary / Shell Exec** | Run arbitrary binary or `sudo` | [Execution Sandbox](integration/security/execution-sandbox.md) (non-root, seccomp/AppArmor, ephemeral microVM) |
| **Memory & Context** | Read session memory, write long-term memory, search vector store | [Context Compaction & Handoff Filter](integration/context/context-compaction.md) (provenance tags) |
| **Human Output / Money APIs** | Post Slack/email, refund, purchase, deploy, revoke | [Policy-as-Code](operations/policy-as-code-governance.md) + [HITL](operations/human-in-the-loop.md) + [Idempotent Agent](integration/implementation/idempotent-agent.md) |
| **Sub-Agent Delegation** | Spawn sub-agents or pass credentials downstream | [Delegated Agent Identity (OBO)](integration/security/delegated-identity.md) + [Cryptographic Attestation](integration/security/cryptographic-attestation.md) |

### The Security Domain Rule
> **Components may share a security domain only when compromise of one is already assumed to permit compromise of the others.**

Whenever there is a change in **identity, tenant, environment (dev/prod), data classification, network exposure, or failure impact**, place an independently enforced security boundary between them.

---

## 3. Identity Boundary vs. Execution Boundary (Zero Trust Stack)

No single agent development framework (LangGraph, CrewAI, Strands, ADK) delivers Zero Trust by default. Complete Zero Trust (NIST SP 800-207 + CISA ZTMM) composes five layers:

| Layer | Examples | Role |
|---|---|---|
| **Agent Framework (Behavior)** | LangGraph, CrewAI, Strands, Google ADK, MAF | Coordinates reasoning, state, loops, and tool calls |
| **Identity Layer (IAM)** | Entra ID, Okta, Auth0, Cognito, SPIFFE / **IETF WIMSE** | Authenticates humans and agent workloads with cryptographic Workload Identity Tokens (WIT/WPT) |
| **Privileged Access (PAM)** | JIT roles, Secret Brokers, STS Token Exchange | Issues short-lived, scoped credentials for high-impact ops |
| **Authorization Layer** | OPA, AWS Cedar, RBAC/ABAC | Deterministic allow/deny/HITL decisions at the **Identity Boundary** |
| **Runtime Security Layer** | MicroVMs, gVisor, non-root containers, egress policy | Enforces **fail-closed** isolation at the **Execution Boundary** |

**The Central Zero Trust Test:** *Does the target environment (DB, cloud API, payment service) independently enforce authorization and fail closed — even if the model, prompt, and upstream orchestrator are completely compromised?*

---

## 4. Narrow, Purpose-Built Tools

Every tool is a security boundary. Prefer narrow, typed, single-purpose tools over general-purpose capabilities:

| Avoid (Broad Blast Radius) | Preferred (Narrow & Auditable) |
|---|---|
| `run_arbitrary_sql(query)` | `get_customer_billing_status(customer_id)` |
| `run_shell_command(cmd)` | `restart_service(service="payments", env="staging")` |
| `manage_cloud_infra(action)` | `request_scale_up(service="api", replicas=4)` |

---

## 5. Seven-Level Graduated Autonomy & Automated Pre-Controls

Introduce autonomy progressively rather than jumping straight to unconstrained write access:

1. **Advisory only** — disconnected from systems; human acts separately.
2. **Read-only access** — summarizes, classifies, and recommends; zero mutations.
3. **Draft mode** — prepares emails, PRs, tickets, or configs; human/workflow submits.
4. **Human-in-the-Loop (HITL)** — pauses before execution until a human reviews full context (intent, policy, affected resources, rollback plan) and signs off.
5. **Reversible low-risk actions** — narrow, easily undone, heavily logged writes (e.g., creating a feature branch).
6. **Human-on-the-Loop (HOTL)** — acts automatically while operators monitor alerts and retain instant override/kill-switch.
7. **Automated with deterministic policy approval** — executes only when deterministic Policy-as-Code verifies all constraints and budgets.

> **Automated Controls Before Human Approval:** Always run schema validation, tool allowlisting, parameter constraints, dry-run/preview, rate/budget limits, and Policy-as-Code *before* escalating to a human — eliminating alert fatigue and making every approval decision an auditable security boundary.

---

## 6. Runtime Hardening & Purposeful Security Logging (SIEM vs. APM)

### Runtime Hardening Checklist
- **No open services / non-root:** Disable unused ports/daemons; never run agent containers as `root` or `--privileged`.
- **Filesystem:** Read-only rootfs; never mount host `/`, Docker socket, SSH keys, or cloud credentials.
- **Egress:** Deny-by-default outbound firewall/DNS allowlist + egress logging to catch exfiltration and C2 callbacks.
- **Secrets:** Fetch from a dedicated Secrets Manager; separate dev/staging/prod credentials; scrub secrets from all logs.

### Purposeful Security Logging (Avoid the Logging Cost Trap)
Don't dump every debug log into an expensive SIEM. Split signals by purpose and tier storage (**Hot → Warm → Cold**):
- **SIEM (Long-term forensic & compliance value):** Authentication/token issuance, Policy-as-Code verdicts, HITL approvals (recorded *at the point of enforcement*), administrative/permission changes, high-impact transactions, and special security anomalies (secret access, cross-tenant attempts, prompt-injection blocks, sandbox violations).
- **Observability / APM (OTel `gen_ai.*`):** Latency, token usage, retries, tool-call frequency, memory R/W metrics, and debug traces.

---

## References

- Borges, D. & Campbell, D. (2026). *Securing AI Systems*, Chapters 1, 2 & 4 (BICO, Alignment vs. Authority, Secure Design Principles). O'Reilly Media.
- NIST SP 800-207 (2020). *Zero Trust Architecture* & NIST SP 1800-18 (*Privileged Access Management*).
- IETF WIMSE Working Group (2025/2026). *Workload Identity in Multi-System Environments (`draft-ietf-wimse-arch`).*
- CISA (2023). *Zero Trust Maturity Model v2.0.*
- Obsidian Security. *Least Privilege for AI Agents (Effective Authority).*
- BeyondTrust. *AI Agent Identity Governance & Least Privilege.*
- [`AI-THREAT-MODELING-GUIDE.md`](AI-THREAT-MODELING-GUIDE.md) · [`GOVERNANCE-STANDARDS.md`](GOVERNANCE-STANDARDS.md) · [`FAILURE-MAP.md`](FAILURE-MAP.md) · [`AGENTICOPS-GUIDE.md`](AGENTICOPS-GUIDE.md).
