namespace AgentPatterns.Coordination;

public record MediatorMessage(string Sender, string Topic, string Payload, DateTimeOffset Timestamp);

/// <summary>
/// Mediator pattern: decouples collaborating agents by routing topic-based
/// messages through a central hub with audit logging.
/// </summary>
public class AgentMediator
{
    private readonly Dictionary<string, List<(string AgentId, Func<MediatorMessage, Task> Handler)>> _subscriptions =
        new(StringComparer.OrdinalIgnoreCase);
    private readonly List<MediatorMessage> _history = [];

    public IReadOnlyList<MediatorMessage> History => _history;

    public void Subscribe(string topic, string agentId, Func<MediatorMessage, Task> handler)
    {
        if (!_subscriptions.TryGetValue(topic, out var list))
        {
            list = [];
            _subscriptions[topic] = list;
        }
        list.Add((agentId, handler));
    }

    public async Task<int> PublishAsync(string sender, string topic, string payload)
    {
        var msg = new MediatorMessage(sender, topic, payload, DateTimeOffset.UtcNow);
        _history.Add(msg);

        if (!_subscriptions.TryGetValue(topic, out var subscribers))
            return 0;

        var delivered = 0;
        foreach (var (agentId, handler) in subscribers)
        {
            if (agentId == sender) continue; // Do not echo back to sender
            await handler(msg);
            delivered++;
        }
        return delivered;
    }
}
