namespace AgentPatterns.Operations;

public record GatewayProvider(string Name, Func<string, Task<string>> InvokeAsync);

public record GatewayResponse(string ProviderName, string Output, bool CacheHit);

/// <summary>
/// AI Gateway pattern: centralizes LLM/agent traffic with per-client rate limiting,
/// response caching, and automatic failover across ordered upstream providers.
/// </summary>
public class AiGateway
{
    private readonly List<GatewayProvider> _providers = [];
    private readonly Dictionary<string, string> _cache = new(StringComparer.Ordinal);
    private readonly Dictionary<string, int> _clientRequestCounts = new(StringComparer.OrdinalIgnoreCase);
    private readonly int _rateLimitPerClient;

    public AiGateway(int rateLimitPerClient = 10)
    {
        _rateLimitPerClient = rateLimitPerClient;
    }

    public AiGateway AddProvider(string name, Func<string, Task<string>> invokeAsync)
    {
        _providers.Add(new GatewayProvider(name, invokeAsync));
        return this;
    }

    public async Task<GatewayResponse> SendAsync(string clientId, string prompt)
    {
        _clientRequestCounts.TryGetValue(clientId, out var count);
        if (count >= _rateLimitPerClient)
            throw new InvalidOperationException($"Rate limit exceeded for client '{clientId}'.");
        _clientRequestCounts[clientId] = count + 1;

        if (_cache.TryGetValue(prompt, out var cached))
        {
            return new GatewayResponse("cache", cached, CacheHit: true);
        }

        Exception? lastError = null;
        foreach (var provider in _providers)
        {
            try
            {
                var output = await provider.InvokeAsync(prompt);
                _cache[prompt] = output;
                return new GatewayResponse(provider.Name, output, CacheHit: false);
            }
            catch (Exception ex)
            {
                lastError = ex;
            }
        }

        throw new InvalidOperationException("All AI Gateway providers failed.", lastError);
    }
}
