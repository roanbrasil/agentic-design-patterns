namespace AgentPatterns.Security;

public record SandboxPolicy(
    IReadOnlySet<string> AllowedOperations,
    IReadOnlyList<string> BlockedPatterns,
    TimeSpan Timeout,
    int MaxOutputLength = 1024);

public record SandboxExecutionResult(bool Allowed, string Output, string? DenialReason = null);

/// <summary>
/// Execution Sandbox pattern: constrains untrusted agent-generated actions with
/// operation allowlists, dangerous-pattern filtering, execution timeouts, and output bounds.
/// </summary>
public class ExecutionSandbox
{
    private readonly SandboxPolicy _policy;

    public ExecutionSandbox(SandboxPolicy policy)
    {
        _policy = policy;
    }

    public async Task<SandboxExecutionResult> RunAsync(
        string operation,
        string payload,
        Func<string, CancellationToken, Task<string>> executor)
    {
        if (!_policy.AllowedOperations.Contains(operation))
        {
            return new SandboxExecutionResult(false, string.Empty, $"Operation '{operation}' is not allowlisted.");
        }

        foreach (var blocked in _policy.BlockedPatterns)
        {
            if (payload.Contains(blocked, StringComparison.OrdinalIgnoreCase))
            {
                return new SandboxExecutionResult(false, string.Empty, $"Payload matched blocked pattern '{blocked}'.");
            }
        }

        using var cts = new CancellationTokenSource(_policy.Timeout);
        try
        {
            var output = await executor(payload, cts.Token);
            if (output.Length > _policy.MaxOutputLength)
            {
                output = output[.._policy.MaxOutputLength];
            }
            return new SandboxExecutionResult(true, output);
        }
        catch (OperationCanceledException)
        {
            return new SandboxExecutionResult(false, string.Empty, "Execution timed out inside sandbox.");
        }
    }
}
