using AgentPatterns.Operations;
using FluentAssertions;

namespace AgentPatterns.Tests;

public class OperationsPatternsTests
{
    // 20. Operations/HumanInTheLoop
    [Fact]
    public async Task HumanInTheLoop_AutoRunsLowRiskAndEscalatesHighRisk()
    {
        var gate = new HumanInTheLoopGate(
            reviewer: req => Task.FromResult(
                req.Payload.Contains("delete-all")
                    ? new ApprovalDecision(false, "ops-lead", "Too destructive")
                    : new ApprovalDecision(true, "ops-lead")),
            approvalThreshold: RiskLevel.High);

        var low = await gate.ExecuteAsync(
            new ApprovalRequest("read-metrics", "cpu", RiskLevel.Low),
            p => Task.FromResult($"ok:{p}"));
        low.Executed.Should().BeTrue();
        low.RequiredHumanApproval.Should().BeFalse();

        var rejected = await gate.ExecuteAsync(
            new ApprovalRequest("purge-db", "delete-all", RiskLevel.Critical),
            p => Task.FromResult($"ok:{p}"));
        rejected.Executed.Should().BeFalse();
        rejected.RequiredHumanApproval.Should().BeTrue();
        rejected.RejectionReason.Should().Contain("destructive");
    }

    // 21. Operations/ResourceAwareOptimization
    [Fact]
    public void ResourceAwareRouter_SelectsCheapestSuitableModelAndTracksBudget()
    {
        var router = new ResourceAwareRouter(
            [
                new ModelTier("nano", 0.01, 0.0, 0.4),
                new ModelTier("pro", 0.10, 0.4, 1.0)
            ],
            totalBudget: 0.12);

        var easy = router.Route(0.2);
        easy.SelectedModel.Should().Be("nano");
        router.RemainingBudget.Should().BeApproximately(0.11, 0.0001);

        var hard = router.Route(0.9);
        hard.SelectedModel.Should().Be("pro");
        router.RemainingBudget.Should().BeApproximately(0.01, 0.0001);

        // Remaining budget is 0.01, so a hard task falls back to affordable "nano"
        var fallback = router.Route(0.9);
        fallback.SelectedModel.Should().Be("nano");
    }

    // 22. Operations/GoalSettingMonitoring
    [Fact]
    public void GoalMonitor_TracksProgressStallAndAchievement()
    {
        var monitor = new GoalMonitor();
        monitor.DefineGoal(new GoalDefinition("coverage", "Reach 100% test coverage", TargetValue: 100, MaxStalledChecks: 2));

        var s1 = monitor.RecordProgress("coverage", 40);
        s1.Status.Should().Be(GoalStatus.OnTrack);

        var s2 = monitor.RecordProgress("coverage", 40);
        s2.Status.Should().Be(GoalStatus.AtRisk);

        var s3 = monitor.RecordProgress("coverage", 40);
        s3.Status.Should().Be(GoalStatus.Stalled);

        var s4 = monitor.RecordProgress("coverage", 100);
        s4.Status.Should().Be(GoalStatus.Achieved);
        s4.ProgressRatio.Should().Be(1.0);
    }

    // 23. Operations/Prioritization
    [Fact]
    public void TaskPrioritizer_DequeuesHighestWeightedScoreFirst()
    {
        var prioritizer = new TaskPrioritizer();
        prioritizer.Enqueue(new PrioritizedTask("low", "Update footer", Urgency: 2, Impact: 2, Effort: 4));
        prioritizer.Enqueue(new PrioritizedTask("critical", "Fix auth outage", Urgency: 10, Impact: 10, Effort: 1));
        prioritizer.Enqueue(new PrioritizedTask("medium", "Refactor cache", Urgency: 5, Impact: 6, Effort: 2));

        prioritizer.DequeueNext()!.Id.Should().Be("critical");
        prioritizer.DequeueNext()!.Id.Should().Be("medium");
        prioritizer.DequeueNext()!.Id.Should().Be("low");
    }

    // 24. Operations/AiGateway
    [Fact]
    public async Task AiGateway_FailsOverCachesAndEnforcesRateLimit()
    {
        var gateway = new AiGateway(rateLimitPerClient: 2)
            .AddProvider("primary", _ => throw new HttpRequestException("503"))
            .AddProvider("backup", p => Task.FromResult($"backup:{p}"));

        var first = await gateway.SendAsync("client-1", "hello");
        first.ProviderName.Should().Be("backup");
        first.CacheHit.Should().BeFalse();

        var second = await gateway.SendAsync("client-1", "hello");
        second.CacheHit.Should().BeTrue();
        second.Output.Should().Be("backup:hello");

        var third = () => gateway.SendAsync("client-1", "another");
        await third.Should().ThrowAsync<InvalidOperationException>().WithMessage("*Rate limit*");
    }

    // 25. Operations/PolicyAsCodeGovernance
    [Fact]
    public void PolicyGovernanceEngine_EvaluatesRulesAndMaintainsTamperEvidentSha256Chain()
    {
        var engine = new PolicyGovernanceEngine()
            .AddRule("no-prod-delete", ctx => !(ctx.Action == "delete" && ctx.Resource.StartsWith("prod:")), "Production deletes are forbidden.");

        var r1 = engine.Evaluate(new PolicyContext("agent-1", "read", "prod:orders"));
        r1.Allowed.Should().BeTrue();

        var r2 = engine.Evaluate(new PolicyContext("agent-1", "delete", "prod:orders"));
        r2.Allowed.Should().BeFalse();
        r2.Reason.Should().Contain("no-prod-delete");

        engine.VerifyAuditChain().Should().BeTrue();

        // Tampering with an entry breaks the SHA-256 chain
        var tamperedLog = engine.AuditLog.ToList();
        tamperedLog[0] = tamperedLog[0] with { Actor = "attacker" };
        PolicyGovernanceEngine.VerifyAuditChain(tamperedLog).Should().BeFalse();
    }

    // 26. Operations/DeclarativeGenerativeUi
    [Fact]
    public void DeclarativeUiRenderer_ValidatesAllowlistedComponentsAndRejectsUnknown()
    {
        var renderer = new DeclarativeUiRenderer()
            .RegisterComponent("Card", "title")
            .RegisterComponent("Metric", "label", "value");

        var validTree = new UiComponentNode(
            "Card",
            new Dictionary<string, string> { ["title"] = "Revenue" },
            [new UiComponentNode("Metric", new Dictionary<string, string> { ["label"] = "MRR", ["value"] = "$50k" })]);

        var ok = renderer.ValidateAndSerialize(validTree);
        ok.Valid.Should().BeTrue();
        ok.SerializedJson.Should().Contain("Revenue");

        var unsafeTree = new UiComponentNode(
            "ScriptTag",
            new Dictionary<string, string> { ["src"] = "evil.js" });

        var rejected = renderer.ValidateAndSerialize(unsafeTree);
        rejected.Valid.Should().BeFalse();
        rejected.Errors.Should().ContainSingle(e => e.Contains("ScriptTag"));
    }
}
