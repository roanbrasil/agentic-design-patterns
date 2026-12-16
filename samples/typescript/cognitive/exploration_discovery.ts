/**
 * Exploration & Discovery Pattern — Hypothesis generation, probe scoring & frontier convergence.
 *
 * Iteratively generates hypotheses, probes their information gain / evidence
 * score, and expands the most promising frontier until a high-confidence
 * discovery threshold is reached or the exploration budget is exhausted.
 */

export interface Hypothesis {
  id: string;
  statement: string;
  evidenceScore: number; // 0.0 to 1.0
  novelty: number; // 0.0 to 1.0
}

export interface DiscoveryResult {
  converged: boolean;
  topHypothesis: Hypothesis;
  explored: Hypothesis[];
}

export function runExplorationLoop(options: {
  seedHypotheses: string[];
  convergenceThreshold: number;
  maxProbes: number;
  probe: (statement: string) => { evidenceScore: number; novelty: number; followUps: string[] };
}): DiscoveryResult {
  const queue: string[] = [...options.seedHypotheses];
  const visited = new Set<string>();
  const explored: Hypothesis[] = [];
  let counter = 1;

  while (queue.length > 0 && explored.length < options.maxProbes) {
    const statement = queue.shift()!;
    if (visited.has(statement)) continue;
    visited.add(statement);

    const outcome = options.probe(statement);
    const hypothesis: Hypothesis = {
      id: `hyp-${counter++}`,
      statement,
      evidenceScore: outcome.evidenceScore,
      novelty: outcome.novelty,
    };
    explored.push(hypothesis);

    if (hypothesis.evidenceScore >= options.convergenceThreshold) {
      return {
        converged: true,
        topHypothesis: hypothesis,
        explored,
      };
    }

    for (const next of outcome.followUps) {
      if (!visited.has(next)) {
        queue.push(next);
      }
    }
  }

  const topHypothesis = [...explored].sort(
    (a, b) => b.evidenceScore - a.evidenceScore
  )[0];

  if (!topHypothesis) {
    throw new Error("No hypotheses were explored");
  }

  return {
    converged: topHypothesis.evidenceScore >= options.convergenceThreshold,
    topHypothesis,
    explored,
  };
}
