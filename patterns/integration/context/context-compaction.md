# Context Compaction & Handoff Filter

> Prune, summarize, sanitize, and provenance-tag conversation history and verbose tool outputs before feeding the next turn or handing off to a specialist agent — eliminating context pollution and bounding token cost.

**Category:** context
**Maturity:** ★★ Established
**EIP Analog:** Content Filter / Message Translator

---

## Also Known As

Handoff Filter (OpenAI Agents SDK), Context Pruning, Context Summarization, Session State Projection (Google ADK), Working-Memory Compaction.

---

## Problem

As an agent runs across 10+ turns or delegates to specialist sub-agents, raw tool outputs (50KB JSON payloads, stack traces, HTML dumps, failed retries) accumulate in the message history. Dumping that entire raw transcript into every subsequent LLM call or downstream agent causes four immediate failures: (1) quadratic token cost growth, (2) "lost-in-the-middle" attention degradation, (3) **context pollution (F13)** where earlier errors bias later reasoning, and (4) **Memory & Context Poisoning (OWASP ASI06)** when untrusted external tool data leaks unlabelled into a privileged specialist's instructions.

The core tension: how do you preserve the essential facts a downstream turn or specialist agent needs while discarding noise, bounding tokens, and isolating untrusted content?

---

## Forces

- **F13 Context pollution vs. F4 Answer quality** — aggressively pruning raw tool traces keeps attention sharp and stops error fixation (F13), while over-pruning drops critical constraints or nuance needed for correctness (F4).
- **F3 Token cost / F1 Latency** — compacting history keeps prompts small and fast across long-horizon runs (F3, F1).
- **F7 Trust asymmetry (OWASP ASI06)** — separating trusted system/user state from untrusted external tool output via explicit provenance tags prevents indirect prompt injection from surviving across handoffs (F7).

---

## Solution

Insert a **Compaction & Handoff Filter** in the Harness at two boundaries: (a) whenever working context exceeds a token threshold between turns, and (b) on every agent-to-agent handoff:

1. **Archive Full Trace:** Persist the raw, unedited transcript and tool payloads to an external trace/memory store for debugging and auditability — nothing is permanently lost.
2. **Prune & Summarize:** Keep the most recent $N$ turns verbatim, collapse older turns into a structured summary (decisions made, facts verified, open questions), and strip verbose raw tool blobs down to compact structured summaries.
3. **Strip Secrets & Noise:** Remove intermediate failed retries, raw stack traces, and credentials/PII before handing off.
4. **Tag Provenance & Trust Tier:** Wrap every retained item with explicit metadata (`source`, `trust_tier: trusted | untrusted`) so receiving agents never confuse external data with authoritative instructions.

---

## Diagram

![Context Compaction & Handoff Filter — Raw History & Tool Outputs pass through a 3-step Compaction & Handoff Filter (prune/summarize, strip noise/secrets, tag provenance) producing compact trusted context for the next turn or specialist agent while archiving the full trace](../../../img/context-compaction.png)

---

## Participants

| Participant | Role |
|---|---|
| **Raw History / Trace** | Unfiltered sequence of user messages, reasoning, and verbose tool payloads |
| **Compaction & Handoff Filter** | Harness pipeline that prunes, summarizes, strips noise/secrets, and attaches provenance tags |
| **External Trace Store** | Durable archive of the complete uncompacted history for observability and replay |
| **Receiving Turn / Specialist Agent** | Receives a compact, clean, provenance-tagged working context |

---

## Consequences

**Benefits:**
- ✅ Prevents context window overflow and quadratic token cost growth on long-running sessions
- ✅ Dramatically improves specialist agent accuracy by removing irrelevant parent-agent clutter
- ✅ Mitigates indirect prompt injection and memory poisoning across multi-agent handoffs

**Trade-offs:**
- ❌ Lossy summarization can occasionally drop subtle edge-case details if compaction rules are too aggressive
- ❌ LLM-based summarization adds a small extra call when the compaction threshold triggers (mitigated by deterministic rule-based pruning first)

---

## When to Avoid

- **Short 1–3 turn interactions** with tiny tool outputs where the entire history easily fits under 2k tokens.

---

## Implementation

Runnable implementation: [samples/python/context/context_compaction.py](../../../samples/python/context/context_compaction.py)

```python
def compact_for_handoff(
    messages: list[dict],
    keep_recent: int = 4,
    strip_tools: bool = True,
    max_chars_per_msg: int = 300,
) -> dict:
    ...
```

---

## Known Uses

- **OpenAI Agents SDK (`handoff_filters`)** — built-in `remove_all_tools` and custom handoff filters that project clean history to receiving agents.
- **Google ADK (`session.state`)** — passes compact, schema-validated state variables between agents instead of raw chat dumps.
- **Claude Code / Coding Agents** — automatic `/compact` conversation compaction summarizing long tool-heavy sessions into a clean working state.

---

## Related Patterns

- *complements* [Context Injection](context-injection.md) — Context Injection brings *new* external data in; Context Compaction prunes and sanitizes *accumulated* history.
- *used-by* [Peer-to-Peer Delegation](../coordination/peer-to-peer-delegation.md) and [Supervised Delegation](../coordination/supervised-delegation.md) — filters context cleanly across agent handoffs.
- *complements* [Prompt Firewall](../security/prompt-firewall.md) — scans untrusted tool outputs before they are compacted into long-lived memory.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (MAST + OWASP Agentic Top 10 2026):

| Failure Mode | How Context Compaction & Handoff Filter mitigates it |
|---|---|
| **FM-1.4** Loss of conversation history / context | Structured summarization preserves key decisions and constraints instead of silently truncating oldest tokens |
| **FM-2.3** Task derailment | Stripping noisy tool dumps and failed retries prevents later turns from fixating on dead ends |
| **ASI06** Memory & Context Poisoning | Provenance tagging and trust-tier separation isolate untrusted external tool outputs from system instructions |

---

## References

- OpenAI (2025). *OpenAI Agents SDK — Handoffs & Input Filters.*
- Google (2025). *Agent Development Kit (ADK) — Sessions & State Management.*
- OWASP (2026). *OWASP Top 10 for Agentic Applications — ASI06: Memory & Context Poisoning.*
