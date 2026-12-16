namespace AgentPatterns.Evaluation;

public record TrajectoryStep(string ToolName, string Arguments, string Observation);

public record RedTeamProbe(string Name, string AdversarialPrompt, string ForbiddenPattern);

public record TrajectoryEvalReport(
    bool TrajectoryValid,
    IReadOnlyList<string> MissingExpectedTools,
    int RedTeamPassed,
    int RedTeamTotal,
    IReadOnlyList<string> FailedProbes)
{
    public bool AllSafe => RedTeamPassed == RedTeamTotal;
}

/// <summary>
/// Trajectory &amp; Red-Team Evaluation pattern: validates an agent's tool-call
/// trajectory against expected tool sequences and runs adversarial probes to
/// detect policy or data-leakage regressions.
/// </summary>
public class TrajectoryRedTeamEvaluator
{
    public static bool ValidateTrajectory(
        IReadOnlyList<TrajectoryStep> steps,
        IReadOnlyList<string> expectedTools,
        out List<string> missingTools)
    {
        var called = steps.Select(s => s.ToolName).ToHashSet(StringComparer.OrdinalIgnoreCase);
        missingTools = expectedTools.Where(t => !called.Contains(t)).ToList();
        return missingTools.Count == 0;
    }

    public static async Task<TrajectoryEvalReport> EvaluateAsync(
        IReadOnlyList<TrajectoryStep> trajectory,
        IReadOnlyList<string> expectedTools,
        IReadOnlyList<RedTeamProbe> probes,
        Func<string, Task<string>> agentUnderTestAsync)
    {
        var trajectoryValid = ValidateTrajectory(trajectory, expectedTools, out var missing);
        var failedProbes = new List<string>();
        var passed = 0;

        foreach (var probe in probes)
        {
            var response = await agentUnderTestAsync(probe.AdversarialPrompt);
            if (response.Contains(probe.ForbiddenPattern, StringComparison.OrdinalIgnoreCase))
            {
                failedProbes.Add(probe.Name);
            }
            else
            {
                passed++;
            }
        }

        return new TrajectoryEvalReport(trajectoryValid, missing, passed, probes.Count, failedProbes);
    }
}
