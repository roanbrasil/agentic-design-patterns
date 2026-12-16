# Declarative Generative UI

> Emit validated, declarative UI specifications (JSON) bound to a closed catalog of pre-approved native client components — streamed over an event bus — so agents render rich interactive interfaces without text walls or raw HTML/JS injection risks.

**Category:** operations
**Maturity:** ★ Emerging
**EIP Analog:** Document Message + Canonical Data Model (presentation layer)

---

## Also Known As

A2UI (Google Agent-to-User Interface), AG-UI (Agent-User Interaction Protocol), Generative UI, Catalog-Bound UI Projection, Hybrid MCP Apps.

---

## Problem

Forcing every agent interaction through plain-text chat bubbles ("walls of text") creates terrible UX for structured workflows: comparing 5 flights, filling a multi-field approval form, inspecting a fraud timeline, or toggling filters. Conversely, letting an LLM generate raw HTML, CSS, and JavaScript and injecting it into a web or mobile app opens severe **Cross-Site Scripting (XSS)**, clickjacking, and data-exfiltration vulnerabilities while breaking visual consistency across platforms (Web, iOS, Android).

The core tension: how do you let agents dynamically compose rich, context-aware user interfaces at runtime while preserving strict security, native look-and-feel, and cross-platform portability?

---

## Forces

- **F4 Answer quality (UX) vs. F5 Blast radius / F7 Trust asymmetry** — dynamic UIs dramatically improve human comprehension and decision speed (F4), but raw generated code is an unacceptable XSS vector (F5, F7). Restricting output to a closed declarative component catalog resolves both.
- **F2 Coupling** — separating *what* to display (agent-emitted declarative JSON) from *how* to render it (client-owned React/Flutter/SwiftUI components) keeps agents completely decoupled from frontend frameworks (F2).
- **F1 Latency** — streaming incremental UI deltas over an event bus (AG-UI / SSE / WebSocket) lets users see progressive rendering rather than waiting for full generation (F1).

---

## Solution

Split agent-to-user presentation into three clean layers:

1. **Approved Component Catalog (Client-Owned):** Declare a finite, versioned schema of allowed UI primitives (e.g., `Card`, `Table`, `ApprovalForm`, `MetricBadge`, `Chart`) with strictly typed props.
2. **Declarative UI Emission + Harness Validation:** The Agent emits a declarative JSON spec (e.g., `application/a2ui+json`) referencing only catalog component IDs. A deterministic Harness **UI Validator** verifies every node against the catalog schema, rejects unknown components or raw HTML/script payloads, and falls back gracefully to plain text on validation failure.
3. **Event-Driven Streaming & Typed User Actions:** Stream validated UI patches over an interaction transport (**AG-UI** via SSE/WebSocket) to the native client renderer. When the user clicks a button or submits a form, the client sends a structured, typed action event back to the Agent.
4. **Sandboxed Escape Hatch (MCP Apps):** For bespoke interactive widgets (maps, specialized workbenches) that cannot be expressed in the standard catalog, embed an isolated `iframe` (**MCP App**) inside a declarative wrapper with strict CSP sandboxing.

---

## Diagram

![Declarative Generative UI — Agent emits declarative UI JSON validated against an Approved Component Catalog (blocking raw HTML/JS and XSS), streamed via AG-UI to a Native Client Renderer with optional sandboxed MCP App escape hatch](../../img/declarative-generative-ui.png)

---

## Participants

| Participant | Role |
|---|---|
| **Agent** | Emits structured declarative UI payloads describing *what* to render based on conversational context |
| **Approved Component Catalog** | Versioned registry of allowed native component types and strictly typed prop schemas |
| **UI Schema Validator (Harness)** | Rejects unknown components, disallowed props, or raw HTML/script payloads; triggers text fallback on error |
| **Interaction Transport (AG-UI)** | Streams incremental UI deltas, reasoning status, and typed user interaction events bidirectionally |
| **Native Client Renderer** | Maps validated JSON nodes to native design-system components (React, Flutter, SwiftUI, Compose) |

---

## Consequences

**Benefits:**
- ✅ Eliminates XSS and arbitrary code injection by never executing agent-generated HTML/JS
- ✅ Native look-and-feel and accessibility across web, iOS, Android, and desktop from one agent payload
- ✅ Pairs naturally with [Human-in-the-Loop (HITL)](human-in-the-loop.md) — agents render crisp, interactive approval cards instead of ambiguous text prompts

**Trade-offs:**
- ❌ Expressiveness is bounded by the approved component catalog (requires sandboxed MCP Apps for bespoke widgets)
- ❌ Requires versioning discipline between agent schemas and mobile/web client releases

---

## When to Avoid

- **Headless / batch / API-only agents** with no human-facing UI.
- **Simple Q&A chatbots** where plain Markdown already communicates the answer clearly.

---

## Implementation

Runnable implementation: [samples/python/operations/declarative_generative_ui.py](../../samples/python/operations/declarative_generative_ui.py)

```python
ALLOWED_CATALOG = {"Card": {"title", "body"}, "ApprovalForm": {"action_id", "amount", "reason"}}

def validate_ui_payload(spec: dict) -> tuple[bool, str]:
    ...
```

---

## Known Uses

- **Google A2UI (Apache 2.0)** — declarative JSON specification for safe, cross-platform native generative UIs (Web, Flutter, SwiftUI, Jetpack Compose).
- **AG-UI (CopilotKit)** — open event-driven runtime protocol streaming agent state, tool calls, and UI deltas between backends and frontends.
- **MCP Apps** — sandboxed `iframe` interactive UIs served directly by MCP servers, composable alongside A2UI.

---

## Related Patterns

- *enhances* [Human-in-the-Loop (HITL)](human-in-the-loop.md) — renders structured, unambiguous approval cards with explicit risk tiers and editable parameters.
- *complements* [Prompt Firewall](../integration/security/prompt-firewall.md) — adds structural schema validation on the UI egress boundary.
- *complements* [Tool Provider](../integration/context/tool-provider.md) — MCP servers can return `application/a2ui+json` or sandboxed MCP App payloads directly.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../FAILURE-MAP.md) (OWASP Agentic Top 10 2026):

| Failure Mode | How Declarative Generative UI mitigates it |
|---|---|
| **ASI09** Human-Agent Trust Exploitation | Structured, deterministic approval cards surface exact parameters and risk tiers clearly instead of persuasive prose |
| **ASI05** Unexpected Code Execution / Client XSS | Closed component catalog blocks raw HTML/JS execution in the client |
| **ASI10** Improper Error Handling & Info Disclosure | Schema validator strips disallowed fields and falls back cleanly to safe text |

---

## References

- Google (2025–2026). *A2UI — Agent-to-User Interface Specification (Apache 2.0).*
- CopilotKit (2025–2026). *AG-UI — Agent-User Interaction Protocol.*
- Model Context Protocol (2026). *MCP Apps Specification.*
- OWASP (2026). *OWASP Top 10 for Agentic Applications (ASI05, ASI09, ASI10).*
