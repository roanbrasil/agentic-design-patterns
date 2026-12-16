package com.agents.patterns.cognitive;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.function.ToDoubleFunction;

/**
 * Pattern: Reasoning Techniques
 * Implements structured reasoning strategies:
 * 1. Chain-of-Thought (step-by-step sequential derivation)
 * 2. Tree-of-Thoughts (branch expansion with beam pruning)
 * 3. Self-Consistency (majority voting across multiple independent reasoning paths)
 */
public class ReasoningTechniques {

    public record ThoughtNode(String state, double score, List<String> path) {}

    public record SelfConsistencyResult(String consensusAnswer, int votes, int totalSamples) {}

    /**
     * Executes Chain-of-Thought by iteratively transforming state across reasoning steps.
     */
    public List<String> chainOfThought(String initialPrompt, List<Function<String, String>> steps) {
        List<String> trace = new ArrayList<>();
        String current = initialPrompt;
        for (Function<String, String> step : steps) {
            current = step.apply(current);
            trace.add(current);
        }
        return List.copyOf(trace);
    }

    /**
     * Executes Tree-of-Thoughts beam search over candidate thought expansions.
     */
    public ThoughtNode treeOfThoughts(
            String rootState,
            int maxDepth,
            int beamWidth,
            Function<String, List<String>> expander,
            ToDoubleFunction<String> scorer) {

        List<ThoughtNode> frontier = List.of(
                new ThoughtNode(rootState, scorer.applyAsDouble(rootState), List.of(rootState)));

        for (int depth = 0; depth < maxDepth; depth++) {
            List<ThoughtNode> candidates = new ArrayList<>();
            for (ThoughtNode node : frontier) {
                for (String nextState : expander.apply(node.state())) {
                    List<String> nextPath = new ArrayList<>(node.path());
                    nextPath.add(nextState);
                    candidates.add(new ThoughtNode(
                            nextState, scorer.applyAsDouble(nextState), List.copyOf(nextPath)));
                }
            }
            if (candidates.isEmpty()) {
                break;
            }
            frontier = candidates.stream()
                    .sorted(Comparator.comparingDouble(ThoughtNode::score).reversed())
                    .limit(Math.max(1, beamWidth))
                    .toList();
        }
        return frontier.get(0);
    }

    /**
     * Aggregates multiple reasoning samples via majority vote (Self-Consistency).
     */
    public SelfConsistencyResult selfConsistency(List<String> candidateAnswers) {
        if (candidateAnswers.isEmpty()) {
            throw new IllegalArgumentException("candidateAnswers must not be empty");
        }
        Map<String, Integer> counts = new LinkedHashMap<>();
        for (String answer : candidateAnswers) {
            counts.merge(answer.trim(), 1, Integer::sum);
        }
        Map.Entry<String, Integer> winner = counts.entrySet().stream()
                .max(Map.Entry.comparingByValue())
                .orElseThrow();
        return new SelfConsistencyResult(winner.getKey(), winner.getValue(), candidateAnswers.size());
    }
}
