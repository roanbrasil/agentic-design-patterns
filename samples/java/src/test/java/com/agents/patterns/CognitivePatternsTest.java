package com.agents.patterns;

import com.agents.patterns.cognitive.ExplorationDiscovery;
import com.agents.patterns.cognitive.ExplorationDiscovery.DiscoveryFinding;
import com.agents.patterns.cognitive.ExplorationDiscovery.Hypothesis;
import com.agents.patterns.cognitive.LearningAdaptation;
import com.agents.patterns.cognitive.Planning;
import com.agents.patterns.cognitive.Planning.PlanStep;
import com.agents.patterns.cognitive.ReasoningTechniques;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Set;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class CognitivePatternsTest {

    @Test
    void planning_executesDagInTopologicalOrderAndDetectsCycles() {
        Planning planner = new Planning();
        List<PlanStep> steps = List.of(
                new PlanStep("deploy", "Deploy artifact", Set.of("test")),
                new PlanStep("build", "Compile code", Set.of()),
                new PlanStep("test", "Run test suite", Set.of("build"))
        );

        Planning.PlanExecutionResult result = planner.executePlan(steps, s -> "done:" + s.id());

        assertThat(result.executionOrder()).containsExactly("build", "test", "deploy");
        assertThat(result.stepOutputs()).containsEntry("deploy", "done:deploy");

        List<PlanStep> cyclic = List.of(
                new PlanStep("a", "Step A", Set.of("b")),
                new PlanStep("b", "Step B", Set.of("a"))
        );
        assertThatThrownBy(() -> planner.resolveOrder(cyclic))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("Cycle");
    }

    @Test
    void reasoningTechniques_supportsCotTotAndSelfConsistency() {
        ReasoningTechniques reasoning = new ReasoningTechniques();

        List<String> cot = reasoning.chainOfThought("2 + 3 * 4", List.of(
                s -> "Multiply 3*4 = 12",
                s -> "Add 2 + 12 = 14"
        ));
        assertThat(cot).containsExactly("Multiply 3*4 = 12", "Add 2 + 12 = 14");

        ReasoningTechniques.ThoughtNode best = reasoning.treeOfThoughts(
                "start", 2, 2,
                state -> List.of(state + "->A", state + "->B"),
                state -> state.endsWith("->B->B") ? 0.99 : 0.40);
        assertThat(best.state()).isEqualTo("start->B->B");
        assertThat(best.score()).isEqualTo(0.99);

        ReasoningTechniques.SelfConsistencyResult consensus =
                reasoning.selfConsistency(List.of("42", "41", "42", "42", "43"));
        assertThat(consensus.consensusAnswer()).isEqualTo("42");
        assertThat(consensus.votes()).isEqualTo(3);
    }

    @Test
    void learningAdaptation_recommendsHighestEmpiricalRewardStrategy() {
        LearningAdaptation learner = new LearningAdaptation();
        learner.recordOutcome("code-review", "single-pass", 0.55, "Missed edge cases");
        learner.recordOutcome("code-review", "checklist-guided", 0.92, "Caught null-safety bug");
        learner.recordOutcome("code-review", "checklist-guided", 0.88, "Clear feedback");

        assertThat(learner.recommendStrategy("code-review", "default")).isEqualTo("checklist-guided");
        assertThat(learner.recommendStrategy("unseen-task", "default")).isEqualTo("default");
        assertThat(learner.lessonsForTaskType("code-review")).hasSize(3);
    }

    @Test
    void explorationDiscovery_prioritizesHighInformationGainAndFollowUps() {
        ExplorationDiscovery explorer = new ExplorationDiscovery();
        List<Hypothesis> seeds = List.of(
                new Hypothesis("h-low", "Minor tweak", 0.2),
                new Hypothesis("h-high", "Major index change", 0.9)
        );

        ExplorationDiscovery.ExplorationReport report = explorer.explore(seeds, 3, h -> {
            if ("h-high".equals(h.id())) {
                return new DiscoveryFinding(h, true, "3x speedup",
                        List.of(new Hypothesis("h-followup", "Composite index", 0.95)));
            }
            return new DiscoveryFinding(h, false, "Negligible impact", List.of());
        });

        assertThat(report.experimentsRun()).isEqualTo(3);
        assertThat(report.findings().stream().map(f -> f.hypothesis().id()).toList())
                .containsExactly("h-high", "h-followup", "h-low");
    }
}
