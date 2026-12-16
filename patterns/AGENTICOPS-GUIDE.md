# AgenticOps — Operating Autonomous Agents in Production

*How **MLOps → LLMOps → AgenticOps** evolves — the 6 operational pillars, production SLOs, FinOps metrics, kill-switches, and incident workflows mapped to executable patterns in this catalog.*

---

![AgenticOps Lifecycle — 6-stage operational loop (Build & Pin, CI Eval & Red-Team Gate, Canary/Shadow Rollout, Runtime Control Plane & FinOps, OTel Traces/SLOs/Drift, Kill-Switch/Replay/Learn) around a Versioned Release Bundle](../img/agenticops-lifecycle.png)

---

## 1. Why AgenticOps ≠ MLOps or LLMOps

| Discipline | Unit of Deployment | Primary Failure Modes | Primary Operational Artifact |
|---|---|---|---|
| **MLOps** | Trained model weights + feature pipeline | Data drift, feature skew, model staleness | Model registry, batch accuracy metrics |
| **LLMOps** | Single prompt + base model + RAG index | Hallucination, latency spikes, prompt regressions | Prompt versions, single-turn evals |
| **AgenticOps** | **Composite Release Bundle** (`Prompt + Model + Tool Schemas + Policy-as-Code + RAG/Memory + Harness`) | **Multi-step trajectory drift, runaway loop spend, tool rug-pulls, Confused Deputy privilege abuse, silent partial side effects** | **Full execution traces, trajectory + red-team CI gates, FinOps cost-per-task, immutable audit ledgers, kill-switches** |

In AgenticOps, **a silent upstream change to a third-party MCP tool description or a model snapshot can break production without a single line of your code changing.**

---

## 2. The 6 Operational Pillars of AgenticOps

### Pillar 1 — Immutable Release Bundles & Pinning
Never deploy "just a prompt tweak." Version and pin all five moving parts as one atomic release bundle:
- `prompt_version` & `skill_versions` ([Progressive Skill Disclosure](integration/context/progressive-skill-disclosure.md))
- `model_snapshot_id` (pin dated snapshots, never floating `-latest` aliases in regulated prod)
- `tool_manifest_hashes` ([Cryptographic Attestation](integration/security/cryptographic-attestation.md) — SHA-256 pinning blocks silent MCP rug-pulls)
- `policy_version` ([Policy-as-Code & Audit Provenance](operations/policy-as-code-governance.md))
- `retrieval_index_version` ([RAG & Context Guide](RAG-AND-CONTEXT-GUIDE.md))

### Pillar 2 — Pre-Deployment CI/CD Assurance Gate
Every PR touching prompts, models, tools, retrieval, or policies must pass [Trajectory & Red-Team Eval Gate](integration/evaluation/trajectory-redteam-eval.md):
- **Output Evals** on Golden Dataset
- **Trajectory Evals** (required tools called, forbidden tools avoided, step/token caps respected)
- **Adversarial Red-Team Suite** (100% pass rate on critical OWASP ASI01–ASI10 probes)

### Pillar 3 — Shadow Mode, Canary Rollouts & Instant Rollback
- **Shadow Mode:** Mirror live production traffic to the candidate agent bundle with **mutating tools stubbed/dry-run**, comparing trajectories and judge scores before exposing users.
- **Canary by Tenant / Risk Tier:** Roll out to 5% → 25% → 100% of low-risk tenants first; auto-rollback on SLO breach.
- **Config-Driven Rollback:** Keep prompts, routing weights, and Policy-as-Code decoupled from container images so rollback takes seconds, not a full CI rebuild.

### Pillar 4 — Runtime Control Plane & Agentic FinOps
Route all vertical model/tool traffic through an [AI Gateway](operations/ai-gateway.md) paired with [Resource-Aware Optimization](operations/resource-aware-optimization.md):
- **Measure Cost per *Resolved* Task**, not just cost per 1k tokens (a cheap model that loops 6 times and escalates to a human costs *more* than a mid-tier model that succeeds in 1 pass).
- Enforce hard **per-run step caps**, **per-tenant USD quotas**, **semantic caching**, and **automatic multi-provider failover** ([Circuit Breaker](integration/resilience/circuit-breaker.md)).

### Pillar 5 — Observability, Agentic SLOs & Online Drift Detection
Instrument the Harness with **OpenTelemetry GenAI Semantic Conventions** ([Observability in the Harness](../agent-driven-design/examples/observability/README.md)):
- Every agent execution = 1 **Trace** (`trace_id`, `user_id`, `release_bundle_id`).
- Every LLM call, retrieval query, guardrail verdict, policy evaluation, and tool call = child **Spans**.
- Sample 5–10% of live production traces through an async [LLM-as-Judge](integration/evaluation/llm-as-judge.md) / [Ensemble Judge](integration/evaluation/ensemble-judge.md) to detect silent quality drift before customers complain.

### Pillar 6 — Kill-Switch, Incident Replay & Continuous Learning
Every production agent system needs an explicit **Incident Runbook**:
1. **Three-Level Kill-Switch:**
   - *Tool-level:* Disable a single misbehaving MCP tool immediately via Gateway/Policy without taking down the agent.
   - *Autonomy-level:* Downgrade all `MEDIUM` actions to `HIGH` ([Human-in-the-Loop](operations/human-in-the-loop.md)) during an incident.
   - *Global:* Trip the [Circuit Breaker](integration/resilience/circuit-breaker.md) to fail over to deterministic fallback UX.
2. **Forensic Replay:** Inspect the hash-chained [Audit Provenance](operations/policy-as-code-governance.md) log and [Checkpoint & Resume](integration/resilience/checkpoint-resume.md) snapshots; re-drive failed tasks from [Dead Letter Agent](integration/resilience/dead-letter-agent.md) after fixing the root cause (safe because of [Idempotent Agent](integration/implementation/idempotent-agent.md)).
3. **Close the Loop:** Graduate every production incident trace into a permanent Golden or Red-Team test case ([Learning & Adaptation](cognitive/learning-adaptation.md)).

---

## 3. Core AgenticOps SLOs & Dashboards

| Metric | What It Measures | Alert Trigger Example |
|---|---|---|
| **Task Completion Rate (TCR)** | % of runs reaching `ACHIEVED` ([Goal Monitoring](operations/goal-setting-monitoring.md)) | Drops >3% vs. 7-day baseline |
| **Trajectory Adherence** | % of runs calling valid tools within step budget (no loops/stalls) | <95% or avg steps +30% |
| **Cost per Resolved Task ($)** | Total LLM + tool spend divided by *successfully resolved* tasks | >20% above target unit economics |
| **p95 End-to-End Latency** | Full multi-step wall-clock latency (excluding async HITL wait) | Exceeds UX SLA |
| **HITL Escalation & Override Rate** | % of runs paused for human review and % edited/rejected by humans | Spike in human overrides signals prompt/policy drift |
| **Guardrail & Policy Block Rate** | % of inputs/tools/outputs blocked by [Layered Guardrails](integration/security/layered-guardrails.md) or Policy-as-Code | Sudden spike = active attack or broken prompt |

---

## 4. OpenTelemetry `gen_ai.*`, MCPOps & Fleet Management (2026 Standards)

- **AIOps → AgenticOps:** Traditional *AIOps* helped operators *see* incidents; **AgenticOps** enables autonomous systems to safely *remediate* them at machine speed behind deterministic policy interlocks and human-on-the-loop workspaces.
- **OpenTelemetry GenAI Semantic Conventions (`gen_ai.*`):** Avoid observability vendor lock-in by emitting CNCF-standard attributes (`gen_ai.operation.name` = `chat` / `invoke_agent` / `execute_tool`, `gen_ai.agent.*`, `gen_ai.team.*`, `gen_ai.task.*`, `gen_ai.usage.input_tokens` / `output_tokens`) and validating instrumentation in CI with **OpenTelemetry Weaver**.
  - **Privacy-by-Default Rule:** Keep raw prompt and tool-argument content capture **disabled by default (opt-in only)** so observability pipelines never become a secondary PII/secret leak vector.
- **MCPOps (Model Context Protocol Operations):** Treat MCP tool servers as first-class operational artifacts — automated container/connector generation from OpenAPI specs, SHA-256 manifest pinning, scoped virtual keys, and lifecycle retirement.
- **Time-Travel Debugging & Fleet Management:** Persist decision graphs and checkpoints so operators can replay any session step-by-step, and track fleet-wide KPIs (event lag, aggregate utilization, convergence efficiency, and geo-distributed resilience) when scaling across hundreds or thousands of ephemeral agents.

---

## See Also

- [`ARCHITECTURE-DESIGN-GUIDE.md`](ARCHITECTURE-DESIGN-GUIDE.md) — Level 1 → Level 2 → Level 3 progression
- [`PRODUCTION-PLAYBOOK.md`](PRODUCTION-PLAYBOOK.md) — SLM vs. Frontier, Orchestration Tax, AI FinOps, Scaling without Lock-In, ROI & Agentic Readiness
- [`GOVERNANCE-STANDARDS.md`](GOVERNANCE-STANDARDS.md) — ISO 42001, 27001, NIST AI RMF, EU AI Act & SOC 2 crosswalk
- [`FAILURE-MAP.md`](FAILURE-MAP.md) — MAST (14) + OWASP Agentic Top 10 (2026)
- [`agent-driven-design/guides/hdd-vs-ldd.md`](../agent-driven-design/guides/hdd-vs-ldd.md) — Harness-Driven vs. LLM-Driven improvement loop
