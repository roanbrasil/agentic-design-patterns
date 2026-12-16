# Delegated Agent Identity (On-Behalf-Of)

> Propagate an explicit, attenuated delegation chain combining end-user identity and every intermediate agent's identity across A2A and MCP hops so downstream tools enforce the *intersection* of permissions and prevent Confused Deputy attacks.

**Category:** security
**Maturity:** ★ Emerging
**EIP Analog:** Security Token Service / OAuth 2.0 Token Exchange (RFC 8693)

---

## Also Known As

On-Behalf-Of (OBO) Delegation, Attenuated Capability Token, Agent Delegation Chain, Anti-Confused-Deputy Pattern, Scoped Act-As Token.

---

## Problem

In multi-agent systems, teams commonly give specialist agents (e.g., a Billing Agent or SQL Agent) a static, high-privilege service account so they can call MCP tools and internal APIs. When an ordinary user (Alice, read-only) asks Agent A, which delegates to Agent B (running with an admin service account), Agent B happily executes destructive or cross-tenant actions on Alice's behalf — the classic **Confused Deputy** vulnerability, dramatically amplified by prompt injection.

The core tension: how do you let agents act autonomously across multiple hops without either (a) sharing over-privileged service accounts or (b) breaking multi-agent delegation entirely?

---

## Forces

- **F5 Blast radius / F7 Trust asymmetry** — computing effective permissions as the strict intersection (`User ∩ Agent A ∩ Agent B`) prevents privilege escalation even if an intermediate agent is prompt-injected (F5, F7).
- **F6 Observability** — carrying the full signed delegation chain (`alice -> orchestrator -> billing_agent`) makes audit logs show *who initiated* and *which agents participated* in every tool call (F6).
- **F11 Operational complexity / F1 Latency** — OAuth 2.0 Token Exchange (RFC 8693) or signed attenuated JWTs add token-minting hops and IAM setup compared to a static API key (F11, F1).

---

## Solution

Never authorize a downstream tool call using only the calling agent's static credentials. Instead, propagate a **Delegated Identity Token** across every hop:

1. **End-User Authentication:** The user authenticates with their own scoped identity (e.g., `sub=alice`, `scopes={read:orders, refund:<=500}`).
2. **Attenuated Token Exchange (RFC 8693 / OBO):** Whenever Agent A delegates a subtask to Agent B, it requests (or mints via STS) a short-lived delegated token whose scopes are **monotonically attenuated** — they can only *shrink*, never expand:
   $$\text{effective\_scopes} = \text{scopes}(\text{User}) \cap \text{scopes}(\text{Agent}_1) \cap \dots \cap \text{scopes}(\text{Agent}_k)$$
3. **Chain Verification at Tool / MCP Boundary:** The downstream MCP server or API verifies the token signature, expiration, and delegation chain, and authorizes the requested action strictly against `effective_scopes`.
4. **Full Provenance Logging:** Both `sub` (the human principal) and `act` (the ordered agent delegation chain) are recorded in the audit log.

---

## Diagram

![Delegated Agent Identity (OBO) — User JWT attenuated through Agent A and Agent B into an MCP Tool Policy Gate enforcing the strict intersection of scopes to block Confused Deputy attacks](../../../img/delegated-identity.png)

---

## Participants

| Participant | Role |
|---|---|
| **Human Principal (User)** | Root identity (`sub`) whose permissions define the upper bound of any delegated action |
| **Delegating Agent(s)** | Intermediate agents (`act` chain) that attenuate scopes before invoking downstream agents or tools |
| **Security Token Service (STS)** | Exchanges incoming tokens for short-lived, scope-attenuated OBO tokens (RFC 8693) |
| **MCP Tool / Resource Gate** | Verifies the delegation chain and enforces `required_scope ∈ effective_scopes` |

---

## Consequences

**Benefits:**
- ✅ Eliminates the Confused Deputy vulnerability across arbitrary multi-agent delegation depth
- ✅ Bounds prompt-injection blast radius to the exact scopes of the initiating user *and* the narrowest agent in the chain
- ✅ Provides cryptographic `sub` + `act` provenance for enterprise audits

**Trade-offs:**
- ❌ Requires identity infrastructure supporting token exchange (RFC 8693) or signed capability tokens (Macaroons / Biscuits) (F11)
- ❌ Background / autonomous cron agents without a live human user still require explicit service principals with narrow, time-bounded scopes
- ❌ Token expiration must be carefully tuned for long-running async workflows ([Checkpoint & Resume](../resilience/checkpoint-resume.md))

---

## When to Avoid

- **Single-user local CLI agents** running exclusively under the developer's own OS user permissions with no multi-tenant boundary.

---

## Implementation

Runnable implementation: [samples/python/security/delegated_identity.py](../../../samples/python/security/delegated_identity.py)

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class DelegatedToken:
    subject: str                    # End-user ID
    chain: tuple[str, ...]          # Ordered agent hops
    scopes: frozenset[str]          # Monotonically attenuated scopes

    def delegate(self, next_agent: str, agent_max_scopes: set[str]) -> "DelegatedToken":
        return DelegatedToken(
            subject=self.subject,
            chain=self.chain + (next_agent,),
            scopes=self.scopes & frozenset(agent_max_scopes),  # Strictly attenuated intersection
        )
```

---

## Known Uses

- **[AI Security Shield (AISecS)](https://github.com/roanbrasil/ai-security-shield)** — execution-bound agent authorization binding end-user identity and runtime scopes across tool invocations.
- **OAuth 2.0 Token Exchange (RFC 8693)** — standard `sub` + `act` claim structure used for On-Behalf-Of delegation in Entra ID, Okta, Auth0, and Keycloak.
- **MCP Authorization Specification (2025)** — OAuth 2.1 scoped authorization for MCP servers.
- **Google A2A + Enterprise IAM** — propagating end-user identity across horizontal agent handoffs instead of shared service accounts.
- **AP2 (Agent Payments Protocol)** — binds delegated payment credentials and spending limits to cryptographic user intent.

---

## Related Patterns

- *complements* [Least-Privilege Tool Scope](least-privilege-tool-scope.md) — Tool Scope defines each agent's static ceiling; Delegated Identity intersects it with the live user's scopes.
- *complements* [Trust Boundary](trust-boundary.md) — enforces cryptographic identity verification at every boundary crossing.
- *feeds* [Policy-as-Code & Audit Provenance](../../operations/policy-as-code-governance.md) — supplies verified `sub` + `act` identity to policy rules and immutable audit logs.
- *used-by* [Peer-to-Peer Delegation](../coordination/peer-to-peer-delegation.md) and [Supervised Delegation](../coordination/supervised-delegation.md).

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (Security & OWASP Agentic Top 10):

| Failure Mode | How Delegated Agent Identity mitigates it |
|---|---|
| Confused Deputy / Privilege Escalation (OWASP ASI03) | Monotonic scope attenuation guarantees no hop can ever exceed the initiating user's permissions |
| A2A + MCP Protocol Relay Abuse (arXiv:2505.03864) | Cryptographic delegation chain exposes every intermediate agent hop to the receiving MCP server |
| Cross-Tenant Data Exfiltration | User/tenant claims stay bound to the token across all downstream agent hops |

---

## References

- Jones, M. et al. (2020). *OAuth 2.0 Token Exchange.* IETF RFC 8693.
- OWASP (2025). *Agentic AI Threats & Mitigations — Identity & Privilege Abuse (ASI03).*
- *From Glue-Code to Protocols: A Critical Analysis of A2A and MCP Security.* arXiv:2505.03864.
