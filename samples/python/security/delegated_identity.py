"""Delegated Agent Identity (On-Behalf-Of) Pattern — Anti-Confused-Deputy Gate.

Propagates an attenuated delegation token (User -> Agent A -> Agent B) across
multi-agent hops so every downstream MCP tool enforces the strict intersection
of scopes: effective = User ∩ Agent A ∩ Agent B.

Run: python3 security/delegated_identity.py
See: patterns/integration/security/delegated-identity.md
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DelegatedToken:
    """Immutable, monotonically attenuated On-Behalf-Of capability token."""

    subject: str             # End-user principal (sub)
    chain: tuple[str, ...]   # Ordered agent delegation hops (act)
    scopes: frozenset[str]   # Effective scopes (strict intersection)

    def delegate(self, next_agent: str, agent_max_scopes: set[str]) -> DelegatedToken:
        """Mint a narrower token for the next agent hop (can never escalate)."""
        return DelegatedToken(
            subject=self.subject,
            chain=self.chain + (next_agent,),
            scopes=self.scopes & frozenset(agent_max_scopes),
        )


class ToolAuthorizationError(PermissionError):
    """Raised when a delegated token lacks the required scope for a tool call."""


class MCPToolGate:
    """Verifies delegated identity chain and enforces strict scope intersection."""

    def __init__(self, required_scopes: dict[str, str]) -> None:
        self.required_scopes = required_scopes
        self.audit_entries: list[dict] = []

    def authorize_and_run(self, token: DelegatedToken, tool_name: str, fn) -> str:
        needed = self.required_scopes.get(tool_name)
        if needed is None or needed not in token.scopes:
            self.audit_entries.append(
                {"sub": token.subject, "chain": token.chain, "tool": tool_name, "allowed": False}
            )
            raise ToolAuthorizationError(
                f"Denied {tool_name!r}: requires {needed!r}, effective scopes={sorted(token.scopes)}"
            )
        self.audit_entries.append(
            {"sub": token.subject, "chain": token.chain, "tool": tool_name, "allowed": True}
        )
        return fn()


def main() -> None:
    print("=== Delegated Agent Identity (On-Behalf-Of) Pattern ===\n")

    # End-user Alice only has read:orders and refund:small
    user_token = DelegatedToken(
        subject="user:alice",
        chain=(),
        scopes=frozenset({"read:orders", "refund:small"}),
    )

    # Orchestrator has broad read/refund scopes; Billing Agent even has admin:delete_account
    hop1 = user_token.delegate("agent:orchestrator", {"read:orders", "refund:small", "refund:large"})
    hop2 = hop1.delegate("agent:billing", {"read:orders", "refund:small", "admin:delete_account"})

    print(f"Delegation chain: {hop2.subject} -> {' -> '.join(hop2.chain)}")
    print(f"Effective scopes: {sorted(hop2.scopes)}\n")

    gate = MCPToolGate({"get_order": "read:orders", "delete_account": "admin:delete_account"})
    print("Allowed call:", gate.authorize_and_run(hop2, "get_order", lambda: "order#42:paid"))

    try:
        gate.authorize_and_run(hop2, "delete_account", lambda: "DELETED")
    except ToolAuthorizationError as err:
        print("Blocked Confused Deputy:", err)


if __name__ == "__main__":
    main()
