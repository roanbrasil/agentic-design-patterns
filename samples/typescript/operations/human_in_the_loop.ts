/**
 * Human-in-the-Loop Pattern — Risk-tiered approval gate with automated pre-controls.
 *
 * Classifies agent actions by risk tier:
 * - low: auto-approved after pre-controls pass
 * - medium/high: escalated to a human reviewer callback
 * - critical: denied unless pre-controls pass AND explicit human approval is granted
 */

export type RiskTier = "low" | "medium" | "high" | "critical";

export interface ActionProposal {
  id: string;
  action: string;
  riskTier: RiskTier;
  amountUsd?: number;
}

export interface ApprovalDecision {
  approved: boolean;
  requiresHuman: boolean;
  reason: string;
  approver: "automated" | "human" | "policy";
}

export type HumanReviewer = (
  proposal: ActionProposal
) => Promise<{ approved: boolean; note: string }> | { approved: boolean; note: string };

export class HumanInTheLoopGate {
  constructor(
    private readonly maxAutoAmountUsd: number,
    private readonly reviewer: HumanReviewer
  ) {}

  async evaluate(proposal: ActionProposal): Promise<ApprovalDecision> {
    if (proposal.amountUsd !== undefined && proposal.amountUsd < 0) {
      return {
        approved: false,
        requiresHuman: false,
        reason: "Pre-control failed: negative amount is not allowed",
        approver: "policy",
      };
    }

    const exceedsAutoLimit =
      proposal.amountUsd !== undefined && proposal.amountUsd > this.maxAutoAmountUsd;

    if (proposal.riskTier === "low" && !exceedsAutoLimit) {
      return {
        approved: true,
        requiresHuman: false,
        reason: "Auto-approved: low risk within automated pre-control limits",
        approver: "automated",
      };
    }

    const review = await this.reviewer(proposal);
    return {
      approved: review.approved,
      requiresHuman: true,
      reason: review.note,
      approver: "human",
    };
  }
}
