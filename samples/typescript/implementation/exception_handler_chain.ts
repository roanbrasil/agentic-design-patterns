/**
 * Exception Handler Chain Pattern — Typed error handlers + safe non-disclosure fallback.
 *
 * Routes runtime errors through an ordered chain of specialized handlers. If
 * no handler claims the error, a terminal non-disclosure fallback returns a
 * sanitized message without leaking stack traces or internal secrets.
 */

export class RateLimitError extends Error {
  constructor(
    message: string,
    public readonly retryAfterSeconds: number
  ) {
    super(message);
    this.name = "RateLimitError";
  }
}

export class ToolValidationError extends Error {
  constructor(
    message: string,
    public readonly field: string
  ) {
    super(message);
    this.name = "ToolValidationError";
  }
}

export interface HandledErrorResponse {
  handledBy: string;
  safeMessage: string;
  retryable: boolean;
  retryAfterSeconds?: number;
}

export interface ErrorHandler {
  name: string;
  canHandle: (err: unknown) => boolean;
  handle: (err: unknown) => HandledErrorResponse;
}

export class ExceptionHandlerChain {
  private readonly handlers: ErrorHandler[] = [];

  register(handler: ErrorHandler): this {
    this.handlers.push(handler);
    return this;
  }

  handle(err: unknown): HandledErrorResponse {
    for (const handler of this.handlers) {
      if (handler.canHandle(err)) {
        return handler.handle(err);
      }
    }

    return {
      handledBy: "safe-non-disclosure-fallback",
      safeMessage: "An internal error occurred while processing your request.",
      retryable: false,
    };
  }
}

export function createDefaultAgentErrorChain(): ExceptionHandlerChain {
  return new ExceptionHandlerChain()
    .register({
      name: "rate-limit-handler",
      canHandle: (err) => err instanceof RateLimitError,
      handle: (err) => {
        const rateErr = err as RateLimitError;
        return {
          handledBy: "rate-limit-handler",
          safeMessage: `Service is busy. Please retry after ${rateErr.retryAfterSeconds}s.`,
          retryable: true,
          retryAfterSeconds: rateErr.retryAfterSeconds,
        };
      },
    })
    .register({
      name: "validation-handler",
      canHandle: (err) => err instanceof ToolValidationError,
      handle: (err) => {
        const valErr = err as ToolValidationError;
        return {
          handledBy: "validation-handler",
          safeMessage: `Invalid parameter "${valErr.field}".`,
          retryable: false,
        };
      },
    });
}
