# Resource-Aware Optimization

> Dynamically route queries across model tiers, enforce token/cost budgets, and cache repeated computations so agentic systems hit quality targets at sustainable unit economics and latency.

**Category:** operations
**Maturity:** ★★ Established
**EIP Analog:** Smart Proxy / Throttler / Content-Based Router (cost-aware variant)

---

## Also Known As

Model Cascading, Cost-Aware Routing, FrugalGPT, LLM Router, Budget-Bounded Execution, Token Budgeting (Gulli 2025, Ch. 16).

---

## Problem

Routing every user request and every internal agent step (classification, extraction, summarization, deep synthesis) to the largest frontier reasoning model produces unsustainable token bills and sluggish tail latency. Conversely, downgrading the entire system to a small, cheap model degrades quality on the 15–20% of genuinely hard tasks. Worse, runaway agent loops without hard token or dollar caps can burn an entire monthly API budget in minutes.

The core tension: how do you match compute spend to task difficulty while guaranteeing hard upper bounds on cost and latency?

---

## Forces

- **F3 Token cost / F1 Latency vs. F4 Answer quality** — routing easy tasks to small models and cache hits slashes cost and latency (F3, F1), while escalating hard or low-confidence tasks to frontier models protects quality (F4).
- **F11 Operational complexity** — maintaining multi-model routing tables, semantic caches, and fallback tiers adds moving parts compared to calling a single model endpoint (F11).
- **F6 Observability** — optimization requires per-step telemetry (tokens, model tier, cache hit rate, USD spend) attached to traces to tune thresholds empirically.
- **F15 Budget predictability** — hard per-task and per-tenant spend ceilings prevent runaway loops from causing financial incidents.

---

## Solution

Wrap model invocation in a **Resource-Aware Gateway** combining four composable mechanisms:

1. **Semantic / Exact Cache:** Check whether an equivalent request has already been answered within TTL; return immediately at zero LLM cost.
2. **Complexity Classifier / Model Router:** Classify incoming task complexity (`simple`, `moderate`, `complex`) and dispatch to the cheapest model tier capable of handling it (e.g., Small/Flash → Mid → Frontier/Reasoning).
3. **Confidence Cascade (Escalation):** Start with the fast/cheap tier; if a lightweight verifier or confidence check fails, automatically escalate to the next tier.
4. **Hard Budget Guard:** Track cumulative input/output tokens and USD spend per task; degrade gracefully (switch to cheaper tier, summarize context, or terminate cleanly) when the budget cap is approached.

---

## Diagram

```
  Task ──► Cache Check ──(HIT)──► Return Cached Output ($0)
                │
             (MISS)
                ▼
         Budget Guard ──(EXCEEDED)──► Graceful Degradation / Stop
                │
              (OK)
                ▼
      Complexity Router
       ├── Simple   ──► Small/Fast Model ──► Confidence OK? ──(YES)──► Output
       │                                           │
       │                                         (NO: Cascade)
       ├── Moderate ──► Mid-Tier Model ────────────┴──────────► Output
       └── Complex  ──► Frontier / Reasoning Model ───────────► Output
```

---

## Participants

| Participant | Role |
|---|---|
| **Response Cache** | Short-circuits identical or semantically equivalent queries |
| **Complexity Router** | Classifies task difficulty and selects the initial model tier |
| **Cascade Evaluator** | Checks fast-tier output quality/confidence and triggers upward escalation on failure |
| **Budget Guard** | Enforces hard token, latency, and USD limits per run and per tenant |

---

## Consequences

**Benefits:**
- ✅ Typically reduces LLM API spend by 50–80% while preserving >95% of frontier-model quality (FrugalGPT / RouteLLM benchmarks)
- ✅ Cuts median latency dramatically for routine traffic
- ✅ Protects against runaway loop cost explosions via hard budget ceilings

**Trade-offs:**
- ❌ Cascading adds latency on the hard queries that fail the small tier and must be retried on the large tier (F1)
- ❌ Misclassified complexity can silently degrade answer quality if confidence checks are weak (F4)
- ❌ Requires ongoing calibration as model pricing and capabilities evolve

---

## When to Avoid

- **Early prototypes / low-volume MVPs** where total API spend is negligible — optimize for correctness first, then add routing once traffic and eval baselines exist.
- **Uniformly hard workloads** where >90% of requests require frontier reasoning anyway (cascading only adds wasted small-model hops).

---

## Implementation

Runnable implementation: [samples/python/operations/resource_aware_optimization.py](../../samples/python/operations/resource_aware_optimization.py)

```python
from dataclasses import dataclass

@dataclass
class ModelTier:
    name: str
    cost_per_1k_tokens: float
    fn: callable

class ResourceAwareRouter:
    def __init__(self, tiers: dict[str, ModelTier], budget_usd: float) -> None:
        self.tiers = tiers
        self.budget_usd = budget_usd
        self.spent_usd = 0.0
        self.cache: dict[str, str] = {}

    def invoke(self, prompt: str, complexity: str = "simple", est_tokens: int = 500) -> str:
        if prompt in self.cache:
            return self.cache[prompt]
        tier = self.tiers[complexity]
        est_cost = (est_tokens / 1000.0) * tier.cost_per_1k_tokens
        if self.spent_usd + est_cost > self.budget_usd:
            raise RuntimeError("Token/USD budget exceeded")
        result = tier.fn(prompt)
        self.spent_usd += est_cost
        self.cache[prompt] = result
        return result
```

---

## Known Uses

- **Antonio Gulli (2025)** — *Agentic Design Patterns*, Chapter 16: Resource-Aware Optimization (dynamic model switching, fallback, budget-aware agents).
- **Chen et al. (2023)** — *FrugalGPT* (Stanford) — demonstrated up to 98% cost reduction via LLM cascades while matching GPT-4 accuracy.
- **Ong et al. (2024)** — *RouteLLM* (LMSYS) — trained routers dispatching between strong and weak models using preference data.
- **LiteLLM / OpenRouter / Portkey** — production AI gateways implementing model routing, semantic caching, and per-key budget limits.

---

## Related Patterns

- *specializes* [Content-Based Router](../integration/routing/content-based-router.md) — routes by estimated task difficulty and cost budget rather than domain intent.
- *complements* [Circuit Breaker](../integration/resilience/circuit-breaker.md) — Budget Guard acts as a financial circuit breaker; Circuit Breaker handles provider outages and rate limits.
- *complements* [Reasoning Techniques](../cognitive/reasoning-techniques.md) — allocates shallow vs. deep inference-time compute dynamically.
- *complements* [Planning](../cognitive/planning.md) — common production split uses a Frontier model as Planner and a Small/Fast model as Executor.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Resource-Aware Optimization mitigates it |
|---|---|
| FM-1.5 Unaware of termination conditions | Hard token/USD Budget Guard forces bounded termination even if a loop fails to converge |
| FM-1.3 Step repetition | Exact/semantic caching short-circuits repeated identical tool or LLM calls |

---

## References

- Gulli, A. (2025). *Agentic Design Patterns: A Hands-On Guide to Building Intelligent Systems.* Chapter 16: Resource-Aware Optimization.
- Chen, L., Zaharia, M., & Zou, J. (2023). *FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance.* arXiv:2305.05176.
- Ong, I. et al. (2024). *RouteLLM: Learning to Route LLMs with Preference Data.* arXiv:2406.18665.
