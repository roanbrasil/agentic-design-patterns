namespace AgentPatterns.Operations;

public record ModelTier(string Name, double CostPerCall, double MinComplexity, double MaxComplexity);

public record RoutingDecision(string SelectedModel, double EstimatedCost, double RemainingBudget);

/// <summary>
/// Resource-Aware Optimization pattern: dynamically selects the most cost-effective
/// model tier based on task complexity while enforcing a strict cumulative spend budget.
/// </summary>
public class ResourceAwareRouter
{
    private readonly List<ModelTier> _tiers;
    private double _remainingBudget;

    public double RemainingBudget => _remainingBudget;

    public ResourceAwareRouter(IEnumerable<ModelTier> tiers, double totalBudget)
    {
        _tiers = tiers.OrderBy(t => t.CostPerCall).ToList();
        _remainingBudget = totalBudget;
    }

    public RoutingDecision Route(double taskComplexity)
    {
        var candidate = _tiers
            .Where(t => taskComplexity >= t.MinComplexity && taskComplexity <= t.MaxComplexity && t.CostPerCall <= _remainingBudget)
            .OrderBy(t => t.CostPerCall)
            .FirstOrDefault();

        // Fallback to cheapest affordable tier if complexity-matched tier exceeds budget
        candidate ??= _tiers.FirstOrDefault(t => t.CostPerCall <= _remainingBudget);

        if (candidate is null)
            throw new InvalidOperationException("Budget exhausted: no affordable model tier available.");

        _remainingBudget = Math.Round(_remainingBudget - candidate.CostPerCall, 6);
        return new RoutingDecision(candidate.Name, candidate.CostPerCall, _remainingBudget);
    }
}
