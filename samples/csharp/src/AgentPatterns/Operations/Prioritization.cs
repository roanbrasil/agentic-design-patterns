namespace AgentPatterns.Operations;

public record PrioritizedTask(
    string Id,
    string Description,
    double Urgency,
    double Impact,
    double Effort)
{
    public double Score => (Urgency * 0.5 + Impact * 0.5) / Math.Max(0.1, Effort);
}

/// <summary>
/// Prioritization pattern: ranks and dispatches competing agent tasks using
/// weighted urgency, impact, and effort scoring (WSJF-style).
/// </summary>
public class TaskPrioritizer
{
    private readonly List<PrioritizedTask> _queue = [];

    public int Count => _queue.Count;

    public void Enqueue(PrioritizedTask task) => _queue.Add(task);

    public PrioritizedTask? DequeueNext()
    {
        if (_queue.Count == 0) return null;

        var bestIndex = 0;
        for (var i = 1; i < _queue.Count; i++)
        {
            if (_queue[i].Score > _queue[bestIndex].Score)
                bestIndex = i;
        }

        var next = _queue[bestIndex];
        _queue.RemoveAt(bestIndex);
        return next;
    }

    public IReadOnlyList<PrioritizedTask> PeekRanked() =>
        _queue.OrderByDescending(t => t.Score).ToList();
}
