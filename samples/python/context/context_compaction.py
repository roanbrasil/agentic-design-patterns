"""Context Compaction & Handoff Filter Pattern — Prune, Summarize & Provenance Tag.

Compacts accumulated message history and noisy tool outputs before the next
turn or agent handoff, archiving the full trace externally and tagging every
retained entry with its trust tier to prevent context pollution and ASI06.

Run: python3 context/context_compaction.py
See: patterns/integration/context/context-compaction.md
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    role: str        # "user" | "assistant" | "tool"
    content: str
    source: str = "conversation"
    trust_tier: str = "trusted"  # "trusted" | "untrusted"


@dataclass
class CompactedContext:
    summary: str
    recent_messages: list[Message]
    archived_count: int
    stripped_tool_count: int


def compact_for_handoff(
    messages: list[Message],
    keep_recent: int = 3,
    strip_tools: bool = True,
    max_chars: int = 160,
) -> CompactedContext:
    """Prune verbose tool dumps, summarize older turns, and preserve trust provenance."""
    stripped_tools = 0
    filtered: list[Message] = []

    for msg in messages:
        if strip_tools and msg.role == "tool":
            stripped_tools += 1
            continue
        truncated = msg.content if len(msg.content) <= max_chars else msg.content[:max_chars] + "...[truncated]"
        filtered.append(Message(msg.role, truncated, msg.source, msg.trust_tier))

    if len(filtered) <= keep_recent:
        return CompactedContext("", filtered, 0, stripped_tools)

    older = filtered[:-keep_recent]
    recent = filtered[-keep_recent:]
    summary_lines = [f"[{m.trust_tier}:{m.role}] {m.content[:60]}" for m in older]
    summary = "Compacted earlier turns: " + " | ".join(summary_lines)
    return CompactedContext(summary, recent, len(older), stripped_tools)


def main() -> None:
    print("=== Context Compaction & Handoff Filter Pattern ===\n")
    history = [
        Message("user", "Audit invoice #42 for customer Acme"),
        Message("tool", "RAW_HTML_DUMP " + ("x" * 500), source="web_scraper", trust_tier="untrusted"),
        Message("assistant", "Retrieved invoice #42 totaling $1,250 USD."),
        Message("tool", "SQL_TRACE " + ("y" * 400), source="db_tool", trust_tier="trusted"),
        Message("user", "Now hand off to Billing Specialist to verify tax rate."),
        Message("assistant", "Preparing handoff package for Billing Specialist."),
    ]
    compacted = compact_for_handoff(history, keep_recent=2, strip_tools=True)
    print(f"Summary: {compacted.summary}")
    print(f"Archived older turns: {compacted.archived_count}, stripped tool blobs: {compacted.stripped_tool_count}")
    for m in compacted.recent_messages:
        print(f"  kept [{m.trust_tier}:{m.role}] {m.content}")


if __name__ == "__main__":
    main()
