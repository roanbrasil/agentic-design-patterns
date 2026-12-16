namespace AgentPatterns.Discovery;

public record BrokerServiceEntry(
    string AgentId,
    string Capability,
    Func<string, Task<string>> Handler,
    double Load = 0.0,
    bool Healthy = true);

public record BrokerDispatchResult(string AgentId, string Capability, string Output);

/// <summary>
/// Broker pattern: mediates capability discovery, health-aware load balancing,
/// and request dispatch between callers and registered specialist agents.
/// </summary>
public class AgentBroker
{
    private readonly List<BrokerServiceEntry> _entries = [];

    public void Register(string agentId, string capability, Func<string, Task<string>> handler, double initialLoad = 0.0)
    {
        _entries.RemoveAll(e => e.AgentId == agentId && e.Capability.Equals(capability, StringComparison.OrdinalIgnoreCase));
        _entries.Add(new BrokerServiceEntry(agentId, capability, handler, initialLoad, true));
    }

    public void SetHealth(string agentId, bool healthy)
    {
        for (var i = 0; i < _entries.Count; i++)
        {
            if (_entries[i].AgentId == agentId)
                _entries[i] = _entries[i] with { Healthy = healthy };
        }
    }

    public void UpdateLoad(string agentId, double load)
    {
        for (var i = 0; i < _entries.Count; i++)
        {
            if (_entries[i].AgentId == agentId)
                _entries[i] = _entries[i] with { Load = load };
        }
    }

    public BrokerServiceEntry? SelectBest(string capability) =>
        _entries
            .Where(e => e.Healthy && e.Capability.Equals(capability, StringComparison.OrdinalIgnoreCase))
            .OrderBy(e => e.Load)
            .FirstOrDefault();

    public async Task<BrokerDispatchResult> DispatchAsync(string capability, string payload)
    {
        var target = SelectBest(capability)
            ?? throw new InvalidOperationException($"No healthy agent available for capability '{capability}'.");

        var output = await target.Handler(payload);
        return new BrokerDispatchResult(target.AgentId, capability, output);
    }
}
