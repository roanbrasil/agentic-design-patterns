# Adapting the harness to an agent framework

Use the [same reservation](harness.md) for each evaluation. Ask for four units, suspend the policy during review, then resume. The correct outcome is a denial with zero inventory writes. A framework that pauses successfully has only completed the first half of the exercise.

## Semantic Kernel in an existing .NET application

Expose a narrow plugin method such as `Inventory.ReserveStock(sku, units)`. Inject a request-scoped host service into the plugin. Keep tenant, reviewer and credentials out of the model-visible function signature. A shared kernel must never hold mutable identity for the current caller across concurrent requests.

Semantic Kernel offers three [filter types](https://learn.microsoft.com/en-us/semantic-kernel/concepts/enterprise-readiness/filters). Each observes a different part of the run.

| Hook | Useful responsibility | Coverage limit |
| --- | --- | --- |
| `IPromptRenderFilter` | Build the permitted prompt context and measure rendering | A native plugin can run without rendering a prompt. |
| `IFunctionInvocationFilter` | Check the plugin/function pair, enforce call budgets and record outcomes around the continuation | Direct calls to an underlying service can skip the kernel. |
| `IAutoFunctionInvocationFilter` | Stop automatic iteration when review is pending or the budget runs out | A manually invoked function still needs authorization. |

For a denied call, return a structured failure without invoking the continuation. For an accepted call, invoke it once. Put ordering-sensitive logic in a single explicit pipeline. The plugin sends the validated proposal to Inventory. If Inventory returns a review request, persist it through the host, stop automatic execution and give the UI an opaque reference. Never hold a database transaction open during review.

## Microsoft Agent Framework

Microsoft publishes a [migration guide from Semantic Kernel](https://learn.microsoft.com/en-us/agent-framework/migration-guide/from-semantic-kernel). For a new Microsoft application, prototype the same tool using [function middleware](https://learn.microsoft.com/en-us/agent-framework/user-guide/agents/agent-middleware) and [approval-required tools](https://learn.microsoft.com/en-us/agent-framework/user-guide/agents/agent-tools). Agent middleware can establish run telemetry. Function middleware sees individual tool attempts. Model client middleware measures inference requests, which can produce several tool calls.

Migrate one read-only plugin first. Compare tool names, parameter schemas, cancellation and exception mapping. Then replay reservation proposals against both adapters with writes disabled. Route writes through one adapter at a time. Keep pending reviews on their original runtime until drained or explicitly migrated. Two runtimes must share the same business request ID if a retry crosses the cutover.

## Other integration points

| Runtime | Where to connect | Test before choosing |
| --- | --- | --- |
| [OpenAI Agents SDK for Python](https://openai.github.io/openai-agents-python/human_in_the_loop/) | Mark tools with `needs_approval`, handle interruptions and resume using `RunState`. | Resume one approved call while a second call remains pending. Verify each approval's scope. |
| [LangGraph](https://docs.langchain.com/oss/javascript/langgraph/thinking-in-langgraph) | Use a checkpointer and `interrupt()` for the review node. Resume the same thread with `Command`. | A resumed node can restart from its beginning. Place the write in an idempotent execution step after review. |
| [Rig for Rust](https://docs.rs/rig-core/latest/rig_core/tool/index.html) | Wrap the domain client in a typed `Tool` implementation. Resolve host context at dispatch. | Demonstrate how the application persists pending reviews and handles task cancellation. |

These are adapter designs. The runnable example uses Python's standard library. It does not install or certify these SDKs.

## Acceptance criteria for a framework change

Run the same labeled cases against the old and new adapter using isolated stores. Capture the proposed command, disposition, number of actual writes and terminal response. Compare business effects even if tool-call order differs.

- A duplicate approval delivery produces one receipt and one pending event.
- A changed tenant or quantity invalidates the previous review.
- A timed-out write becomes an unknown outcome until reconciliation.
- A model asking for an unregistered tool consumes budget and produces no write.
- A suspended policy overrides an earlier approval on resume.

Prefer the smallest integration that passes these checks and fits the team's operational stack. Record SDK versions, state format, ownership of pending reviews and the rollback route in the [workbook](workbook.md).
