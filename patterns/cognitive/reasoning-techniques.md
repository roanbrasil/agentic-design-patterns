# Reasoning Techniques

> Allocate explicit inference-time compute — through structured step-by-step chains, branching search, or interleaved tool grounding — so an agent solves complex problems rather than guessing in a single forward pass.

**Category:** cognitive
**Maturity:** ★★ Established
**EIP Analog:** No direct analog (inference-time cognitive architecture)

---

## Also Known As

Inference-Time Compute Scaling, Chain-of-Thought (CoT), Tree-of-Thoughts (ToT), Graph-of-Thoughts (GoT), ReAct (Reason + Act), Self-Consistency (Gulli 2025, Ch. 17).

---

## Problem

Large language models generating an answer directly in a single pass often fail on multi-hop logic, constraint satisfaction, mathematical verification, and ambiguous trade-off analysis. Standard prompting treats every query with the same fixed amount of computation, regardless of difficulty — causing confident, plausible-sounding hallucinations on hard problems while wasting budget if you blindly run heavy search on trivial ones.

The core tension: how do you match the *depth and topology of reasoning* to the complexity of the task without paying maximum latency and token cost on every request?

---

## Forces

- **F4 Answer quality vs. F1 Latency / F3 Token cost** — deeper reasoning (branching, self-consistency sampling, verification) dramatically raises accuracy on hard tasks (F4) at multiplicative token and latency cost (F1, F3).
- **F8 Determinism vs. F10 Adaptability** — linear Chain-of-Thought is simple and predictable (F8); Tree-of-Thoughts and ReAct adaptively backtrack or fetch external evidence (F10).
- **F6 Observability** — externalizing intermediate reasoning traces makes errors auditable and enables trajectory evaluation, whereas opaque single-shot answers hide *why* a decision was made.
- **F15 Reasoning depth vs. budget** — inference-time compute must be bounded by explicit depth/branching/token limits so hard queries degrade gracefully rather than timing out.

---

## Solution

Select and compose a **reasoning strategy** as a first-class Harness/Model design choice matched to problem structure:

| Strategy | Topology | Best For |
|---|---|---|
| **Chain-of-Thought (CoT)** | Linear chain (`T1 → T2 → Answer`) | Sequential deduction, arithmetic, structured analysis |
| **Self-Consistency** | Parallel CoT samples + majority vote | High-stakes reasoning where a single chain may slip |
| **ReAct (Reason + Act)** | Interleaved `Thought → Action → Observation` | Tasks requiring live external facts, search, or tool state |
| **Tree-of-Thoughts (ToT)** | Branching search (BFS/DFS + state evaluator + backtracking) | Combinatorial search, planning under constraints, design trade-offs |
| **Program-Aided (PAL / Code Exec)** | Offload deterministic math/logic to a code interpreter | Exact calculation, data transformation, formal verification |

In production, wrap reasoning selection with a **compute budget** (max branches, max depth, max tokens) and pair with [Resource-Aware Optimization](../operations/resource-aware-optimization.md) so easy queries use fast single-pass or shallow CoT while hard queries escalate to ToT or reasoning models.

---

## Diagram

```
  Linear (CoT)          Interleaved (ReAct)         Branching (Tree-of-Thoughts)
  ────────────          ───────────────────         ────────────────────────────
   Input                  Input                              Input
     │                      │                                  │
     ▼                      ▼                          ┌───────┼───────┐
  Thought 1             Thought 1                      ▼       ▼       ▼
     │                      │                        Path A  Path B  Path C
     ▼                  Action ──► Tool                │       │       │
  Thought 2                 │      │                 (0.4)   (0.9)   (0.3)
     │                 Observation ◄┘                prune   expand  prune
     ▼                      │                                  │
   Answer                   ▼                           ┌──────┴──────┐
                          Answer                        ▼             ▼
                                                      B.1 (0.95)   B.2 (0.6)
                                                        │
                                                        ▼
                                                      Answer
```

---

## Participants

| Participant | Role |
|---|---|
| **Thought Generator** | Produces candidate reasoning steps, hypotheses, or tool actions |
| **State Evaluator / Scorer** | Scores intermediate reasoning states (via heuristic, verifier, or LLM) to prune weak branches |
| **Search Controller** | Manages traversal policy (linear, BFS, beam search, MCTS) and enforces depth/budget limits |
| **External Grounding (optional)** | Tool or code sandbox that verifies intermediate claims (ReAct / PAL) |

---

## Consequences

**Benefits:**
- ✅ Substantially higher accuracy on multi-step logic, planning, and constraint-heavy tasks
- ✅ Produces inspectable reasoning traces for debugging, compliance, and trajectory evals
- ✅ Allows trading inference compute for model size — a smaller model with ToT/Self-Consistency can rival a larger single-shot model

**Trade-offs:**
- ❌ Multiplicative token cost and latency on branching/sampling strategies (F1, F3)
- ❌ Unfaithful CoT risk — generated rationales can sound logical while still diverging from the actual decision unless grounded by tools or verifiers
- ❌ Over-thinking on simple tasks can actually *degrade* accuracy and waste budget

---

## When to Avoid

- **Simple classification, extraction, or formatting** where single-shot structured output already achieves >98% accuracy.
- **Strict real-time latency SLAs (<500ms)** where multi-step reasoning or tree search violates response budgets.
- **Tasks that are really retrieval problems** — more reasoning cannot invent missing facts; use RAG / [Context Injection](../integration/context/context-injection.md) first.

---

## Implementation

Runnable implementation: [samples/python/cognitive/reasoning_techniques.py](../../samples/python/cognitive/reasoning_techniques.py)

```python
from dataclasses import dataclass

@dataclass
class ThoughtNode:
    content: str
    score: float
    depth: int

def beam_search_tot(problem: str, expand_fn, score_fn, beam_width: int = 2, max_depth: int = 3) -> ThoughtNode:
    frontier = [ThoughtNode(content=problem, score=1.0, depth=0)]
    for depth in range(1, max_depth + 1):
        candidates = []
        for node in frontier:
            for thought in expand_fn(node.content, depth):
                candidates.append(ThoughtNode(content=thought, score=score_fn(thought), depth=depth))
        frontier = sorted(candidates, key=lambda n: n.score, reverse=True)[:beam_width]
    return frontier[0]
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 17: Reasoning Techniques (CoT, ReAct, ToT, Self-Correction, Scaling Inference-Time Compute).
- **OpenAI o-series / Gemini Thinking / Claude Extended Thinking** — native test-time reasoning integrated directly into model inference.
- **Yao et al. (2023)** — *ReAct* (ICLR 2023) and *Tree of Thoughts* (NeurIPS 2023).
- **Wang et al. (2023)** — *Self-Consistency Improves Chain of Thought Reasoning in Language Models* (ICLR 2023).

---

## Related Patterns

- *complements* [Reflection Loop](../integration/evaluation/reflection-loop.md) — Reflection iterates on a draft; Reasoning Techniques structure *how* the draft is derived.
- *complements* [Resource-Aware Optimization](../operations/resource-aware-optimization.md) — dynamically selects shallow vs. deep reasoning based on query difficulty.
- *complements* [Ensemble Judge](../integration/evaluation/ensemble-judge.md) — Self-Consistency is the single-model reasoning analog of multi-judge voting.
- *used-by* [Planning](planning.md) and [Exploration and Discovery](exploration-discovery.md) — both rely on explicit reasoning topologies to evaluate candidate paths.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Reasoning Techniques mitigate it |
|---|---|
| FM-2.6 Reasoning–action mismatch | ReAct and PAL ground reasoning steps directly in tool observations and executable code |
| FM-3.2 No or incomplete verification | Self-Consistency and ToT state evaluators verify intermediate steps before committing to an answer |
| FM-1.1 Disobey task specification | Explicit constraint checking at each reasoning node catches spec violations early |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 17: Reasoning Techniques.
- Wei, J. et al. (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models.* NeurIPS 2022.
- Yao, S. et al. (2023). *ReAct: Synergizing Reasoning and Acting in Language Models.* ICLR 2023. arXiv:2210.03629.
- Yao, S. et al. (2023). *Tree of Thoughts: Deliberate Problem Solving with Large Language Models.* NeurIPS 2023. arXiv:2305.10601.
- Snell, C. et al. (2024). *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters.* arXiv:2408.03314.
