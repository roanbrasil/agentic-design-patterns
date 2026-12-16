/**
 * Execution Sandbox Pattern — Capability-restricted isolated execution policy.
 *
 * Enforces an explicit deny-by-default capability policy (filesystem paths,
 * network hosts, allowed commands, memory/timeout limits) before executing
 * untrusted agent-generated actions.
 */

export interface SandboxPolicy {
  allowedCommands: string[];
  allowedReadPaths: string[];
  allowedHosts: string[];
  maxExecutionMs: number;
  allowNetwork: boolean;
}

export interface SandboxRequest {
  command: string;
  readPaths?: string[];
  targetHost?: string;
  estimatedDurationMs?: number;
}

export interface SandboxDecision {
  allowed: boolean;
  violations: string[];
}

export class ExecutionSandbox {
  constructor(private readonly policy: SandboxPolicy) {}

  evaluate(request: SandboxRequest): SandboxDecision {
    const violations: string[] = [];

    if (!this.policy.allowedCommands.includes(request.command)) {
      violations.push(`Command "${request.command}" is not allowlisted`);
    }

    for (const path of request.readPaths ?? []) {
      const normalized = path.replace(/\\/g, "/");
      const hasTraversal = normalized.includes("..");
      const permitted =
        !hasTraversal &&
        this.policy.allowedReadPaths.some((prefix) => normalized.startsWith(prefix));
      if (!permitted) {
        violations.push(`Read path "${path}" is outside sandbox boundary`);
      }
    }

    if (request.targetHost) {
      if (!this.policy.allowNetwork) {
        violations.push(`Network access is disabled (host: ${request.targetHost})`);
      } else if (!this.policy.allowedHosts.includes(request.targetHost)) {
        violations.push(`Host "${request.targetHost}" is not allowlisted`);
      }
    }

    if (
      request.estimatedDurationMs !== undefined &&
      request.estimatedDurationMs > this.policy.maxExecutionMs
    ) {
      violations.push(
        `Estimated duration ${request.estimatedDurationMs}ms exceeds limit ${this.policy.maxExecutionMs}ms`
      );
    }

    return { allowed: violations.length === 0, violations };
  }

  async run<T>(request: SandboxRequest, fn: () => Promise<T> | T): Promise<T> {
    const decision = this.evaluate(request);
    if (!decision.allowed) {
      throw new Error(`Sandbox policy violation: ${decision.violations.join("; ")}`);
    }
    return await fn();
  }
}
