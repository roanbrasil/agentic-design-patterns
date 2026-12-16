/**
 * Resource-Aware Optimization Pattern — SLM vs frontier model routing by complexity & budget.
 *
 * Routes simple/routine tasks to a fast, low-cost small language model (SLM)
 * and reserves expensive frontier models for high-complexity reasoning tasks,
 * while enforcing a hard session budget ceiling.
 */

export type ModelTier = "slm" | "balanced" | "frontier";

export interface ModelProfile {
  name: string;
  tier: ModelTier;
  costPerRequestUsd: number;
  maxComplexity: number; // 1 to 10
}

export interface RoutingRequest {
  prompt: string;
  complexityScore: number; // 1 to 10
  remainingBudgetUsd: number;
}

export interface RoutingDecision {
  selectedModel: ModelProfile;
  downgradedForBudget: boolean;
}

export const DEFAULT_MODELS: ModelProfile[] = [
  { name: "small-fast-slm", tier: "slm", costPerRequestUsd: 0.002, maxComplexity: 4 },
  { name: "mid-balanced-llm", tier: "balanced", costPerRequestUsd: 0.015, maxComplexity: 7 },
  { name: "frontier-reasoner", tier: "frontier", costPerRequestUsd: 0.08, maxComplexity: 10 },
];

export function routeByResources(
  request: RoutingRequest,
  models: ModelProfile[] = DEFAULT_MODELS
): RoutingDecision {
  const sortedByCost = [...models].sort(
    (a, b) => a.costPerRequestUsd - b.costPerRequestUsd
  );

  const ideal =
    sortedByCost.find((m) => m.maxComplexity >= request.complexityScore) ??
    sortedByCost[sortedByCost.length - 1];

  if (!ideal) {
    throw new Error("No models configured for resource-aware routing");
  }

  if (ideal.costPerRequestUsd <= request.remainingBudgetUsd) {
    return { selectedModel: ideal, downgradedForBudget: false };
  }

  const affordable = sortedByCost
    .filter((m) => m.costPerRequestUsd <= request.remainingBudgetUsd)
    .pop();

  if (!affordable) {
    throw new Error(
      `Remaining budget ($${request.remainingBudgetUsd.toFixed(4)}) cannot cover any model`
    );
  }

  return { selectedModel: affordable, downgradedForBudget: true };
}
