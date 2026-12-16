namespace AgentPatterns.Operations;

public enum GoalStatus { OnTrack, AtRisk, Achieved, Stalled }

public record GoalDefinition(string Id, string Description, double TargetValue, int MaxStalledChecks = 2);

public record GoalSnapshot(string GoalId, double CurrentValue, double ProgressRatio, GoalStatus Status);

/// <summary>
/// Goal Setting &amp; Monitoring pattern: tracks quantitative progress toward explicit
/// agent objectives and detects completion or stalled execution automatically.
/// </summary>
public class GoalMonitor
{
    private readonly Dictionary<string, GoalDefinition> _goals = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, double> _values = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, int> _stalledCounts = new(StringComparer.OrdinalIgnoreCase);

    public void DefineGoal(GoalDefinition goal)
    {
        _goals[goal.Id] = goal;
        _values[goal.Id] = 0.0;
        _stalledCounts[goal.Id] = 0;
    }

    public GoalSnapshot RecordProgress(string goalId, double newValue)
    {
        if (!_goals.TryGetValue(goalId, out var goal))
            throw new KeyNotFoundException($"Goal '{goalId}' is not defined.");

        var previous = _values[goalId];
        _values[goalId] = newValue;

        if (newValue <= previous && newValue < goal.TargetValue)
            _stalledCounts[goalId]++;
        else
            _stalledCounts[goalId] = 0;

        var ratio = goal.TargetValue <= 0 ? 1.0 : Math.Clamp(newValue / goal.TargetValue, 0.0, 1.0);
        GoalStatus status;
        if (newValue >= goal.TargetValue)
            status = GoalStatus.Achieved;
        else if (_stalledCounts[goalId] >= goal.MaxStalledChecks)
            status = GoalStatus.Stalled;
        else if (_stalledCounts[goalId] > 0)
            status = GoalStatus.AtRisk;
        else
            status = GoalStatus.OnTrack;

        return new GoalSnapshot(goalId, newValue, ratio, status);
    }
}
