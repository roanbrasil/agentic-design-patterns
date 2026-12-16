package com.agents.patterns.cognitive;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.PriorityQueue;
import java.util.Set;
import java.util.function.Function;

/**
 * Pattern: Exploration & Discovery
 * Conducts hypothesis-driven exploration using a novelty/information-gain
 * prioritized frontier, executing experiments and accumulating verified
 * findings while avoiding redundant re-exploration.
 */
public class ExplorationDiscovery {

    public record Hypothesis(String id, String statement, double informationGain) {}

    public record DiscoveryFinding(Hypothesis hypothesis, boolean supported, String evidence, List<Hypothesis> followUps) {}

    public record ExplorationReport(List<DiscoveryFinding> findings, int experimentsRun) {}

    public ExplorationReport explore(
            List<Hypothesis> initialHypotheses,
            int maxExperiments,
            Function<Hypothesis, DiscoveryFinding> experimenter) {

        PriorityQueue<Hypothesis> frontier = new PriorityQueue<>(
                Comparator.comparingDouble(Hypothesis::informationGain).reversed());
        Set<String> visitedIds = new HashSet<>();
        List<DiscoveryFinding> findings = new ArrayList<>();

        for (Hypothesis h : initialHypotheses) {
            if (visitedIds.add(h.id())) {
                frontier.add(h);
            }
        }

        int ran = 0;
        while (!frontier.isEmpty() && ran < maxExperiments) {
            Hypothesis next = frontier.poll();
            DiscoveryFinding finding = experimenter.apply(next);
            findings.add(finding);
            ran++;

            for (Hypothesis followUp : finding.followUps()) {
                if (visitedIds.add(followUp.id())) {
                    frontier.add(followUp);
                }
            }
        }
        return new ExplorationReport(List.copyOf(findings), ran);
    }
}
