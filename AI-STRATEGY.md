# AI priorities for Agentic Design Patterns

The following priorities guide future changes. They do not assert that each capability has shipped.

| Priority | First use case |
| --- | --- |
| AI-Enhanced | Suggest a pattern from stated failure modes. |
| AI-Native | Compose a workflow with explicit termination and recovery conditions. |
| AI-Frontier | Compare candidate compositions using the same traces across six languages. |

## Decisions for each change

Start from a reproducible baseline. Describe what remains under user control and
which inputs may leave the deployment. Keep provider adapters replaceable and
avoid requiring another portfolio product. Preserve a local test path.

Keep deterministic examples runnable offline. Never promote a composition that breaks a safety invariant.

## Evaluation and release

Track contract failures, extra calls and termination rate. Record model revision, dataset version,
latency and cost per completed task. Choose acceptance limits before evaluation.
Test missing providers, malformed responses and denied permissions.
Run frontier experiments only by explicit opt-in, with external effects disabled.
Document regressions and the rollback procedure before enabling a new default.
