namespace AgentPatterns.Implementation;

public record RecoveryResult(bool Recovered, string HandlerName, string Output);

public interface IAgentExceptionHandler
{
    string Name { get; }
    bool CanHandle(Exception exception);
    Task<string> HandleAsync(Exception exception, string originalInput);
}

public class DelegateExceptionHandler(
    string name,
    Func<Exception, bool> predicate,
    Func<Exception, string, Task<string>> handler) : IAgentExceptionHandler
{
    public string Name => name;
    public bool CanHandle(Exception exception) => predicate(exception);
    public Task<string> HandleAsync(Exception exception, string originalInput) => handler(exception, originalInput);
}

/// <summary>
/// Exception Handler Chain pattern: routes failures through an ordered chain
/// of specialized recovery handlers (e.g., retryable timeout, quota fallback,
/// safe default response) before escalating unhandled exceptions.
/// </summary>
public class ExceptionHandlerChain
{
    private readonly List<IAgentExceptionHandler> _handlers = [];

    public ExceptionHandlerChain Register(IAgentExceptionHandler handler)
    {
        _handlers.Add(handler);
        return this;
    }

    public async Task<RecoveryResult> ExecuteWithRecoveryAsync(
        string input,
        Func<string, Task<string>> operation)
    {
        try
        {
            var result = await operation(input);
            return new RecoveryResult(Recovered: true, HandlerName: "primary", Output: result);
        }
        catch (Exception ex)
        {
            foreach (var handler in _handlers)
            {
                if (handler.CanHandle(ex))
                {
                    var recovered = await handler.HandleAsync(ex, input);
                    return new RecoveryResult(Recovered: true, HandlerName: handler.Name, Output: recovered);
                }
            }

            throw;
        }
    }
}
