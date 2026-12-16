package com.agents.patterns.cognitive;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Pattern: Learning & Adaptation
 * Maintains episodic outcome history and strategy reward statistics so the agent
 * adapts its strategy selection over time based on empirical feedback.
 */
public class LearningAdaptation {

    public record Episode(String taskType, String strategy, double reward, String lesson) {}

    private static final class StrategyStats {
        int count;
        double totalReward;

        double meanReward() {
            return count == 0 ? 0.0 : totalReward / count;
        }
    }

    private final Map<String, Map<String, StrategyStats>> statsByTaskType = new LinkedHashMap<>();
    private final List<Episode> episodes = new ArrayList<>();

    public void recordOutcome(String taskType, String strategy, double reward, String lesson) {
        episodes.add(new Episode(taskType, strategy, reward, lesson));
        statsByTaskType
                .computeIfAbsent(taskType, k -> new LinkedHashMap<>())
                .computeIfAbsent(strategy, k -> new StrategyStats());
        StrategyStats stats = statsByTaskType.get(taskType).get(strategy);
        stats.count++;
        stats.totalReward += reward;
    }

    /**
     * Selects the strategy with the highest empirical mean reward for the given task type,
     * falling back to the defaultStrategy if no history exists.
     */
    public String recommendStrategy(String taskType, String defaultStrategy) {
        Map<String, StrategyStats> strategies = statsByTaskType.get(taskType);
        if (strategies == null || strategies.isEmpty()) {
            return defaultStrategy;
        }
        return strategies.entrySet().stream()
                .max(Comparator.comparingDouble(e -> e.getValue().meanReward()))
                .map(Map.Entry::getKey)
                .orElse(defaultStrategy);
    }

    public List<String> lessonsForTaskType(String taskType) {
        return episodes.stream()
                .filter(e -> e.taskType().equals(taskType) && e.lesson() != null && !e.lesson().isBlank())
                .map(Episode::lesson)
                .toList();
    }
}
