/**
 * Idempotent Agent Pattern — Idempotency-key deduplication store.
 *
 * Ensures that retried or duplicated agent side-effect requests bearing the
 * same idempotency key execute the underlying action at most once and return
 * the cached canonical result on replays.
 */

export interface IdempotentRecord<TResult> {
  key: string;
  result: TResult;
  createdAtMs: number;
}

export interface IdempotentExecution<TResult> {
  result: TResult;
  deduplicated: boolean;
}

export class IdempotentAgentExecutor<TResult> {
  private readonly store = new Map<string, IdempotentRecord<TResult>>();
  private readonly inflight = new Map<string, Promise<TResult>>();

  constructor(private readonly ttlMs: number = 60_000) {}

  async execute(
    idempotencyKey: string,
    action: () => Promise<TResult> | TResult,
    nowMs: number = Date.now()
  ): Promise<IdempotentExecution<TResult>> {
    const existing = this.store.get(idempotencyKey);
    if (existing && nowMs - existing.createdAtMs < this.ttlMs) {
      return { result: existing.result, deduplicated: true };
    }

    const pending = this.inflight.get(idempotencyKey);
    if (pending) {
      const result = await pending;
      return { result, deduplicated: true };
    }

    const promise = Promise.resolve().then(action);
    this.inflight.set(idempotencyKey, promise);

    try {
      const result = await promise;
      this.store.set(idempotencyKey, { key: idempotencyKey, result, createdAtMs: nowMs });
      return { result, deduplicated: false };
    } finally {
      this.inflight.delete(idempotencyKey);
    }
  }

  has(idempotencyKey: string): boolean {
    return this.store.has(idempotencyKey);
  }
}
