namespace AgentPatterns.Cognitive;

public class ExplorationArm(string name)
{
    public string Name { get; } = name;
    public int Pulls { get; private set; }
    public double TotalReward { get; private set; }
    public double AverageReward => Pulls == 0 ? 0.0 : TotalReward / Pulls;

    public void RecordReward(double reward)
    {
        Pulls++;
        TotalReward += reward;
    }
}

/// <summary>
/// Exploration &amp; Discovery pattern: balances exploring untried strategies and
/// exploiting high-reward ones using Upper Confidence Bound (UCB1).
/// </summary>
public class Ucb1Explorer
{
    private readonly Dictionary<string, ExplorationArm> _arms = new(StringComparer.OrdinalIgnoreCase);
    private readonly double _explorationFactor;
    private int _totalPulls;

    public Ucb1Explorer(IEnumerable<string> armNames, double explorationFactor = 1.414)
    {
        _explorationFactor = explorationFactor;
        foreach (var name in armNames)
        {
            _arms[name] = new ExplorationArm(name);
        }
        if (_arms.Count == 0)
            throw new ArgumentException("At least one arm is required.", nameof(armNames));
    }

    public string SelectNextArm()
    {
        // Always explore unpulled arms first
        var unpulled = _arms.Values.FirstOrDefault(a => a.Pulls == 0);
        if (unpulled is not null)
            return unpulled.Name;

        return _arms.Values
            .OrderByDescending(a =>
                a.AverageReward + _explorationFactor * Math.Sqrt(Math.Log(_totalPulls) / a.Pulls))
            .First()
            .Name;
    }

    public void RecordOutcome(string armName, double reward)
    {
        if (!_arms.TryGetValue(armName, out var arm))
            throw new KeyNotFoundException($"Unknown arm '{armName}'.");
        arm.RecordReward(reward);
        _totalPulls++;
    }

    public ExplorationArm GetBestObservedArm() =>
        _arms.Values.OrderByDescending(a => a.AverageReward).First();
}
