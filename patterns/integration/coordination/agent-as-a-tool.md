# Agent-as-a-Tool

> Encapsulate a complete specialist agent behind a standard synchronous tool/plugin interface so a primary agent can delegate bounded subtasks without ever transferring conversation control or exposing the user loop.

**Category:** coordination
**Maturity:** ★★ Established
**EIP Analog:** Service Activator / Synchronous RPC Facade

---

## Also Known As

Encapsulated Sub-Agent, Agent Tool Wrapper (OpenAI Agents SDK `agent.as_tool()`), Semantic Kernel Agent Plugin, Sub-Agent Tool (Google ADK `AgentTool`).

---

## Problem

Teams building multi-agent systems often default to **Handoffs** ([Peer-to-Peer Delegation](peer-to-peer-delegation.md)) whenever a second specialist is needed. In a handoff, conversation control transfers completely to the specialist — which means the specialist must know how to talk to the end user, maintain tone/persona, and remember to hand control back. When you simply want a primary agent to invoke a bounded specialist capability (e.g., "translate this clause," "audit this SQL query," "summarize these 5 SEC filings") and stay in charge of the user conversation, full control transfer creates unnecessary coordination complexity and jarring UX.

The core tension: how do you compose specialized agents modularly while keeping a single primary agent in complete control of the user session and final synthesis?

---

## Forces

- **F2 Coupling / F6 Observability** — wrapping a specialist agent behind a typed tool contract (`name`, `input_schema`, `output_schema`) decouples its internal prompts, model, and loop from the caller (F2) while keeping a single, linear top-level trace (F6).
- **F13 Context pollution** — the specialist runs in an isolated, disposable context window and returns only its compact final answer, protecting the primary agent from intermediate tool noise (F13).
- **F1 Latency / F3 Token cost** — invoking a nested agent loop synchronously adds latency and nested LLM calls (F1, F3), so each wrapped sub-agent must have strict step/timeout caps.

---

## Solution

Expose each specialist agent through the exact same **Tool / Plugin contract** used for deterministic functions (e.g., MCP Tool, Semantic Kernel Plugin, OpenAI `as_tool()`):

1. **Typed Tool Contract:** Define a narrow, structured input schema (only the exact parameters the specialist needs — never the parent's raw chat history) and a structured return type.
2. **Isolated Sub-Agent Execution:** When the Primary Agent calls the tool, the Harness spawns the Specialist Agent in a fresh, isolated context window with its own system prompt, scoped tools, and step budget.
3. **Synchronous Return & Control Retention:** The Specialist runs to completion and returns a compact result string/JSON as a normal tool observation. The Primary Agent retains uninterrupted ownership of the user conversation and decides how to synthesize or act on the result.

> **Decision rule — Agent-as-a-Tool vs. Handoff:**
> - Use **Agent-as-a-Tool** when the Primary Agent must *retain control* and combine outputs from one or more specialists.
> - Use **Handoff / [Peer-to-Peer Delegation](peer-to-peer-delegation.md)** when the specialist should *take over* the multi-turn conversation directly with the user.

---

## Diagram

![Agent-as-a-Tool — Primary Agent retains conversation control and invokes Specialist Agent A and Specialist Agent B synchronously through Tool/Plugin interfaces with isolated contexts](../../../img/agent-as-a-tool.png)

---

## Participants

| Participant | Role |
|---|---|
| **Primary Agent** | Owns the user loop, decides when to call specialist tools, and synthesizes final responses |
| **Tool / Plugin Wrapper** | Exposes the specialist's capability via a typed schema (MCP Tool / Kernel Plugin) and enforces timeouts |
| **Specialist Sub-Agent** | Executes a bounded reasoning/tool loop inside an isolated context window and returns a compact artifact |

---

## Consequences

**Benefits:**
- ✅ Single consistent user persona and uninterrupted conversation control
- ✅ Clean context isolation — specialist reasoning and tool noise never pollute the primary agent's context
- ✅ Specialists can use different models, frameworks, or MCP servers behind a uniform tool contract

**Trade-offs:**
- ❌ Synchronous nesting increases tail latency if the primary agent calls multiple specialists sequentially (combine with [Scatter-Gather](../routing/scatter-gather.md) for parallel tool calls)
- ❌ Cannot easily ask the end user multi-turn clarifying questions directly without bubbling a clarification request back through the primary agent

---

## When to Avoid

- **Dedicated multi-turn specialist workflows** (e.g., transferring a customer to a live Billing or Technical Support specialist for a 10-turn interactive session) — use [Peer-to-Peer Delegation](peer-to-peer-delegation.md) / Handoff instead.
- **Deterministic logic** that does not need an LLM at all — use a plain [Tool Provider](../context/tool-provider.md) function.

---

## Implementation

Runnable implementation: [samples/python/coordination/agent_as_a_tool.py](../../../samples/python/coordination/agent_as_a_tool.py)

```python
def as_tool(name: str, description: str, specialist_fn):
    def invoke(**kwargs) -> dict:
        # Runs specialist in an isolated context and returns compact result
        return {"tool": name, "output": specialist_fn(**kwargs)}
    invoke.__name__ = name
    invoke.__doc__ = description
    return invoke
```

---

## Known Uses

- **OpenAI Agents SDK** — `specialist_agent.as_tool(tool_name=..., tool_description=...)` first-class primitive.
- **Microsoft Semantic Kernel / Agent Framework** — registering a `ChatCompletionAgent` as a `KernelPlugin` function callable by an orchestrator agent.
- **Google ADK** — `AgentTool(agent=specialist)` wrapping sub-agents as callable tools.
- **MCP Server wrapping an Agent** — exposing an entire specialist agent behind a single MCP `tools/call` endpoint.

---

## Related Patterns

- *alternative-to* [Peer-to-Peer Delegation](peer-to-peer-delegation.md) — Handoff transfers control; Agent-as-a-Tool retains control.
- *uses* [Tool Provider](../context/tool-provider.md) — uses the exact same vertical tool invocation contract.
- *complements* [Context Compaction & Handoff Filter](../context/context-compaction.md) — passes only compact, scoped inputs to the specialist.
- *complements* [Delegated Agent Identity (OBO)](../security/delegated-identity.md) — propagates attenuated user scopes into the wrapped specialist.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Agent-as-a-Tool mitigates it |
|---|---|
| **FM-1.2** Disobey role specification | Typed tool schema restricts the specialist strictly to its bounded subtask |
| **FM-1.4** Loss of conversation history / context | Primary agent never loses user session state during specialist execution |
| **FM-2.3** Task derailment | Specialist runs in an isolated context and cannot hijack the primary conversation loop |

---

## References

- OpenAI (2025). *OpenAI Agents SDK — Agents as Tools vs. Handoffs.*
- Microsoft (2025–2026). *Semantic Kernel & Microsoft Agent Framework — Agents as Plugins.*
- Google (2025). *Agent Development Kit (ADK) — `AgentTool`.*
