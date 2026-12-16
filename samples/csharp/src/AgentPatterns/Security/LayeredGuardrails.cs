namespace AgentPatterns.Security;

public record GuardrailDecision(bool Allowed, string LayerName, string? Reason = null);

public record GuardrailLayer(string Name, Func<string, GuardrailDecision> Check);

public record GuardrailReport(bool Allowed, IReadOnlyList<GuardrailDecision> Decisions)
{
    public string? BlockedBy => Decisions.FirstOrDefault(d => !d.Allowed)?.LayerName;
}

/// <summary>
/// Layered Guardrails pattern: enforces defense-in-depth by evaluating content
/// sequentially through independent policy layers (e.g., PII, injection, toxicity)
/// and short-circuiting on the first violation.
/// </summary>
public class LayeredGuardrailPipeline
{
    private readonly List<GuardrailLayer> _layers = [];

    public LayeredGuardrailPipeline AddLayer(string name, Func<string, GuardrailDecision> check)
    {
        _layers.Add(new GuardrailLayer(name, check));
        return this;
    }

    public GuardrailReport Evaluate(string content)
    {
        var decisions = new List<GuardrailDecision>();
        foreach (var layer in _layers)
        {
            var decision = layer.Check(content);
            decisions.Add(decision);
            if (!decision.Allowed)
            {
                return new GuardrailReport(false, decisions);
            }
        }
        return new GuardrailReport(true, decisions);
    }
}
