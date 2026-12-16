/**
 * Planning Pattern — Goal decomposition into a DAG with dependency tracking.
 *
 * Decomposes a high-level goal into typed plan steps with explicit dependencies,
 * validates acyclicity via topological sort, and executes ready steps in order.
 */

export type StepStatus = "pending" | "completed" | "failed";

export interface PlanStep {
  id: string;
  description: string;
  dependsOn: string[];
  action: (completedOutputs: ReadonlyMap<string, string>) => Promise<string> | string;
}

export interface PlanExecutionResult {
  goal: string;
  order: string[];
  outputs: Record<string, string>;
  statuses: Record<string, StepStatus>;
}

export function topologicalSortPlan(steps: PlanStep[]): PlanStep[] {
  const byId = new Map<string, PlanStep>();
  const inDegree = new Map<string, number>();
  const dependents = new Map<string, string[]>();

  for (const step of steps) {
    byId.set(step.id, step);
    inDegree.set(step.id, 0);
    dependents.set(step.id, []);
  }

  for (const step of steps) {
    for (const dep of step.dependsOn) {
      if (!byId.has(dep)) {
        throw new Error(`Step "${step.id}" depends on unknown step "${dep}"`);
      }
      inDegree.set(step.id, (inDegree.get(step.id) ?? 0) + 1);
      dependents.get(dep)!.push(step.id);
    }
  }

  const queue: string[] = [];
  for (const [id, deg] of inDegree.entries()) {
    if (deg === 0) queue.push(id);
  }

  const ordered: PlanStep[] = [];
  while (queue.length > 0) {
    const id = queue.shift()!;
    ordered.push(byId.get(id)!);
    for (const next of dependents.get(id) ?? []) {
      const nextDeg = (inDegree.get(next) ?? 1) - 1;
      inDegree.set(next, nextDeg);
      if (nextDeg === 0) queue.push(next);
    }
  }

  if (ordered.length !== steps.length) {
    throw new Error("Plan contains a dependency cycle");
  }

  return ordered;
}

export async function executePlan(goal: string, steps: PlanStep[]): Promise<PlanExecutionResult> {
  const ordered = topologicalSortPlan(steps);
  const outputMap = new Map<string, string>();
  const outputs: Record<string, string> = {};
  const statuses: Record<string, StepStatus> = {};

  for (const step of ordered) {
    statuses[step.id] = "pending";
  }

  for (const step of ordered) {
    const result = await step.action(outputMap);
    outputMap.set(step.id, result);
    outputs[step.id] = result;
    statuses[step.id] = "completed";
  }

  return {
    goal,
    order: ordered.map((s) => s.id),
    outputs,
    statuses,
  };
}
