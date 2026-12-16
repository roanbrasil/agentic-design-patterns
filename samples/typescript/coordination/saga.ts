/**
 * Saga Pattern — Forward steps + reverse compensating transactions on failure.
 *
 * Executes a sequence of distributed agent actions; if any step fails, all
 * previously completed steps are rolled back in reverse order via their
 * compensating actions.
 */

export interface SagaStep<TContext> {
  name: string;
  execute: (ctx: TContext) => Promise<void> | void;
  compensate: (ctx: TContext) => Promise<void> | void;
}

export interface SagaResult<TContext> {
  succeeded: boolean;
  completedSteps: string[];
  compensatedSteps: string[];
  failedStep?: string;
  error?: string;
  context: TContext;
}

export class SagaOrchestrator<TContext> {
  constructor(private readonly steps: SagaStep<TContext>[]) {}

  async run(context: TContext): Promise<SagaResult<TContext>> {
    const completed: SagaStep<TContext>[] = [];
    const compensatedSteps: string[] = [];

    for (const step of this.steps) {
      try {
        await step.execute(context);
        completed.push(step);
      } catch (err) {
        for (let i = completed.length - 1; i >= 0; i--) {
          const prev = completed[i];
          await prev.compensate(context);
          compensatedSteps.push(prev.name);
        }

        return {
          succeeded: false,
          completedSteps: completed.map((s) => s.name),
          compensatedSteps,
          failedStep: step.name,
          error: err instanceof Error ? err.message : String(err),
          context,
        };
      }
    }

    return {
      succeeded: true,
      completedSteps: completed.map((s) => s.name),
      compensatedSteps,
      context,
    };
  }
}
