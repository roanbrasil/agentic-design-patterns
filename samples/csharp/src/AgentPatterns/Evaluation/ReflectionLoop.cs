namespace AgentPatterns.Evaluation;

public record CritiqueFeedback(double Score, string Notes, bool Passed);

public record ReflectionResult(
    string FinalOutput,
    double FinalScore,
    int Iterations,
    bool Converged,
    IReadOnlyList<CritiqueFeedback> History);

/// <summary>
/// Reflection Loop pattern: iteratively generates and refines output based on
/// structured critic feedback until a quality threshold or max iteration limit is reached.
/// </summary>
public class ReflectionLoop
{
    private readonly double _targetScore;
    private readonly int _maxIterations;

    public ReflectionLoop(double targetScore = 0.85, int maxIterations = 4)
    {
        _targetScore = targetScore;
        _maxIterations = maxIterations;
    }

    public async Task<ReflectionResult> RunAsync(
        string prompt,
        Func<string, string?, Task<string>> generateAsync,
        Func<string, Task<CritiqueFeedback>> critiqueAsync)
    {
        var history = new List<CritiqueFeedback>();
        string? feedback = null;
        var currentOutput = string.Empty;

        for (var i = 1; i <= _maxIterations; i++)
        {
            currentOutput = await generateAsync(prompt, feedback);
            var critique = await critiqueAsync(currentOutput);
            history.Add(critique);

            if (critique.Passed || critique.Score >= _targetScore)
            {
                return new ReflectionResult(currentOutput, critique.Score, i, Converged: true, history);
            }

            feedback = critique.Notes;
        }

        var lastScore = history.Count > 0 ? history[^1].Score : 0.0;
        return new ReflectionResult(currentOutput, lastScore, history.Count, Converged: false, history);
    }
}
