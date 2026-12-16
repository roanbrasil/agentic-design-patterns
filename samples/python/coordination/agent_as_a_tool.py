"""Agent-as-a-Tool Pattern — Encapsulated Specialist Sub-Agents without Control Transfer.

Wraps specialist agents behind a standard synchronous tool contract so a
Primary Agent invokes them in isolated contexts and retains full ownership of
the user conversation (contrasting with Handoff / Peer-to-Peer Delegation).

Run: python3 coordination/agent_as_a_tool.py
See: patterns/integration/coordination/agent-as-a-tool.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class AgentTool:
    name: str
    description: str
    specialist_fn: Callable[[dict[str, Any]], str]

    def invoke(self, args: dict[str, Any]) -> dict[str, Any]:
        # Specialist runs in an isolated context (only explicit args, no parent history)
        result = self.specialist_fn(dict(args))
        return {"tool": self.name, "output": result}


class PrimaryAgent:
    """Retains conversation control while calling specialist agents as synchronous tools."""

    def __init__(self, tools: list[AgentTool]) -> None:
        self.tools = {t.name: t for t in tools}
        self.conversation_owner = "primary_agent"

    def handle_request(self, text: str, sql: str) -> dict[str, Any]:
        translation = self.tools["translate_agent"].invoke({"text": text, "target_lang": "pt-BR"})
        audit = self.tools["sql_audit_agent"].invoke({"query": sql})
        return {
            "owner": self.conversation_owner,
            "translated": translation["output"],
            "sql_audit": audit["output"],
        }


def main() -> None:
    print("=== Agent-as-a-Tool Pattern ===\n")

    translate_tool = AgentTool(
        name="translate_agent",
        description="Translates short text into target language",
        specialist_fn=lambda args: f"[{args['target_lang']}] {args['text']}",
    )
    sql_audit_tool = AgentTool(
        name="sql_audit_agent",
        description="Checks SQL query for unsafe write statements",
        specialist_fn=lambda args: "UNSAFE" if "DROP" in args["query"].upper() else "SAFE_READ_ONLY",
    )

    primary = PrimaryAgent([translate_tool, sql_audit_tool])
    response = primary.handle_request("Invoice approved", "SELECT id, amount FROM invoices LIMIT 10")
    print("Primary agent response (control retained):", response)


if __name__ == "__main__":
    main()
