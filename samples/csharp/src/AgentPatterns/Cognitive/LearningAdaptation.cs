namespace AgentPatterns.Cognitive;

public record ExperienceEpisode(
    string TaskSignature,
    string Strategy,
    bool Succeeded,
    double Reward,
    string Lesson);

/// <summary>
/// Learning &amp; Adaptation pattern: records episodic outcomes and adapts strategy
/// selection toward higher-reward approaches based on historical performance.
/// </summary>
public class AdaptiveLearner
{
    private readonly List<ExperienceEpisode> _episodes = [];

    public IReadOnlyList<ExperienceEpisode> Episodes => _episodes;

    public void Record(ExperienceEpisode episode) => _episodes.Add(episode);

    public IReadOnlyList<ExperienceEpisode> RecallRelevant(string taskSignature, int topK = 3)
    {
        var terms = taskSignature.Split(' ', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        return _episodes
            .Select(ep => (
                Episode: ep,
                Overlap: terms.Count(t => ep.TaskSignature.Contains(t, StringComparison.OrdinalIgnoreCase))))
            .Where(x => x.Overlap > 0)
            .OrderByDescending(x => x.Overlap)
            .ThenByDescending(x => x.Episode.Reward)
            .Take(topK)
            .Select(x => x.Episode)
            .ToList();
    }

    public string RecommendBestStrategy(string taskSignature, string defaultStrategy)
    {
        var relevant = RecallRelevant(taskSignature, topK: 20);
        if (relevant.Count == 0) return defaultStrategy;

        return relevant
            .GroupBy(e => e.Strategy, StringComparer.OrdinalIgnoreCase)
            .OrderByDescending(g => g.Average(e => e.Reward))
            .First()
            .Key;
    }
}
