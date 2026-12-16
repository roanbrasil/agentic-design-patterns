package com.agents.patterns.operations;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Pattern: Prioritization
 * Ranks pending agent tasks using Weighted Shortest Job First (WSJF):
 * score = (urgency + impact + ageBoost) / effort, preventing starvation of
 * older lower-urgency tasks while executing high-value quick wins first.
 */
public class Prioritization {

    public record PrioritizedTask(
            String id,
            String description,
            double urgency,
            double impact,
            double effort,
            int waitCycles) {

        public double score(double agingFactor) {
            double safeEffort = Math.max(0.1, effort);
            return (urgency + impact + (waitCycles * agingFactor)) / safeEffort;
        }
    }

    private final double agingFactor;
    private final List<PrioritizedTask> queue = new ArrayList<>();

    public Prioritization(double agingFactor) {
        this.agingFactor = agingFactor;
    }

    public void enqueue(PrioritizedTask task) {
        queue.add(task);
    }

    /**
     * Returns tasks ordered from highest to lowest priority score.
     */
    public List<PrioritizedTask> rankedTasks() {
        return queue.stream()
                .sorted(Comparator.comparingDouble((PrioritizedTask t) -> t.score(agingFactor)).reversed())
                .toList();
    }

    /**
     * Removes and returns the highest-priority task, aging all remaining tasks by 1 cycle.
     */
    public PrioritizedTask dequeueNext() {
        if (queue.isEmpty()) {
            throw new IllegalStateException("Task queue is empty");
        }
        PrioritizedTask best = rankedTasks().get(0);
        queue.remove(best);

        List<PrioritizedTask> aged = new ArrayList<>(queue.size());
        for (PrioritizedTask remaining : queue) {
            aged.add(new PrioritizedTask(
                    remaining.id(), remaining.description(),
                    remaining.urgency(), remaining.impact(),
                    remaining.effort(), remaining.waitCycles() + 1));
        }
        queue.clear();
        queue.addAll(aged);
        return best;
    }
}
