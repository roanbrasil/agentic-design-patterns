namespace AgentPatterns.Cognitive;

public record PlanStep(string Id, string Description, IReadOnlyList<string> DependsOn);

public record PlanExecutionReport(
    IReadOnlyList<string> ExecutionOrder,
    IReadOnlyDictionary<string, string> Outputs);

/// <summary>
/// Planning pattern: validates a dependency graph (DAG) of sub-tasks via
/// topological sort, detects cycles, and executes steps respecting dependencies.
/// </summary>
public class PlanExecutor
{
    public static IReadOnlyList<PlanStep> TopologicalSort(IReadOnlyList<PlanStep> steps)
    {
        var byId = steps.ToDictionary(s => s.Id, StringComparer.Ordinal);
        var inDegree = steps.ToDictionary(s => s.Id, _ => 0, StringComparer.Ordinal);
        var dependents = steps.ToDictionary(s => s.Id, _ => new List<string>(), StringComparer.Ordinal);

        foreach (var step in steps)
        {
            foreach (var dep in step.DependsOn)
            {
                if (!byId.ContainsKey(dep))
                    throw new InvalidOperationException($"Step '{step.Id}' depends on unknown step '{dep}'.");
                dependents[dep].Add(step.Id);
                inDegree[step.Id]++;
            }
        }

        var queue = new Queue<string>(inDegree.Where(kv => kv.Value == 0).Select(kv => kv.Key));
        var ordered = new List<PlanStep>();

        while (queue.Count > 0)
        {
            var id = queue.Dequeue();
            ordered.Add(byId[id]);

            foreach (var next in dependents[id])
            {
                inDegree[next]--;
                if (inDegree[next] == 0)
                    queue.Enqueue(next);
            }
        }

        if (ordered.Count != steps.Count)
            throw new InvalidOperationException("Plan contains a cyclic dependency.");

        return ordered;
    }

    public static async Task<PlanExecutionReport> ExecuteAsync(
        IReadOnlyList<PlanStep> steps,
        Func<PlanStep, IReadOnlyDictionary<string, string>, Task<string>> runner)
    {
        var ordered = TopologicalSort(steps);
        var outputs = new Dictionary<string, string>(StringComparer.Ordinal);
        var orderIds = new List<string>(ordered.Count);

        foreach (var step in ordered)
        {
            var result = await runner(step, outputs);
            outputs[step.Id] = result;
            orderIds.Add(step.Id);
        }

        return new PlanExecutionReport(orderIds, outputs);
    }
}
