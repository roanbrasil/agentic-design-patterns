namespace AgentPatterns.Context;

public record ContextTurn(string Role, string Content, bool Pinned = false)
{
    public int EstimatedTokens => Math.Max(1, (Content.Length + 3) / 4);
}

public record CompactionResult(
    IReadOnlyList<ContextTurn> Turns,
    int OriginalTokens,
    int CompactedTokens,
    int CompactedCount);

/// <summary>
/// Context Compaction pattern: preserves pinned/system instructions and recent turns
/// while summarizing older turns whenever estimated tokens exceed a budget.
/// </summary>
public class ContextCompactor
{
    private readonly int _tokenBudget;
    private readonly int _keepRecentCount;
    private readonly Func<IReadOnlyList<ContextTurn>, string> _summarizer;

    public ContextCompactor(
        int tokenBudget = 128,
        int keepRecentCount = 2,
        Func<IReadOnlyList<ContextTurn>, string>? summarizer = null)
    {
        _tokenBudget = tokenBudget;
        _keepRecentCount = keepRecentCount;
        _summarizer = summarizer ?? DefaultSummarize;
    }

    public CompactionResult Compact(IReadOnlyList<ContextTurn> history)
    {
        var originalTokens = history.Sum(t => t.EstimatedTokens);
        if (originalTokens <= _tokenBudget || history.Count <= _keepRecentCount)
        {
            return new CompactionResult(history, originalTokens, originalTokens, 0);
        }

        var pinned = history.Where(t => t.Pinned).ToList();
        var unpinned = history.Where(t => !t.Pinned).ToList();

        if (unpinned.Count <= _keepRecentCount)
        {
            return new CompactionResult(history, originalTokens, originalTokens, 0);
        }

        var splitIndex = unpinned.Count - _keepRecentCount;
        var toCompact = unpinned.Take(splitIndex).ToList();
        var recent = unpinned.Skip(splitIndex).ToList();

        var summaryTurn = new ContextTurn("summary", _summarizer(toCompact), Pinned: false);

        var result = new List<ContextTurn>(pinned.Count + 1 + recent.Count);
        result.AddRange(pinned);
        result.Add(summaryTurn);
        result.AddRange(recent);

        var compactedTokens = result.Sum(t => t.EstimatedTokens);
        return new CompactionResult(result, originalTokens, compactedTokens, toCompact.Count);
    }

    private static string DefaultSummarize(IReadOnlyList<ContextTurn> turns)
    {
        var snippets = turns.Select(t =>
        {
            var trimmed = t.Content.Length > 24 ? t.Content[..24] + "..." : t.Content;
            return $"{t.Role}: {trimmed}";
        });
        return "[Summary] " + string.Join(" | ", snippets);
    }
}
