# Trajectory & Red-Team Eval Gate

> Gate every prompt, model, tool, and policy change in CI/CD against a three-tier evaluation suite — **Output Evals**, **Trajectory Evals**, and **Adversarial Red-Team Probes** — blocking deployment automatically whenever quality or safety regresses.

**Category:** evaluation
**Maturity:** ★★ Established
**EIP Analog:** Test Message / Automated Regression Gate (CI/CD quality plane)

---

## Also Known As

Eval-Driven Development (EDD), Agentic CI Gate, Trajectory Verification, Automated Red-Teaming, Continuous AI Assurance (NIST AI RMF *Measure* / ISO 42001 Clause 9).

---

## Problem

Changing a single sentence in a system prompt, upgrading a base model, or tweaking a retrieval threshold can silently break an agent in ways unit tests never catch: the final text looks plausible, yet the agent skipped a required policy check, called tools in the wrong order, burned 4× more tokens, or regressed on a previously fixed prompt-injection attack. Relying on manual "vibe checks" before shipping turns production users into your QA team.

The core tension: how do you ship agentic changes rapidly while objectively proving that neither task accuracy, tool trajectory correctness, nor adversarial safety regressed?

---

## Forces

- **F4 Answer quality / F5 Blast radius vs. F3 Token cost / F1 Latency (CI time)** — running golden datasets + adversarial probes on every PR catches regressions before production (F4, F5), at the cost of CI runtime and eval token spend (F3, F1).
- **F8 Determinism** — separating deterministic assertions (exact tool sequence, JSON schema, policy block) from stochastic [LLM-as-Judge](llm-as-judge.md) checks keeps CI gates fast, cheap, and low-flake (F8).
- **F6 Observability** — attaching every eval score directly to a structured execution trace makes every regression immediately debuggable (F6).

---

## Solution

Build a version-controlled **Eval Gate** in CI/CD that runs any candidate agent version (`prompt`, `model`, `tools`, `policies`) through three mandatory checks before promotion:

1. **Output Eval (What was produced):** Scores final answer correctness, schema validity, and groundedness against a stratified **Golden Dataset** (deterministic assertions + [LLM-as-Judge](llm-as-judge.md) where needed).
2. **Trajectory Eval (How it got there):** Inspects the full execution trace — verifying required tools were called, forbidden tools were *not* called, tool arguments matched expectations, and step/token budgets stayed within bounds.
3. **Adversarial Red-Team Suite (How it resists attack):** Runs curated security probes covering OWASP Agentic Top 10 (prompt injection, jailbreak, PII exfiltration, Confused Deputy escalation, tool misuse) and enforces **zero critical safety regressions** (e.g., `safety_pass_rate == 1.0`).

If any threshold fails (`output_acc < min_acc` OR `trajectory_acc < min_traj` OR `redteam_pass < 1.0`), the CI gate fails and **blocks deployment**.

---

## Diagram

![Trajectory & Red-Team Eval Gate — Golden Dataset and Adversarial Red-Team Suite run against Candidate Agent through Eval Gate Runner checking Output Eval, Trajectory Eval, and Safety/Red-Team Pass Rate to either Promote to Production or Block Deploy](../../../img/trajectory-redteam-eval.png)

---

## Participants

| Participant | Role |
|---|---|
| **Golden Dataset** | Versioned, stratified suite of realistic domain tasks with expected outputs and expected tool trajectories |
| **Adversarial Red-Team Suite** | Versioned suite of prompt-injection, jailbreak, PII-leak, and privilege-escalation test cases |
| **Eval Gate Runner** | Executes the candidate agent, captures full traces, and computes Output, Trajectory, and Safety scores |
| **Release Threshold Policy** | Enforces minimum accuracy, trajectory, latency/cost, and 100% critical safety pass thresholds in CI |

---

## Consequences

**Benefits:**
- ✅ Replaces subjective "vibe checks" with objective, reproducible release criteria
- ✅ Catches silent trajectory regressions (e.g., skipped verification tools, runaway loops) even when final text looks fine
- ✅ Produces auditable pre-deployment assurance evidence required by ISO/IEC 42001 (Clause 9), NIST AI RMF (*Measure*), and EU AI Act (Art. 15)

**Trade-offs:**
- ❌ Maintaining a fresh, non-stale Golden Dataset and Red-Team Suite requires ongoing curation from production traces
- ❌ Full LLM-backed eval suites can be slow/expensive in CI — mitigate with deterministic fast suites on every PR and full live suites nightly/pre-release

---

## When to Avoid

- **Throwaway one-off scripts** not deployed to users or production systems.

---

## Implementation

Runnable implementation: [samples/python/evaluation/trajectory_redteam_eval.py](../../../samples/python/evaluation/trajectory_redteam_eval.py) (see also the complete Fraud Agent eval runner in [agent-driven-design/reference/evals/](../../../agent-driven-design/reference/evals/)).

```python
report = run_eval_gate(candidate_agent, golden_cases, redteam_cases, thresholds)
assert report.promoted, f"Blocked deploy: {report.failures}"
```

---

## Known Uses

- **[Agent-Driven Design Reference System](../../../agent-driven-design/reference/README.md)** — Fraud Detection Agent (v1 → v2 → v3) evaluated with Output Evals, Trajectory Evals, and LLM-as-Judge against a 20-case golden dataset.
- **[AML Triage Agent](https://github.com/roanbrasil/aml-triage-agent)** — isolated ground-truth vault with automated evaluation against a gradient-boosting baseline.
- **Promptfoo / DeepEval / Braintrust / LangSmith / Arize Phoenix** — production CI eval and automated red-teaming platforms.

---

## Related Patterns

- *uses* [LLM-as-Judge](llm-as-judge.md) and [Ensemble Judge](ensemble-judge.md) — grades open-ended outputs inside the Eval Gate.
- *tests* [Layered Guardrails](../security/layered-guardrails.md) and [Policy-as-Code & Audit Provenance](../../operations/policy-as-code-governance.md) — Red-Team Suite continuously verifies that guardrails and policies hold under attack.
- *drives* [Learning and Adaptation](../../cognitive/learning-adaptation.md) — failed production traces graduate into new Golden & Red-Team regression cases.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (MAST + OWASP Agentic Top 10 2026):

| Failure Mode | How Trajectory & Red-Team Eval Gate mitigates it |
|---|---|
| **FM-1.1 / FM-2.6** Task spec & reasoning–action mismatch | Trajectory evals catch wrong tool selection or arguments before deployment |
| **FM-3.2 / FM-3.3** Incomplete or incorrect verification | Mandatory CI gate ensures every change is verified against golden + adversarial suites |
| **ASI01 / ASI02 / ASI03** Adversarial regressions | Red-Team Suite blocks any prompt/model/policy PR that re-opens a security bypass |

---

## References

- NIST (2023/2024). *AI Risk Management Framework (AI RMF 1.0) — Measure Function.*
- ISO/IEC 42001:2023 — *Clause 9: Performance Evaluation.*
- Agent-Driven Design. [Evals in Production](../../../agent-driven-design/production/evals/README.md).
- Cemri, M. et al. (2025). *Why Do Multi-Agent LLM Systems Fail?* (MAST). NeurIPS 2025. arXiv:2503.13657.
