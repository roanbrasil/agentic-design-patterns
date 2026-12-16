namespace AgentPatterns.Implementation;

public class AgentCallContext
{
    public string Input { get; set; }
    public string? Output { get; set; }
    public Dictionary<string, object> Metadata { get; } = [];
    public List<string> Trace { get; } = [];

    public AgentCallContext(string input)
    {
        Input = input;
    }
}

public delegate Task AgentInterceptorDelegate(AgentCallContext context);

public interface IAgentInterceptor
{
    Task InvokeAsync(AgentCallContext context, AgentInterceptorDelegate next);
}

/// <summary>
/// Interceptor Pipeline pattern: wraps core agent execution in composable
/// middleware (logging, redaction, timing, auth) using an onion-style pipeline.
/// </summary>
public class InterceptorPipeline
{
    private readonly List<IAgentInterceptor> _interceptors = [];

    public InterceptorPipeline Use(IAgentInterceptor interceptor)
    {
        _interceptors.Add(interceptor);
        return this;
    }

    public async Task<AgentCallContext> ExecuteAsync(
        string input,
        Func<AgentCallContext, Task<string>> coreHandler)
    {
        var context = new AgentCallContext(input);

        AgentInterceptorDelegate pipeline = async ctx =>
        {
            ctx.Output = await coreHandler(ctx);
        };

        for (var i = _interceptors.Count - 1; i >= 0; i--)
        {
            var current = _interceptors[i];
            var next = pipeline;
            pipeline = ctx => current.InvokeAsync(ctx, next);
        }

        await pipeline(context);
        return context;
    }
}
