/**
 * Prioritization Pattern — Priority queue scoring urgency, impact, and cost.
 *
 * Computes a Weighted Shortest Job First (WSJF)-style priority score
 * `(urgency * 0.5 + impact * 0.5) / max(cost, 1)` so an agent schedules
 * high-value, time-sensitive, low-effort tasks first.
 */

export interface PrioritizedTask {
  id: string;
  title: string;
  urgency: number; // 1..10
  impact: number; // 1..10
  cost: number; // >= 1
}

export interface ScoredTask extends PrioritizedTask {
  score: number;
}

export function computePriorityScore(task: PrioritizedTask): number {
  const safeCost = Math.max(1, task.cost);
  return (task.urgency * 0.5 + task.impact * 0.5) / safeCost;
}

export class AgentPriorityQueue {
  private readonly items: ScoredTask[] = [];

  enqueue(task: PrioritizedTask): ScoredTask {
    const scored: ScoredTask = { ...task, score: computePriorityScore(task) };
    this.items.push(scored);
    this.items.sort((a, b) => b.score - a.score || a.id.localeCompare(b.id));
    return scored;
  }

  dequeue(): ScoredTask | undefined {
    return this.items.shift();
  }

  peek(): ScoredTask | undefined {
    return this.items[0];
  }

  size(): number {
    return this.items.length;
  }
}
