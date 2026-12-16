package com.agents.patterns.cognitive;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;

/**
 * Pattern: Planning
 * Decomposes a high-level goal into a dependency-aware DAG of steps, computes a
 * valid topological execution order, and executes steps while passing prior step
 * outputs forward.
 */
public class Planning {

    public record PlanStep(String id, String description, Set<String> dependsOn) {}

    public record PlanExecutionResult(List<String> executionOrder, Map<String, String> stepOutputs) {}

    /**
     * Resolves a topological execution order for the given plan steps.
     * Throws IllegalStateException if a dependency cycle or unknown dependency is detected.
     */
    public List<PlanStep> resolveOrder(List<PlanStep> steps) {
        Map<String, PlanStep> byId = new LinkedHashMap<>();
        Map<String, Integer> inDegree = new HashMap<>();
        Map<String, List<String>> dependents = new HashMap<>();

        for (PlanStep step : steps) {
            byId.put(step.id(), step);
            inDegree.put(step.id(), step.dependsOn().size());
            dependents.put(step.id(), new ArrayList<>());
        }

        for (PlanStep step : steps) {
            for (String dep : step.dependsOn()) {
                if (!byId.containsKey(dep)) {
                    throw new IllegalStateException("Unknown dependency '" + dep + "' for step " + step.id());
                }
                dependents.get(dep).add(step.id());
            }
        }

        Deque<String> ready = new ArrayDeque<>();
        for (PlanStep step : steps) {
            if (inDegree.get(step.id()) == 0) {
                ready.add(step.id());
            }
        }

        List<PlanStep> ordered = new ArrayList<>();
        while (!ready.isEmpty()) {
            String current = ready.poll();
            ordered.add(byId.get(current));
            for (String next : dependents.get(current)) {
                int remaining = inDegree.merge(next, -1, Integer::sum);
                if (remaining == 0) {
                    ready.add(next);
                }
            }
        }

        if (ordered.size() != steps.size()) {
            throw new IllegalStateException("Cycle detected in plan dependencies");
        }
        return List.copyOf(ordered);
    }

    public PlanExecutionResult executePlan(List<PlanStep> steps, Function<PlanStep, String> executor) {
        List<PlanStep> ordered = resolveOrder(steps);
        List<String> orderIds = new ArrayList<>();
        Map<String, String> outputs = new LinkedHashMap<>();
        for (PlanStep step : ordered) {
            orderIds.add(step.id());
            outputs.put(step.id(), executor.apply(step));
        }
        return new PlanExecutionResult(List.copyOf(orderIds), Map.copyOf(outputs));
    }
}
