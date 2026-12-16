using System.Collections.Concurrent;

namespace AgentPatterns.Implementation;

public record IdempotentExecutionResult<T>(string IdempotencyKey, T Value, bool FromCache);

/// <summary>
/// Idempotent Agent pattern: deduplicates repeated agent invocations by
/// idempotency key so retries never duplicate side effects.
/// </summary>
public class IdempotentAgentExecutor<T>
{
    private readonly ConcurrentDictionary<string, T> _store = new(StringComparer.Ordinal);

    public int CachedCount => _store.Count;

    public async Task<IdempotentExecutionResult<T>> ExecuteAsync(string idempotencyKey, Func<Task<T>> action)
    {
        if (string.IsNullOrWhiteSpace(idempotencyKey))
            throw new ArgumentException("Idempotency key must not be empty.", nameof(idempotencyKey));

        if (_store.TryGetValue(idempotencyKey, out var cached))
        {
            return new IdempotentExecutionResult<T>(idempotencyKey, cached, FromCache: true);
        }

        var result = await action();
        _store.TryAdd(idempotencyKey, result);
        return new IdempotentExecutionResult<T>(idempotencyKey, result, FromCache: false);
    }

    public bool Invalidate(string idempotencyKey) => _store.TryRemove(idempotencyKey, out _);
}
