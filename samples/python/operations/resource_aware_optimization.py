"""Resource-Aware Optimization Pattern — Cache + Model Router + Cascade + Budget Guard.

Dispatches queries to the cheapest model tier capable of solving them, escalates
to a stronger tier only when confidence is low, caches repeated queries, and
enforces a hard USD budget ceiling.

Run: python3 operations/resource_aware_optimization.py
See: patterns/operations/resource-aware-optimization.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class ModelTier:
    name: str
    cost_per_1k_tokens: float
    invoke: Callable[[str], tuple[str, float]]  # returns (output, confidence)


@dataclass
class RoutedResponse:
    output: str
    model_used: str
    cost_usd: float
    cache_hit: bool = False
    escalated: bool = False


class BudgetExceededError(RuntimeError):
    """Raised when an invocation would exceed the configured USD budget."""


class ResourceAwareRouter:
    """Cost-aware model router with exact cache, confidence cascade, and budget cap."""

    def __init__(
        self,
        fast_tier: ModelTier,
        strong_tier: ModelTier,
        budget_usd: float,
        min_confidence: float = 0.8,
    ) -> None:
        self.fast_tier = fast_tier
        self.strong_tier = strong_tier
        self.budget_usd = budget_usd
        self.min_confidence = min_confidence
        self.spent_usd = 0.0
        self._cache: dict[str, str] = {}

    def _charge(self, tier: ModelTier, est_tokens: int) -> float:
        cost = round((est_tokens / 1000.0) * tier.cost_per_1k_tokens, 6)
        if self.spent_usd + cost > self.budget_usd:
            raise BudgetExceededError(
                f"Budget ${self.budget_usd:.4f} exceeded (spent=${self.spent_usd:.4f}, next=${cost:.4f})"
            )
        self.spent_usd = round(self.spent_usd + cost, 6)
        return cost

    def invoke(self, prompt: str, complexity: str = "simple", est_tokens: int = 1000) -> RoutedResponse:
        if prompt in self._cache:
            return RoutedResponse(self._cache[prompt], "cache", 0.0, cache_hit=True)

        if complexity == "complex":
            cost = self._charge(self.strong_tier, est_tokens)
            output, _ = self.strong_tier.invoke(prompt)
            self._cache[prompt] = output
            return RoutedResponse(output, self.strong_tier.name, cost)

        cost = self._charge(self.fast_tier, est_tokens)
        output, confidence = self.fast_tier.invoke(prompt)
        if confidence >= self.min_confidence:
            self._cache[prompt] = output
            return RoutedResponse(output, self.fast_tier.name, cost)

        # Cascade to strong tier when fast tier confidence is too low
        extra_cost = self._charge(self.strong_tier, est_tokens)
        output, _ = self.strong_tier.invoke(prompt)
        self._cache[prompt] = output
        return RoutedResponse(output, self.strong_tier.name, round(cost + extra_cost, 6), escalated=True)


def main() -> None:
    print("=== Resource-Aware Optimization Pattern ===\n")
    fast = ModelTier(
        "small-fast",
        0.001,
        lambda p: (f"fast({p})", 0.95 if "status" in p else 0.45),
    )
    strong = ModelTier("frontier", 0.015, lambda p: (f"frontier({p})", 0.98))

    router = ResourceAwareRouter(fast, strong, budget_usd=0.05)
    for prompt, comp in [
        ("check order status", "simple"),
        ("check order status", "simple"),  # cache hit
        ("resolve ambiguous legal clause", "simple"),  # cascades to frontier
        ("design distributed consensus", "complex"),  # direct frontier
    ]:
        res = router.invoke(prompt, complexity=comp)
        print(f"  {res}")
    print(f"\nTotal spent: ${router.spent_usd:.4f} / ${router.budget_usd:.4f}")


if __name__ == "__main__":
    main()
