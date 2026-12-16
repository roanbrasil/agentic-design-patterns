/**
 * Learning & Adaptation Pattern — Episodic feedback store adapting strategy weights.
 *
 * Records task outcomes (reward signals) per strategy in an episodic memory
 * store and updates strategy weights via exponential moving average so the
 * agent progressively favors higher-performing strategies.
 */

export interface EpisodeRecord {
  strategy: string;
  reward: number; // 0.0 to 1.0
  notes?: string;
}

export class AdaptiveStrategyLearner {
  private readonly weights = new Map<string, number>();
  private readonly episodes: EpisodeRecord[] = [];

  constructor(
    initialStrategies: string[],
    private readonly learningRate: number = 0.3
  ) {
    for (const strategy of initialStrategies) {
      this.weights.set(strategy, 0.5);
    }
  }

  recordFeedback(episode: EpisodeRecord): number {
    this.episodes.push(episode);
    const current = this.weights.get(episode.strategy) ?? 0.5;
    const updated =
      current * (1 - this.learningRate) + episode.reward * this.learningRate;
    this.weights.set(episode.strategy, updated);
    return updated;
  }

  selectBestStrategy(): string {
    let bestName = "";
    let bestWeight = -Infinity;
    for (const [name, weight] of this.weights.entries()) {
      if (weight > bestWeight) {
        bestWeight = weight;
        bestName = name;
      }
    }
    if (!bestName) {
      throw new Error("No strategies registered");
    }
    return bestName;
  }

  getWeight(strategy: string): number {
    return this.weights.get(strategy) ?? 0;
  }

  getEpisodeCount(): number {
    return this.episodes.length;
  }
}
