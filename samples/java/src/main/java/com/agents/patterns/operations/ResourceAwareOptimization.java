package com.agents.patterns.operations;

import java.util.Comparator;
import java.util.List;

/**
 * Pattern: Resource-Aware Optimization
 * Dynamically selects the most cost-effective model tier that satisfies a
 * task's complexity requirement while respecting the remaining financial budget.
 */
public class ResourceAwareOptimization {

    public record ModelTier(String name, int maxComplexity, double costPerRequest, int latencyMs) {}

    public record RoutingDecision(String selectedModel, double cost, double remainingBudget) {}

    private final List<ModelTier> tiers;
    private double remainingBudget;

    public ResourceAwareOptimization(List<ModelTier> tiers, double initialBudget) {
        this.tiers = tiers.stream()
                .sorted(Comparator.comparingDouble(ModelTier::costPerRequest))
                .toList();
        this.remainingBudget = initialBudget;
    }

    /**
     * Picks the cheapest model tier capable of handling the requested complexity
     * within the remaining budget, falling back to the cheapest affordable tier if needed.
     */
    public RoutingDecision route(int requiredComplexity) {
        ModelTier chosen = tiers.stream()
                .filter(t -> t.maxComplexity() >= requiredComplexity && t.costPerRequest() <= remainingBudget)
                .findFirst()
                .orElseGet(() -> tiers.stream()
                        .filter(t -> t.costPerRequest() <= remainingBudget)
                        .findFirst()
                        .orElseThrow(() -> new IllegalStateException("Insufficient budget for any model tier")));

        remainingBudget = Math.max(0.0, remainingBudget - chosen.costPerRequest());
        return new RoutingDecision(chosen.name(), chosen.costPerRequest(), remainingBudget);
    }

    public double getRemainingBudget() {
        return remainingBudget;
    }
}
