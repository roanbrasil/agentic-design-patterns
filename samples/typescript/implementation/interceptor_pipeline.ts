/**
 * Interceptor / Middleware Pipeline Pattern — Before/after hooks around tool/model calls.
 *
 * Composes cross-cutting concerns (logging, auth checks, input mutation,
 * latency timing, output redaction) around a core agent call using an onion
 * middleware pipeline.
 */

export interface CallContext {
  operation: string;
  input: string;
  metadata: Record<string, unknown>;
}

export interface CallResponse {
  output: string;
  metadata: Record<string, unknown>;
}

export type NextFn = (ctx: CallContext) => Promise<CallResponse>;

export type Interceptor = (ctx: CallContext, next: NextFn) => Promise<CallResponse>;

export class InterceptorPipeline {
  private readonly interceptors: Interceptor[] = [];

  use(interceptor: Interceptor): this {
    this.interceptors.push(interceptor);
    return this;
  }

  async execute(ctx: CallContext, coreHandler: NextFn): Promise<CallResponse> {
    let index = -1;

    const dispatch = async (i: number, currentCtx: CallContext): Promise<CallResponse> => {
      if (i <= index) {
        throw new Error("next() called multiple times in interceptor pipeline");
      }
      index = i;
      const fn = i < this.interceptors.length ? this.interceptors[i] : undefined;
      if (!fn) {
        return coreHandler(currentCtx);
      }
      return fn(currentCtx, (nextCtx) => dispatch(i + 1, nextCtx));
    };

    return dispatch(0, ctx);
  }
}
