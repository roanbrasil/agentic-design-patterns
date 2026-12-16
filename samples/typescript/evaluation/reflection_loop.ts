/**
 * Reflection Loop Pattern — Generator + Critic iterative refinement.
 *
 * Repeatedly generates/refines an artifact based on structured critic feedback
 * until the quality score meets a target threshold or max rounds are exhausted.
 */

export interface Critique {
  score: number; // 0.0 to 1.0
  feedback: string;
  passed: boolean;
}

export interface ReflectionRound {
  round: number;
  draft: string;
  critique: Critique;
}

export interface ReflectionResult {
  finalDraft: string;
  finalScore: number;
  converged: boolean;
  rounds: ReflectionRound[];
}

export async function runReflectionLoop(options: {
  prompt: string;
  threshold: number;
  maxRounds: number;
  generate: (prompt: string, feedback?: string, previousDraft?: string) => Promise<string> | string;
  critique: (draft: string, prompt: string) => Promise<Critique> | Critique;
}): Promise<ReflectionResult> {
  const rounds: ReflectionRound[] = [];
  let draft = "";
  let feedback: string | undefined;

  for (let round = 1; round <= options.maxRounds; round++) {
    draft = await options.generate(options.prompt, feedback, draft || undefined);
    const critique = await options.critique(draft, options.prompt);
    const passed = critique.passed || critique.score >= options.threshold;
    rounds.push({ round, draft, critique: { ...critique, passed } });

    if (passed) {
      return {
        finalDraft: draft,
        finalScore: critique.score,
        converged: true,
        rounds,
      };
    }

    feedback = critique.feedback;
  }

  const last = rounds[rounds.length - 1];
  return {
    finalDraft: last?.draft ?? "",
    finalScore: last?.critique.score ?? 0,
    converged: false,
    rounds,
  };
}
