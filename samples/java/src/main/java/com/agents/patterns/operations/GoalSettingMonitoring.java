package com.agents.patterns.operations;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Pattern: Goal Setting & Monitoring
 * Tracks measurable KPIs against defined targets, detects stalled progress or
 * drift, and reports goal status for closed-loop corrective action.
 */
public class GoalSettingMonitoring {

    public enum GoalStatus { ON_TRACK, AT_RISK, ACHIEVED }

    public record Goal(String id, String description, double targetValue, double minExpectedIncrement) {}

    public record GoalAssessment(String goalId, double currentValue, double completionRatio, GoalStatus status, String alert) {}

    private final Map<String, Goal> goals = new LinkedHashMap<>();
    private final Map<String, List<Double>> progressHistory = new LinkedHashMap<>();

    public void registerGoal(Goal goal) {
        goals.put(goal.id(), goal);
        progressHistory.put(goal.id(), new ArrayList<>());
    }

    public GoalAssessment recordProgress(String goalId, double measuredValue) {
        Goal goal = goals.get(goalId);
        if (goal == null) {
            throw new IllegalArgumentException("Unknown goal: " + goalId);
        }
        List<Double> history = progressHistory.get(goalId);
        Double previous = history.isEmpty() ? null : history.get(history.size() - 1);
        history.add(measuredValue);

        double ratio = Math.min(1.0, measuredValue / goal.targetValue());
        if (measuredValue >= goal.targetValue()) {
            return new GoalAssessment(goalId, measuredValue, 1.0, GoalStatus.ACHIEVED, "Target achieved");
        }
        if (previous != null && (measuredValue - previous) < goal.minExpectedIncrement()) {
            return new GoalAssessment(
                    goalId, measuredValue, ratio, GoalStatus.AT_RISK,
                    "Progress stalled below minimum increment " + goal.minExpectedIncrement());
        }
        return new GoalAssessment(goalId, measuredValue, ratio, GoalStatus.ON_TRACK, "Progressing normally");
    }
}
