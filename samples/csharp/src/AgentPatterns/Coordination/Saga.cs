namespace AgentPatterns.Coordination;

public record SagaStep(
    string Name,
    Func<Dictionary<string, object>, Task> ExecuteAsync,
    Func<Dictionary<string, object>, Task> CompensateAsync);

public record SagaExecutionResult(
    bool Succeeded,
    IReadOnlyList<string> CompletedSteps,
    IReadOnlyList<string> CompensatedSteps,
    string? FailedStep,
    string? Error);

/// <summary>
/// Saga pattern: executes a sequence of distributed agent steps and automatically
/// runs compensating actions in reverse order if any step fails.
/// </summary>
public class SagaCoordinator
{
    private readonly List<SagaStep> _steps = [];

    public SagaCoordinator AddStep(
        string name,
        Func<Dictionary<string, object>, Task> executeAsync,
        Func<Dictionary<string, object>, Task> compensateAsync)
    {
        _steps.Add(new SagaStep(name, executeAsync, compensateAsync));
        return this;
    }

    public async Task<SagaExecutionResult> RunAsync(Dictionary<string, object>? context = null)
    {
        var ctx = context ?? [];
        var completed = new List<SagaStep>();
        var compensated = new List<string>();

        foreach (var step in _steps)
        {
            try
            {
                await step.ExecuteAsync(ctx);
                completed.Add(step);
            }
            catch (Exception ex)
            {
                // Compensate completed steps in reverse order
                for (var i = completed.Count - 1; i >= 0; i--)
                {
                    await completed[i].CompensateAsync(ctx);
                    compensated.Add(completed[i].Name);
                }

                return new SagaExecutionResult(
                    Succeeded: false,
                    CompletedSteps: completed.Select(s => s.Name).ToList(),
                    CompensatedSteps: compensated,
                    FailedStep: step.Name,
                    Error: ex.Message);
            }
        }

        return new SagaExecutionResult(
            Succeeded: true,
            CompletedSteps: completed.Select(s => s.Name).ToList(),
            CompensatedSteps: compensated,
            FailedStep: null,
            Error: null);
    }
}
