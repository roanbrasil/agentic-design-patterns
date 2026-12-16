namespace AgentPatterns.Coordination;

public record AgentToolSpec(string Name, string Description, Func<string, Task<string>> ExecuteAsync);

public record AgentToolInvocation(string ToolName, string Input, string Output, int Depth);

/// <summary>
/// Agent-as-a-Tool pattern: wraps specialist sub-agents as callable tools
/// with recursion depth guards so a parent agent can invoke them uniformly.
/// </summary>
public class AgentToolWrapper
{
    private readonly Dictionary<string, AgentToolSpec> _tools = new(StringComparer.OrdinalIgnoreCase);
    private readonly int _maxDepth;
    private readonly List<AgentToolInvocation> _trace = [];

    public AgentToolWrapper(int maxDepth = 3)
    {
        _maxDepth = maxDepth;
    }

    public IReadOnlyList<AgentToolInvocation> Trace => _trace;

    public void RegisterAgentTool(string name, string description, Func<string, Task<string>> agentHandler)
    {
        _tools[name] = new AgentToolSpec(name, description, agentHandler);
    }

    public IReadOnlyList<string> ListToolNames() => _tools.Keys.ToList();

    public async Task<string> InvokeAsync(string toolName, string input, int currentDepth = 0)
    {
        if (currentDepth >= _maxDepth)
            throw new InvalidOperationException($"Max agent-tool recursion depth ({_maxDepth}) exceeded.");

        if (!_tools.TryGetValue(toolName, out var tool))
            throw new KeyNotFoundException($"Agent tool '{toolName}' is not registered.");

        var output = await tool.ExecuteAsync(input);
        _trace.Add(new AgentToolInvocation(toolName, input, output, currentDepth));
        return output;
    }
}
