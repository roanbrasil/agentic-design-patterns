using AgentPatterns.Cognitive;
using FluentAssertions;

namespace AgentPatterns.Tests;

public class CognitivePatternsTests
{
    // 16. Cognitive/Planning
    [Fact]
    public async Task Planning_ExecutesDagInTopologicalOrderAndDetectsCycles()
    {
        var steps = new List<PlanStep>
        {
            new("report", "Write report", ["analyze"]),
            new("fetch", "Fetch data", []),
            new("analyze", "Analyze data", ["fetch"])
        };

        var report = await PlanExecutor.ExecuteAsync(steps, (step, prev) =>
            Task.FromResult($"{step.Id}<-{string.Join(",", step.DependsOn.Select(d => prev[d]))}"));

        report.ExecutionOrder.Should().Equal("fetch", "analyze", "report");

        var cyclic = new List<PlanStep>
        {
            new("a", "A", ["b"]),
            new("b", "B", ["a"])
        };
        var act = () => PlanExecutor.TopologicalSort(cyclic);
        act.Should().Throw<InvalidOperationException>().WithMessage("*cyclic*");
    }

    // 17. Cognitive/ReasoningTechniques
    [Fact]
    public void ReasoningTechniques_TreeOfThoughtAndSelfConsistencyWork()
    {
        var best = ReasoningEngine.TreeOfThoughtSearch(
            initialPrompt: "start",
            maxDepth: 2,
            beamWidth: 2,
            expand: state => [state + "->A", state + "->B"],
            score: state => state.Count(c => c == 'B') * 10.0);

        best.State.Should().Be("start->B->B");
        best.Path.Should().HaveCount(3);

        var vote = ReasoningEngine.SelfConsistencyVote(["42", " 42 ", "41", "42", "40"]);
        vote.ConsensusAnswer.Should().Be("42");
        vote.Votes.Should().Be(3);
        vote.TotalSamples.Should().Be(5);
    }

    // 18. Cognitive/LearningAdaptation
    [Fact]
    public void LearningAdaptation_RecommendsHighestRewardStrategyFromHistory()
    {
        var learner = new AdaptiveLearner();
        learner.Record(new ExperienceEpisode("sql query optimization", "naive-scan", false, 0.1, "Too slow"));
        learner.Record(new ExperienceEpisode("sql query optimization", "index-rewrite", true, 0.95, "10x faster"));
        learner.Record(new ExperienceEpisode("sql query tuning", "index-rewrite", true, 0.90, "Worked well"));

        var best = learner.RecommendBestStrategy("sql query optimization", defaultStrategy: "naive-scan");
        best.Should().Be("index-rewrite");
    }

    // 19. Cognitive/ExplorationDiscovery
    [Fact]
    public void ExplorationDiscovery_Ucb1ExploresAllArmsThenExploitsBest()
    {
        var explorer = new Ucb1Explorer(["prompt-a", "prompt-b", "prompt-c"]);

        // First 3 selections must explore each untried arm once
        var initialPicks = new HashSet<string>();
        for (var i = 0; i < 3; i++)
        {
            var arm = explorer.SelectNextArm();
            initialPicks.Add(arm);
            explorer.RecordOutcome(arm, arm == "prompt-b" ? 0.95 : 0.1);
        }
        initialPicks.Should().BeEquivalentTo(["prompt-a", "prompt-b", "prompt-c"]);

        // Subsequent rounds should converge on prompt-b as best observed arm
        for (var i = 0; i < 15; i++)
        {
            var arm = explorer.SelectNextArm();
            explorer.RecordOutcome(arm, arm == "prompt-b" ? 0.95 : 0.1);
        }

        explorer.GetBestObservedArm().Name.Should().Be("prompt-b");
    }
}
