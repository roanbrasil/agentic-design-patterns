namespace AgentPatterns.Cognitive;

public record ThoughtNode(string State, double Score, IReadOnlyList<string> Path);

public record SelfConsistencyResult(string ConsensusAnswer, int Votes, int TotalSamples);

/// <summary>
/// Reasoning Techniques pattern: provides Tree-of-Thought beam search over
/// candidate reasoning branches and Self-Consistency majority voting across samples.
/// </summary>
public static class ReasoningEngine
{
    public static ThoughtNode TreeOfThoughtSearch(
        string initialPrompt,
        int maxDepth,
        int beamWidth,
        Func<string, IEnumerable<string>> expand,
        Func<string, double> score)
    {
        var frontier = new List<ThoughtNode>
        {
            new(initialPrompt, score(initialPrompt), [initialPrompt])
        };

        for (var depth = 0; depth < maxDepth; depth++)
        {
            var candidates = new List<ThoughtNode>();
            foreach (var node in frontier)
            {
                foreach (var childState in expand(node.State))
                {
                    var path = new List<string>(node.Path) { childState };
                    candidates.Add(new ThoughtNode(childState, score(childState), path));
                }
            }

            if (candidates.Count == 0) break;

            frontier = candidates
                .OrderByDescending(c => c.Score)
                .Take(beamWidth)
                .ToList();
        }

        return frontier.OrderByDescending(n => n.Score).First();
    }

    public static SelfConsistencyResult SelfConsistencyVote(IEnumerable<string> sampledAnswers)
    {
        var list = sampledAnswers.ToList();
        if (list.Count == 0)
            throw new ArgumentException("At least one sample is required.", nameof(sampledAnswers));

        var winner = list
            .GroupBy(a => a.Trim(), StringComparer.OrdinalIgnoreCase)
            .OrderByDescending(g => g.Count())
            .First();

        return new SelfConsistencyResult(winner.Key, winner.Count(), list.Count);
    }
}
