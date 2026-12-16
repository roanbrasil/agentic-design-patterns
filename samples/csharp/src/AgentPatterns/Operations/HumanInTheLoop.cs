namespace AgentPatterns.Operations;

public enum RiskLevel { Low, Medium, High, Critical }

public record ApprovalRequest(string ActionName, string Payload, RiskLevel Risk);

public record ApprovalDecision(bool Approved, string Reviewer, string? Reason = null);

public record HitlExecutionResult(bool Executed, bool RequiredHumanApproval, string Output, string? RejectionReason = null);

/// <summary>
/// Human-in-the-Loop (HITL) pattern: automatically executes low-risk actions while
/// escalating high-risk actions to a human reviewer before execution.
/// </summary>
public class HumanInTheLoopGate
{
    private readonly RiskLevel _approvalThreshold;
    private readonly Func<ApprovalRequest, Task<ApprovalDecision>> _reviewer;

    public HumanInTheLoopGate(
        Func<ApprovalRequest, Task<ApprovalDecision>> reviewer,
        RiskLevel approvalThreshold = RiskLevel.High)
    {
        _reviewer = reviewer;
        _approvalThreshold = approvalThreshold;
    }

    public async Task<HitlExecutionResult> ExecuteAsync(
        ApprovalRequest request,
        Func<string, Task<string>> action)
    {
        var needsApproval = request.Risk >= _approvalThreshold;
        if (needsApproval)
        {
            var decision = await _reviewer(request);
            if (!decision.Approved)
            {
                return new HitlExecutionResult(
                    Executed: false,
                    RequiredHumanApproval: true,
                    Output: string.Empty,
                    RejectionReason: decision.Reason ?? $"Rejected by {decision.Reviewer}");
            }
        }

        var output = await action(request.Payload);
        return new HitlExecutionResult(Executed: true, RequiredHumanApproval: needsApproval, Output: output);
    }
}
