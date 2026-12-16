/**
 * Agent-as-a-Tool Pattern — Encapsulate a specialist agent behind a typed tool schema.
 *
 * Wraps an autonomous specialist agent behind a strict input/output contract so
 * a parent orchestrator can invoke it just like any deterministic tool.
 */

export interface ToolSchema<TInput, TOutput> {
  name: string;
  description: string;
  validateInput: (raw: unknown) => TInput;
  invoke: (input: TInput) => Promise<TOutput>;
}

export interface SpecialistAgent<TInput, TOutput> {
  id: string;
  run: (input: TInput) => Promise<TOutput> | TOutput;
}

export interface ToolInvocationResult<TOutput> {
  toolName: string;
  agentId: string;
  output: TOutput;
}

export function wrapAgentAsTool<TInput, TOutput>(config: {
  name: string;
  description: string;
  validateInput: (raw: unknown) => TInput;
  agent: SpecialistAgent<TInput, TOutput>;
}): ToolSchema<TInput, ToolInvocationResult<TOutput>> {
  return {
    name: config.name,
    description: config.description,
    validateInput: config.validateInput,
    async invoke(input: TInput): Promise<ToolInvocationResult<TOutput>> {
      const validated = config.validateInput(input);
      const output = await config.agent.run(validated);
      return {
        toolName: config.name,
        agentId: config.agent.id,
        output,
      };
    },
  };
}
