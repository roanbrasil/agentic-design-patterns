package com.agents.patterns.operations;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.Supplier;

/**
 * Pattern: Human-in-the-Loop (HITL)
 * Routes proposed agent actions through a risk-tiered approval gate:
 * LOW-risk actions execute automatically, while MEDIUM and HIGH-risk actions
 * require explicit human approval before execution.
 */
public class HumanInTheLoop {

    public enum RiskLevel { LOW, MEDIUM, HIGH }

    public enum ApprovalStatus { AUTO_APPROVED, HUMAN_APPROVED, REJECTED }

    public record ActionProposal(String actionId, String description, RiskLevel riskLevel) {}

    public record ApprovalDecision(boolean approved, String reviewer, String note) {}

    public record ExecutionOutcome(
            String actionId,
            ApprovalStatus status,
            String result,
            String note) {}

    private final Function<ActionProposal, ApprovalDecision> humanReviewer;
    private final List<ExecutionOutcome> auditTrail = new ArrayList<>();

    public HumanInTheLoop(Function<ActionProposal, ApprovalDecision> humanReviewer) {
        this.humanReviewer = humanReviewer;
    }

    public ExecutionOutcome submit(ActionProposal proposal, Supplier<String> action) {
        if (proposal.riskLevel() == RiskLevel.LOW) {
            String output = action.get();
            ExecutionOutcome outcome = new ExecutionOutcome(
                    proposal.actionId(), ApprovalStatus.AUTO_APPROVED, output, "Low-risk auto-approved");
            auditTrail.add(outcome);
            return outcome;
        }

        ApprovalDecision decision = humanReviewer.apply(proposal);
        if (!decision.approved()) {
            ExecutionOutcome rejected = new ExecutionOutcome(
                    proposal.actionId(), ApprovalStatus.REJECTED, null,
                    "Rejected by " + decision.reviewer() + ": " + decision.note());
            auditTrail.add(rejected);
            return rejected;
        }

        String output = action.get();
        ExecutionOutcome approved = new ExecutionOutcome(
                proposal.actionId(), ApprovalStatus.HUMAN_APPROVED, output,
                "Approved by " + decision.reviewer() + ": " + decision.note());
        auditTrail.add(approved);
        return approved;
    }

    public List<ExecutionOutcome> getAuditTrail() {
        return List.copyOf(auditTrail);
    }
}
