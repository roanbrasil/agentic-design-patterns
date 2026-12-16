package com.agents.patterns.evaluation;

import java.util.ArrayList;
import java.util.List;
import java.util.function.BiFunction;
import java.util.function.Function;

/**
 * Pattern: Reflection Loop
 * Iteratively refines an agent's output by pairing a generator with a critic.
 * Each round evaluates the current draft and feeds critique back into the
 * generator until the score meets the target threshold or maxIterations is reached.
 */
public class ReflectionLoop {

    public record Critique(double score, String feedback) {}

    public record Iteration(int round, String output, Critique critique) {}

    public record ReflectionResult(String finalOutput, double finalScore, boolean passed, List<Iteration> history) {}

    private final double targetScore;
    private final int maxIterations;

    public ReflectionLoop(double targetScore, int maxIterations) {
        this.targetScore = targetScore;
        this.maxIterations = Math.max(1, maxIterations);
    }

    public ReflectionResult run(
            String task,
            BiFunction<String, String, String> generator,
            Function<String, Critique> critic) {

        List<Iteration> history = new ArrayList<>();
        String feedback = "";
        String currentOutput = "";
        Critique latestCritique = new Critique(0.0, "");

        for (int round = 1; round <= maxIterations; round++) {
            currentOutput = generator.apply(task, feedback);
            latestCritique = critic.apply(currentOutput);
            history.add(new Iteration(round, currentOutput, latestCritique));

            if (latestCritique.score() >= targetScore) {
                return new ReflectionResult(currentOutput, latestCritique.score(), true, List.copyOf(history));
            }
            feedback = latestCritique.feedback();
        }
        return new ReflectionResult(currentOutput, latestCritique.score(), false, List.copyOf(history));
    }
}
