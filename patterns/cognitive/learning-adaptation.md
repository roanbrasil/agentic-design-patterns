# Learning and Adaptation

> Capture structured feedback from past executions — successes, failures, and human corrections — to continuously improve future agent behavior without requiring full model retraining on every iteration.

**Category:** cognitive
**Maturity:** ★ Emerging
**EIP Analog:** No direct analog (adaptive control / feedback loop)

---

## Also Known As

Verbal Reinforcement Learning (Reflexion), Experiential Memory, Online Adaptation, Few-Shot Playbook Evolution, Self-Improving Agent (Gulli 2025, Ch. 9).

---

## Problem

Static agents make the exact same mistakes across sessions. Even if a user corrects a formatting rule, a domain edge case, or a tool-usage quirk in session 1, a stateless agent repeats the error in session 2. Updating model weights via fine-tuning after every new edge case is too slow, expensive, and risky (catastrophic forgetting), while manually editing system prompts does not scale across thousands of domain interactions.

The core tension: how can an agent reliably improve from operational experience without corrupting its behavior with noisy, unverified, or adversarial feedback?

---

## Forces

- **F10 Adaptability vs. F8 Determinism / reproducibility** — an agent that updates its lessons/policies from experience adapts to new edge cases (F10), but its behavior drifts over time and becomes harder to reproduce (F8).
- **F4 Answer quality vs. F13 Context pollution** — storing lessons improves future accuracy (F4), but accumulating unfiltered or contradictory lessons pollutes the context window and degrades performance (F13).
- **F7 Trust asymmetry / F5 Blast radius** — learning directly from untrusted user inputs opens a persistent memory-poisoning vector (F7, F5) unless lessons are validated before promotion.
- **Harness-Driven Design (HDD) vs. LLM-Driven Design (LLMDD)** — most adaptation should happen first in the Harness (episodic lessons, few-shot retrieval, prompt/tool updates) before escalating to weight updates (DPO/RLHF/SFT).

---

## Solution

Close a **gated experiential feedback loop** around the agent's Harness:

1. **Execute & Trace:** Run the agent and record the full trajectory (input, reasoning, tool calls, output).
2. **Collect Feedback Signal:** Gather an explicit outcome signal — deterministic test pass/fail, user correction, [LLM-as-Judge](../integration/evaluation/llm-as-judge.md) score, or business KPI.
3. **Distill Lesson:** Convert raw failure/success traces into a concise, generalizable **Lesson** (condition → recommended rule/example) rather than storing raw transcripts.
4. **Gate & Curate:** Validate the lesson before promoting it into the **Lesson Store** (deduplicate, check against regression evals, reject untrusted/adversarial instructions).
5. **Retrieve at Inference:** On future tasks, retrieve only the top-$k$ relevant lessons and inject them into context via [Context Injection](../integration/context/context-injection.md).

Periodically, when accumulated Harness lessons saturate context or hit reasoning ceilings, graduate the curated golden traces into offline fine-tuning (SFT / DPO / RL).

---

## Diagram

```
  Task ──► Retrieve Top-K Lessons ──► Agent Execution ──► Output
                    ▲                                        │
                    │                                        ▼
              Lesson Store                          Feedback Signal
           (curated playbooks)                  (Tests / User / Judge)
                    ▲                                        │
                    │                                        ▼
             Validation Gate ◄────────────── Lesson Distiller
          (dedupe + safety + eval)
```

---

## Participants

| Participant | Role |
|---|---|
| **Feedback Collector** | Captures outcome signals (test results, human edits, judge verdicts, explicit ratings) |
| **Lesson Distiller** | Abstracts a concrete trace + feedback into a reusable, generalizable rule or few-shot exemplar |
| **Validation Gate** | Filters out noise, duplicates, prompt injections, and lessons that regress golden evals |
| **Lesson Store** | Indexed repository of validated lessons (semantic + tag retrieval) with decay/pruning |

---

## Consequences

**Benefits:**
- ✅ Agents stop repeating known mistakes across sessions without waiting for model retraining
- ✅ Lessons are human-readable, auditable, versioned, and instantly revertible (unlike opaque weight updates)
- ✅ Directly feeds curated golden datasets when/if you later decide to fine-tune (HDD → LLMDD bridge)

**Trade-offs:**
- ❌ Ungated learning degrades rapidly via memory poisoning, overfitting to one-off user quirks, or contradictory rules (F13, F7)
- ❌ Non-stationary behavior complicates regression testing unless Lesson Store snapshots are version-pinned (F8)
- ❌ Requires periodic curation/pruning as the Lesson Store grows

---

## When to Avoid

- **Regulated environments requiring bit-for-bit reproducibility** unless lesson updates go through a formal release/approval pipeline.
- **Public-facing untrusted multi-tenant bots** sharing a global Lesson Store (high risk of cross-tenant memory poisoning — scope lessons strictly per tenant or gate with human review).
- **Short-lived one-off scripts** where operational history has no reuse value.

---

## Implementation

Runnable implementation: [samples/python/cognitive/learning_adaptation.py](../../samples/python/cognitive/learning_adaptation.py)

```python
from dataclasses import dataclass

@dataclass
class Lesson:
    topic: str
    rule: str
    confidence: float

class AdaptiveLessonStore:
    def __init__(self, min_confidence: float = 0.7) -> None:
        self._lessons: list[Lesson] = []
        self._min_confidence = min_confidence

    def record(self, lesson: Lesson) -> bool:
        if lesson.confidence < self._min_confidence:
            return False  # Validation gate rejects low-confidence noise
        if any(existing.rule == lesson.rule for existing in self._lessons):
            return False  # Deduplicate
        self._lessons.append(lesson)
        return True

    def retrieve(self, topic: str, limit: int = 3) -> list[Lesson]:
        matches = [l for l in self._lessons if l.topic == topic]
        return sorted(matches, key=lambda l: l.confidence, reverse=True)[:limit]
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 9: Learning and Adaptation (RL, DPO, online adaptation, Self-Improving Coding Agent / SICA).
- **Shinn et al. (2023)** — *Reflexion: Language Agents with Verbal Reinforcement Learning* (NeurIPS 2023) — episodic verbal reflections stored across trials without weight updates.
- **Voyager (Wang et al. 2023)** — ever-growing skill library of verified code programs retrieved for new tasks.
- **Agent-Driven Design (ADD)** — [HDD vs. LLMDD](../../agent-driven-design/guides/hdd-vs-ldd.md) formalizes when to adapt in the Harness vs. fine-tune the Model.

---

## Related Patterns

- *uses* [Context Injection](../integration/context/context-injection.md) — retrieves and injects relevant lessons into the agent's prompt at runtime.
- *uses* [LLM-as-Judge](../integration/evaluation/llm-as-judge.md) — generates automated quality feedback when deterministic tests are unavailable.
- *protected-by* [Prompt Firewall](../integration/security/prompt-firewall.md) — screens candidate lessons to prevent persistent prompt injection / memory poisoning.
- *complements* [Reflection Loop](../integration/evaluation/reflection-loop.md) — Reflection improves *within* a single task; Learning & Adaptation persists improvements *across* tasks.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Learning and Adaptation mitigates it |
|---|---|
| FM-1.1 Disobey task specification | Distilled lessons encode recurring domain constraints that the base prompt missed |
| FM-1.3 Step repetition | Negative lessons ("do not retry tool X when error Y occurs") prevent repeating failed strategies across runs |
| FM-2.6 Reasoning–action mismatch | Verified few-shot exemplars anchor the mapping between reasoning and valid tool calls |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 9: Learning and Adaptation.
- Shinn, N. et al. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning.* NeurIPS 2023. arXiv:2303.11366.
- Wang, G. et al. (2023). *Voyager: An Open-Ended Embodied Agent with Large Language Models.* arXiv:2305.16291.
- Rafailov, R. et al. (2023). *Direct Preference Optimization (DPO).* NeurIPS 2023.
