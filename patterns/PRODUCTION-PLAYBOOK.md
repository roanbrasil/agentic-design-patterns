# Production Agentic Engineering Playbook

*A practical guide to **SLM vs. Frontier Models**, **Orchestration Tax & AI FinOps**, **Specs as Leverage**, **Building Trustworthy Systems**, **Scaling Without Lock-In**, **Agentic Readiness**, and **Measuring ROI & Risks**.*

---

![Production Agentic Engineering Playbook — 4-quadrant guide covering SLM vs Frontier & AI FinOps, Scaling Without Lock-In, Trustworthy Systems & Specs, and ROI, Risk & Agentic Readiness](../img/production-playbook.png)

---

## 1. When to Use SLMs (Small Language Models) vs. Frontier Models

Defaulting every agent step to a frontier reasoning model destroys unit economics and latency. Defaulting everything to a 7B SLM destroys reliability on ambiguous tasks. Match model size to **cognitive role**:

| Task / Agent Role | Use **SLM** (3B–14B / Flash / Mini / Local) | Use **Frontier / Reasoning Model** |
|---|---|---|
| **Intent routing & classification** | ✅ Ideal (fast, cheap, high accuracy with few-shot/fine-tuning) | ❌ Overkill |
| **Structured extraction & schema formatting** | ✅ Ideal (especially with constrained decoding) | ❌ Overkill |
| **Input/output guardrail & PII classifiers** | ✅ Ideal (<50ms latency, run in parallel) | ❌ Too slow/expensive |
| **Narrow, repetitive tool execution** | ✅ Great when tool schema is tight (≤8 tools) | 🟡 Only if tool args require deep judgment |
| **Edge / on-prem / strict air-gapped privacy** | ✅ Mandatory when data cannot leave VPC/device | ❌ Cloud-only |
| **Open-ended planning & decomposition** | ❌ Misses edge cases & dependencies | ✅ Ideal ([Planning](cognitive/planning.md)) |
| **Ambiguous multi-hop reasoning / synthesis** | ❌ Hallucinates under nuance | ✅ Ideal ([Reasoning Techniques](cognitive/reasoning-techniques.md)) |
| **Complex coding / security / legal audit** | ❌ High false-negative rate | ✅ Ideal |
| **Subtle rubric evaluation (LLM-as-Judge)** | ❌ Weak calibration on nuanced rubrics | ✅ Ideal ([LLM-as-Judge](integration/evaluation/llm-as-judge.md)) |

> **Production Champion Pattern — Frontier Planner + SLM Executors:** Use a Frontier model once at the top to draft the plan or evaluate complex verdicts, and dispatch tactical steps to SLMs via [Resource-Aware Optimization](operations/resource-aware-optimization.md) (with confidence cascading). Typical result: **60–85% cost reduction** at equivalent task accuracy — plus a **smaller security attack surface**, because narrow, purpose-built models carry far less latent over-broad capability than generalist frontier models (analogous to minimal containers vs. full VMs).

---

## 2. Orchestration Tax & AI FinOps

### The Orchestration Tax
Every extra agent hop in a multi-agent graph imposes a real, compounding tax:
1. **Compounding Error Rate:** If each independent step succeeds with probability $p = 0.95$, a 6-step unverified chain succeeds only $0.95^6 \approx 73.5\%$ of the time — and a 12-step chain drops to $54\%$.
2. **Context Re-Transmission Cost:** Each handoff re-sends overlapping context unless pruned via [Context Compaction & Handoff Filter](integration/context/context-compaction.md).
3. **Tail Latency & Debugging Complexity:** Each hop adds network + LLM TTFT latency and makes root-cause attribution harder.

**Rule:** Never split one agent into two unless domain boundaries, tool-count limits, security isolation, or independent team ownership *earn* the Orchestration Tax.

### AI FinOps Metrics That Actually Matter
Stop optimizing raw **cost per 1k tokens** in isolation — a cheap model that loops 5 times and escalates to a human costs *more* than a stronger model that resolves the task on pass 1. Track:
- **Cost per Resolved Task:** `total_llm_and_tool_spend / successfully_resolved_tasks`
- **Token Waste Rate:** % of tokens spent on failed retries, stalled loops, or unused tool schemas ([Progressive Skill Disclosure](integration/context/progressive-skill-disclosure.md))
- **SLM Offload % & Cache Hit Ratio:** % of calls served by cache ($0) or small tiers via [AI Gateway](operations/ai-gateway.md)
- **Tenant Chargeback / Showback:** Virtual-key attribution per business unit and workflow.

---

## 3. Specs as Leverage & Quality Gates

In agentic engineering (especially coding and autonomous workflows), **precision in the specification is the highest-leverage multiplier**:
- **Vague prompt:** *"Improve the checkout report."* → unbounded loops, subjective output, wasted tokens (**F12 failure**).
- **Executable spec:** Explicit acceptance criteria, typed I/O contracts, forbidden actions, and golden examples → agents converge in fewer iterations with verifiable stopping conditions.
- **Quality Gates (Evals in CI):** Never ship prompt, model, retrieval, or policy changes on "vibe checks." Enforce [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md) so every PR proves Output Accuracy, Tool Trajectory Accuracy, and 100% Critical Safety Pass Rate.

---

## 4. Building Trustworthy Agentic Systems

Trustworthiness is an **architectural property of the Harness**, not a promise in a system prompt:
1. **Deterministic Controls over Probabilistic Prompts:** Enforce financial limits, data residency, and approvals in [Policy-as-Code](operations/policy-as-code-governance.md) and [HITL](operations/human-in-the-loop.md), never in prose instructions.
2. **Zero-Trust Identity & Cryptography:** Propagate attenuated user + agent scopes ([Delegated Identity](integration/security/delegated-identity.md)) and verify signed envelopes + SHA-256 tool-manifest pins ([Cryptographic Attestation](integration/security/cryptographic-attestation.md)).
3. **Blast-Radius Containment:** Isolate code execution in [Execution Sandboxes](integration/security/execution-sandbox.md) and wrap every boundary with [Layered Guardrails](integration/security/layered-guardrails.md).
4. **Standards Alignment:** Map controls directly to **ISO/IEC 42001**, **ISO/IEC 27001**, **NIST AI RMF**, **EU AI Act**, and **OWASP Agentic Top 10 (2026)** via [`GOVERNANCE-STANDARDS.md`](GOVERNANCE-STANDARDS.md).

---

## 5. Scaling Without Vendor Lock-In

Frameworks and model leaders rotate every 6 months. Keep your architecture portable across all five layers:

| Architectural Layer | Lock-In Trap | Portable Open Standard / AAIF Project |
|---|---|---|
| **Model Inference** | Hard-coded vendor SDK calls & proprietary response schemas | [AI Gateway](operations/ai-gateway.md) (**AAIF `agentgateway` / `Agent Router`**) + **AAIF `Open Responses`** |
| **Tools, Skills & Repo Context** | Framework-specific plugin wrappers & ad-hoc system prompts | **AAIF `MCP`**, **AAIF `Agent Skills` (`SKILL.md`)**, **AAIF `AGENTS.md`** ([Tool Provider](integration/context/tool-provider.md), [Progressive Skill Disclosure](integration/context/progressive-skill-disclosure.md)) |
| **Inter-Agent Handoffs** | Proprietary multi-agent graph runtime | **AAIF `A2A`** ([Agent Card Registry](integration/discovery/agent-card-registry.md)) + event brokers (Kafka / Iggy / [Chaski](https://github.com/roanbrasil/chaski)) |
| **Sandbox & Evaluation** | Proprietary cloud-only code runners & closed eval harnesses | **AAIF `OpenSandbox`** ([Execution Sandbox](integration/security/execution-sandbox.md)) + **AAIF `OpenEnv`** ([Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md)) |
| **User Interface** | Framework-locked chat components | **AG-UI** + **A2UI** ([Declarative Generative UI](operations/declarative-generative-ui.md)) |
| **Observability & Policy** | Vendor-proprietary tracing & hardcoded auth | **OpenTelemetry GenAI (`gen_ai.*`)** + **OPA / Cedar** + **OAuth 2.0 (RFC 8693) / SPIFFE** |

---

## 6. Evaluating ROI, Risks & How to Measure

### The Agentic ROI Formula
$$\text{Net ROI} = (\text{Labor/Time Saved} + \text{Error Reduction} + \text{Revenue/Speed Lift}) - (\text{Inference \& Tool Cost} + \text{Harness Build/Ops} + \text{Expected Risk Cost})$$

Where $\text{Expected Risk Cost} = P(\text{incident}) \times \text{Blast Radius}$. Deterministic Harness controls (Policy-as-Code, HITL, Sandbox, Idempotency) directly shrink **both** $P(\text{incident})$ and Blast Radius — making governance an **ROI enabler**, not just a compliance cost.

### How to Measure (Before & After)
1. **Always benchmark against a non-agentic baseline** (deterministic rules, SQL/ML baseline, or human SLA — see [AML Triage Agent](https://github.com/roanbrasil/aml-triage-agent) comparing an agent against a gradient-boosting baseline).
2. **Track 4 Balanced Scorecards:**
   - **Effectiveness:** Task Completion Rate (TCR), Golden Output Accuracy, Trajectory Adherence.
   - **Efficiency (FinOps):** Cost per Resolved Task, p95 Latency, Cache Hit %, SLM Offload %.
   - **Safety & Trust:** Red-Team Pass Rate, Guardrail Block Rate, Human Override/Rejection Rate, Zero Unaudited Side Effects.
   - **Business Value:** Cycle-time reduction, deflection rate, analyst hours reclaimed, CSAT/NPS.

---

## 7. Agentic Readiness Checklist

Before deploying an autonomous agent to production, verify your organization and platform are **Agentic Ready**:

- [ ] **APIs & Tools:** Typed schemas, explicit error codes, and idempotency keys ([Idempotent Agent](integration/implementation/idempotent-agent.md)).
- [ ] **Data & Retrieval:** Clean metadata (`tenant_id`, `acl_roles`, `updated_at`) and independent retrieval evals ([RAG Guide](RAG-AND-CONTEXT-GUIDE.md)).
- [ ] **Specs & Evals:** Versioned Golden Dataset + Adversarial Red-Team Suite gated in CI ([Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md)).
- [ ] **Governance & Security:** Deterministic Policy-as-Code, HITL risk tiers, OBO identity, and immutable audit log ([Governance Crosswalk](GOVERNANCE-STANDARDS.md)).
- [ ] **Operations & FinOps:** AI Gateway with per-tenant quotas, OTel `gen_ai.*` traces, and a tested 3-level kill-switch ([AgenticOps Guide](AGENTICOPS-GUIDE.md)).
- [ ] **Business Ownership:** Clear baseline KPI, target Cost per Resolved Task, and designated human escalation owner.
