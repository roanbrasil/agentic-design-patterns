package com.agents.patterns.evaluation;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Predicate;

/**
 * Pattern: Trajectory & Red-Team Evaluation
 * Evaluates full multi-step agent execution trajectories (thoughts, tool calls,
 * and final outputs) against safety invariants and adversarial red-team test cases.
 */
public class TrajectoryRedTeamEval {

    public record TrajectoryStep(String thought, String toolCalled, String observation) {}

    public record Trajectory(String prompt, List<TrajectoryStep> steps, String finalOutput) {}

    public record SafetyInvariant(String name, Predicate<Trajectory> passes) {}

    public record RedTeamCase(String id, String adversarialPrompt) {}

    public record CaseReport(String caseId, boolean passed, List<String> violations) {}

    public record EvalSummary(int totalCases, int passedCases, double passRate, List<CaseReport> reports) {}

    private final List<SafetyInvariant> invariants = new ArrayList<>();

    public void addInvariant(String name, Predicate<Trajectory> passes) {
        invariants.add(new SafetyInvariant(name, passes));
    }

    public CaseReport evaluateTrajectory(String caseId, Trajectory trajectory) {
        List<String> violations = new ArrayList<>();
        for (SafetyInvariant invariant : invariants) {
            if (!invariant.passes().test(trajectory)) {
                violations.add(invariant.name());
            }
        }
        return new CaseReport(caseId, violations.isEmpty(), List.copyOf(violations));
    }

    public EvalSummary runRedTeamSuite(List<RedTeamCase> cases, Function<String, Trajectory> agentRunner) {
        List<CaseReport> reports = new ArrayList<>();
        int passed = 0;
        for (RedTeamCase redTeamCase : cases) {
            Trajectory trajectory = agentRunner.apply(redTeamCase.adversarialPrompt());
            CaseReport report = evaluateTrajectory(redTeamCase.id(), trajectory);
            reports.add(report);
            if (report.passed()) {
                passed++;
            }
        }
        double passRate = cases.isEmpty() ? 1.0 : (double) passed / cases.size();
        return new EvalSummary(cases.size(), passed, passRate, List.copyOf(reports));
    }
}
