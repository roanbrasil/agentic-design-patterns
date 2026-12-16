/**
 * Broker Pattern — Capability-based routing & multi-provider broker.
 *
 * Registers heterogeneous agent providers with capabilities, latency/cost
 * metadata, and health status, then routes incoming tasks to the best
 * matching healthy provider with automatic failover.
 */

export interface ProviderMetadata {
  id: string;
  capabilities: string[];
  costPerCall: number;
  latencyMs: number;
  healthy: boolean;
}

export type ProviderHandler = (task: BrokerTask) => Promise<string> | string;

export interface RegisteredProvider {
  meta: ProviderMetadata;
  handler: ProviderHandler;
}

export interface BrokerTask {
  id: string;
  requiredCapabilities: string[];
  payload: string;
  maxCost?: number;
}

export interface BrokerResult {
  taskId: string;
  providerId: string;
  output: string;
  cost: number;
  attemptedProviders: string[];
}

export class AgentBroker {
  private readonly providers = new Map<string, RegisteredProvider>();

  register(meta: ProviderMetadata, handler: ProviderHandler): void {
    this.providers.set(meta.id, { meta: { ...meta }, handler });
  }

  setHealth(providerId: string, healthy: boolean): void {
    const entry = this.providers.get(providerId);
    if (entry) {
      entry.meta.healthy = healthy;
    }
  }

  findCandidates(task: BrokerTask): RegisteredProvider[] {
    const required = task.requiredCapabilities.map((c) => c.toLowerCase());
    return Array.from(this.providers.values())
      .filter((entry) => {
        if (!entry.meta.healthy) return false;
        if (task.maxCost !== undefined && entry.meta.costPerCall > task.maxCost) {
          return false;
        }
        const caps = new Set(entry.meta.capabilities.map((c) => c.toLowerCase()));
        return required.every((cap) => caps.has(cap));
      })
      .sort((a, b) => {
        const scoreA = a.meta.costPerCall * 1000 + a.meta.latencyMs;
        const scoreB = b.meta.costPerCall * 1000 + b.meta.latencyMs;
        return scoreA - scoreB;
      });
  }

  async dispatch(task: BrokerTask): Promise<BrokerResult> {
    const candidates = this.findCandidates(task);
    if (candidates.length === 0) {
      throw new Error(
        `No healthy provider satisfies capabilities [${task.requiredCapabilities.join(", ")}]`
      );
    }

    const attempted: string[] = [];
    let lastError: unknown;

    for (const candidate of candidates) {
      attempted.push(candidate.meta.id);
      try {
        const output = await candidate.handler(task);
        return {
          taskId: task.id,
          providerId: candidate.meta.id,
          output,
          cost: candidate.meta.costPerCall,
          attemptedProviders: attempted,
        };
      } catch (err) {
        lastError = err;
        candidate.meta.healthy = false;
      }
    }

    throw new Error(
      `All candidate providers failed for task ${task.id}: ${
        lastError instanceof Error ? lastError.message : String(lastError)
      }`
    );
  }
}
