# Retry Budget

> Limit the number of extra attempts a logical operation can spend recovering from transient failures.

**Category** — resilience
**EIP Analog** — No direct analog

## Also Known As

Bounded retries.

## Problem

A tool times out. Three layers each allow two retries. The original call can now trigger 27 attempts.

## Forces

F4 (reliability) favors another attempt. F1 (latency) and F3 (token cost) favor stopping early.

## Solution

Give the operation one counter shared by the orchestrator and its adapters. The first call is free. Before each retry, atomically consume one unit. Stop on success, permanent failure or exhaustion. Disable nested retries. Keep the same idempotency key on every attempt.

## Diagram

![The circuit breaker protects the downstream service across requests](../../../img/circuit-break.png)

The breaker shown above protects a service. Check the budget for the individual operation before asking the breaker to admit another call.

## Participants

The caller owns the counter. The adapter classifies failures. The scheduler applies backoff within the deadline.

## Consequences

Work stays bounded during outages. A small allowance may exhaust before the service recovers.

## When to Avoid

Avoid replaying a payment after an ambiguous timeout unless the provider guarantees idempotency. Reconcile the original transaction first.

## Implementation

Run `bash samples/retry-budget/verify.sh` with Python 3, Go, Rust, Java, TypeScript, Node and .NET 9 on PATH. Each row in cases.txt gives the outcome trace, nonnegative retry allowance and expected calls. T means transient, P permanent and S success. The six sequential examples stop when the trace ends.

## Known Uses

The accompanying samples exercise transient tool failures and immediate termination on permanent errors.

## Failure Modes Mitigated

MAST FM-1.3 and FM-1.5 cover repetition and termination. A shared limit reduces amplification during OWASP ASI08 cascading failures.

## Related Patterns

[Circuit Breaker](circuit-breaker.md) and [Dead Letter Agent](dead-letter-agent.md).

## References

[Failure map](../../FAILURE-MAP.md) and [forces](../../FORCES.md).
