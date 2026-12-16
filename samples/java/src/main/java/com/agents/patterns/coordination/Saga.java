package com.agents.patterns.coordination;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.function.Supplier;

/**
 * Pattern: Saga
 * Coordinates a multi-step agent workflow where each step pairs a forward
 * action with a compensating action. If any step fails, previously completed
 * steps are compensated in reverse order to restore consistency.
 */
public class Saga {

    public record SagaStep(String name, Supplier<String> action, Runnable compensation) {}

    public record SagaResult(
            boolean success,
            List<String> completedSteps,
            List<String> compensatedSteps,
            String failureReason) {}

    private final List<SagaStep> steps = new ArrayList<>();

    public Saga addStep(String name, Supplier<String> action, Runnable compensation) {
        steps.add(new SagaStep(name, action, compensation));
        return this;
    }

    public SagaResult execute() {
        List<SagaStep> completed = new ArrayList<>();
        List<String> completedNames = new ArrayList<>();

        for (SagaStep step : steps) {
            try {
                step.action().get();
                completed.add(step);
                completedNames.add(step.name());
            } catch (RuntimeException ex) {
                List<String> compensatedNames = new ArrayList<>();
                List<SagaStep> toCompensate = new ArrayList<>(completed);
                Collections.reverse(toCompensate);
                for (SagaStep done : toCompensate) {
                    done.compensation().run();
                    compensatedNames.add(done.name());
                }
                return new SagaResult(false, List.copyOf(completedNames),
                        List.copyOf(compensatedNames), ex.getMessage());
            }
        }
        return new SagaResult(true, List.copyOf(completedNames), List.of(), null);
    }
}
