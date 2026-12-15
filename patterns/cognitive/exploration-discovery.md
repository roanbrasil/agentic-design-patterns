# Exploration and Discovery

> Proactively generate hypotheses, probe unfamiliar solution spaces, and synthesize novel findings under an explicit exploration budget — rather than passively executing a pre-specified plan.

**Category:** cognitive
**Maturity:** ☆ Proposed
**EIP Analog:** No direct analog (open-ended search / scientific discovery loop)

---

## Also Known As

Hypothesis-Driven Agent, Open-Ended Research Agent, AI Co-Scientist, Curiosity-Driven Exploration, Deep Research Loop (Gulli 2025, Ch. 21).

---

## Problem

Most agent patterns assume the problem space is well-defined up front: the user knows what they want, and the agent routes, plans, or executes toward a fixed specification. In open-ended domains — scientific literature synthesis, root-cause investigation of novel production incidents, market intelligence, or vulnerability discovery — the relevant questions only emerge *after* initial probing reveals "unknown unknowns."

The core tension: how do you let an agent explore freely enough to uncover genuinely novel leads while preventing aimless wandering, runaway token spend, and ungrounded speculation?

---

## Forces

- **F10 Adaptability vs. F12 Completion specificity** — open-ended discovery cannot have a rigid checklist up front (F10), yet without stopping criteria and novelty thresholds it will explore forever (F12).
- **F3 Token cost / F1 Latency vs. F4 Answer quality** — broad hypothesis generation and multi-hop probing consume heavy token budgets (F3, F1), justified only when depth and novelty matter more than speed (F4).
- **F13 Context pollution** — exploratory trajectories accumulate dead ends and irrelevant documents; findings must be distilled into a structured **Knowledge Frontier** rather than dumped raw into the prompt.
- **Exploration vs. Exploitation** — too much exploration wastes budget on tangents; too much exploitation prematurely converges on the first plausible hypothesis.

---

## Solution

Structure open-ended discovery as an iterative **Generate → Probe → Critique → Rank** loop anchored by a shared **Knowledge Frontier** and a strict **Exploration Budget**:

1. **Seed & Hypothesize:** Given an open-ended research question, generate multiple diverse hypotheses or investigative leads.
2. **Probe / Experiment:** Execute targeted information gathering (search, code experiments, data queries, simulations) for the highest-value leads.
3. **Critique & Verify:** Evaluate evidence for/against each hypothesis, discarding unsupported claims and recording citations/provenance.
4. **Rank & Evolve (Tournament / Elo / Novelty Scoring):** Rank surviving hypotheses by evidence strength and novelty; spawn refined follow-up questions from the frontier.
5. **Converge:** Terminate when the exploration budget is exhausted or marginal novelty drops below a threshold, and synthesize a structured report separating *verified findings*, *open hypotheses*, and *dead ends*.

---

## Diagram

```
  Research Question ──► Hypothesis Generator
                                 │
                                 ▼
                    ┌──► Select Lead (Explore/Exploit)
                    │            │
                    │            ▼
                    │     Probe / Experiment (Tools, Search, Sim)
                    │            │
                    │            ▼
                    │    Critique & Evidence Scoring
                    │            │
                    │            ▼
                    │    Update Knowledge Frontier
                    │            │
                    └── (budget left & novelty > threshold)
                                 │
                         (converged / budget spent)
                                 ▼
                      Synthesized Findings + Citations
```

---

## Participants

| Participant | Role |
|---|---|
| **Hypothesis Generator** | Proposes diverse, testable leads or sub-questions from the current knowledge frontier |
| **Prober / Experimenter** | Runs external tools (search, queries, code execution) to gather evidence for a lead |
| **Evidence Critic / Ranker** | Scores hypotheses by empirical support and novelty; prunes weak or redundant branches |
| **Knowledge Frontier** | Compact structured store of verified facts, active hypotheses, and explored dead ends |
| **Exploration Budget** | Hard cap on rounds, tool calls, tokens, and diminishing-returns threshold |

---

## Consequences

**Benefits:**
- ✅ Uncovers non-obvious connections, root causes, and unknown unknowns that fixed pipelines miss
- ✅ Explicit Knowledge Frontier prevents re-exploring dead ends and preserves citation provenance
- ✅ Scales naturally with parallel probing ([Scatter-Gather](../integration/routing/scatter-gather.md))

**Trade-offs:**
- ❌ High latency and token cost — unsuitable for interactive low-latency UX (F1, F3)
- ❌ Non-deterministic outputs across runs (F8)
- ❌ Without strict grounding and citation verification, agents can hallucinate convincing but fabricated "discoveries"

---

## When to Avoid

- **Well-defined operational tasks** where the required steps are already known (use [Pipeline](../integration/routing/pipeline.md) or [Planning](planning.md)).
- **Latency- or cost-sensitive user flows** where budgets cannot support multi-round exploratory search.
- **Environments without verifiable feedback** (no search index, dataset, test suite, or simulator to falsify hypotheses).

---

## Implementation

Runnable implementation: [samples/python/cognitive/exploration_discovery.py](../../samples/python/cognitive/exploration_discovery.py)

```python
from dataclasses import dataclass

@dataclass
class Hypothesis:
    statement: str
    evidence_score: float = 0.0
    explored: bool = False

def explore_frontier(question: str, generate_fn, probe_fn, max_rounds: int = 3) -> list[Hypothesis]:
    frontier = [Hypothesis(h) for h in generate_fn(question, [])]
    for _ in range(max_rounds):
        unexplored = [h for h in frontier if not h.explored]
        if not unexplored:
            break
        lead = unexplored[0]
        lead.evidence_score = probe_fn(lead.statement)
        lead.explored = True
        for new_h in generate_fn(question, frontier):
            if all(existing.statement != new_h for existing in frontier):
                frontier.append(Hypothesis(new_h))
    return sorted(frontier, key=lambda h: h.evidence_score, reverse=True)
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 21: Exploration and Discovery (Google AI Co-Scientist, Agent Laboratory).
- **Google AI Co-Scientist (Gottweis et al. 2025)** — multi-agent hypothesis generation, reflection, tournament ranking (Elo), and evolution for biomedical research.
- **OpenAI / Gemini / Perplexity Deep Research** — iterative query generation, source verification, and multi-hop synthesis under a research budget.
- **Automated Incident RCA Agents** — hypothesis-driven log/metric/trace probing to isolate unknown production regressions.

---

## Related Patterns

- *uses* [Blackboard](../integration/messaging/blackboard.md) — ideal backing store for the shared Knowledge Frontier across specialized research agents.
- *uses* [Scatter-Gather](../integration/routing/scatter-gather.md) — probes multiple candidate hypotheses in parallel.
- *uses* [Prioritization](../operations/prioritization.md) — ranks which hypothesis to probe next under limited budget.
- *complements* [Goal Setting and Monitoring](../operations/goal-setting-monitoring.md) — detects diminishing novelty to trigger clean convergence.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Exploration and Discovery mitigates it |
|---|---|
| FM-1.3 Step repetition | Tracking explored dead ends in the Knowledge Frontier prevents re-running identical probes |
| FM-1.5 Unaware of termination conditions | Explicit Exploration Budget and novelty threshold force bounded termination |
| FM-3.2 No or incomplete verification | Evidence Critic requires empirical probe support before promoting a hypothesis to findings |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 21: Exploration and Discovery.
- Gottweis, J. et al. (2025). *Towards an AI co-scientist.* Google Research. arXiv:2502.18864.
- Schmidgall, S. et al. (2025). *Agent Laboratory: Using LLM Agents as Research Assistants.* arXiv:2501.04227.
