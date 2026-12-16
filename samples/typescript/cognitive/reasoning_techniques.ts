/**
 * Reasoning Techniques Pattern — Structured CoT / ToT branch scoring & selection.
 *
 * Explores multiple candidate reasoning paths (Tree-of-Thought branches),
 * evaluates each node with a deterministic scoring heuristic, prunes low-scoring
 * branches via beam width, and returns the highest-scoring reasoning trace.
 */

export interface ThoughtNode {
  id: string;
  thought: string;
  depth: number;
  score: number;
  path: string[];
}

export interface TreeOfThoughtResult {
  bestNode: ThoughtNode;
  exploredCount: number;
}

export function solveTreeOfThought(options: {
  rootPrompt: string;
  maxDepth: number;
  beamWidth: number;
  expand: (node: ThoughtNode) => string[];
  scoreThought: (thought: string, path: string[]) => number;
}): TreeOfThoughtResult {
  let frontier: ThoughtNode[] = [
    {
      id: "root",
      thought: options.rootPrompt,
      depth: 0,
      score: 0,
      path: [options.rootPrompt],
    },
  ];

  let exploredCount = 1;
  let bestNode = frontier[0];
  let idCounter = 1;

  for (let depth = 1; depth <= options.maxDepth; depth++) {
    const candidates: ThoughtNode[] = [];

    for (const parent of frontier) {
      const children = options.expand(parent);
      for (const childThought of children) {
        const path = [...parent.path, childThought];
        const score = options.scoreThought(childThought, path);
        const childNode: ThoughtNode = {
          id: `node-${idCounter++}`,
          thought: childThought,
          depth,
          score,
          path,
        };
        exploredCount += 1;
        candidates.push(childNode);
        if (score > bestNode.score) {
          bestNode = childNode;
        }
      }
    }

    if (candidates.length === 0) break;

    frontier = candidates
      .sort((a, b) => b.score - a.score)
      .slice(0, options.beamWidth);
  }

  return { bestNode, exploredCount };
}
