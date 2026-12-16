/**
 * Mediator Pattern — Centralized turn & conflict resolution between agents.
 *
 * Agents never negotiate directly with each other; instead, they submit
 * proposals to a central Mediator that enforces turn order, detects conflicts,
 * and resolves them deterministically by priority/confidence.
 */

export interface AgentProposal {
  agentId: string;
  topic: string;
  action: string;
  priority: number;
  confidence: number;
  rationale: string;
}

export interface MediationDecision {
  topic: string;
  winner: AgentProposal;
  rejected: AgentProposal[];
  conflictDetected: boolean;
}

export class AgentMediator {
  private readonly proposalsByTopic = new Map<string, AgentProposal[]>();
  private readonly turnLog: string[] = [];

  submitProposal(proposal: AgentProposal): void {
    this.turnLog.push(`${proposal.agentId}:${proposal.topic}:${proposal.action}`);
    const list = this.proposalsByTopic.get(proposal.topic) ?? [];
    list.push(proposal);
    this.proposalsByTopic.set(proposal.topic, list);
  }

  resolve(topic: string): MediationDecision {
    const proposals = this.proposalsByTopic.get(topic);
    if (!proposals || proposals.length === 0) {
      throw new Error(`No proposals submitted for topic "${topic}"`);
    }

    const distinctActions = new Set(proposals.map((p) => p.action));
    const conflictDetected = distinctActions.size > 1;

    const ranked = [...proposals].sort((a, b) => {
      if (b.priority !== a.priority) return b.priority - a.priority;
      if (b.confidence !== a.confidence) return b.confidence - a.confidence;
      return a.agentId.localeCompare(b.agentId);
    });

    const [winner, ...rejected] = ranked;
    return {
      topic,
      winner,
      rejected,
      conflictDetected,
    };
  }

  getTurnLog(): string[] {
    return [...this.turnLog];
  }
}
