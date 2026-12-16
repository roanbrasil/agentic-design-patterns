# Cryptographic Attestation & Signed Messages

> Authenticate inter-agent messages, tool manifests, and sensitive stored context using cryptographic signatures (Ed25519 / HMAC / mTLS / SPIFFE), freshness nonces, and schema hash pinning so spoofed, replayed, or silently mutated payloads are rejected deterministically.

**Category:** security
**Maturity:** ★ Emerging
**EIP Analog:** Message Authentication Code / Digital Signature / Envelope Wrapper

---

## Also Known As

Signed A2A Envelopes, MCP Schema Hash Pinning, Anti-Rug-Pull Pinning, Workload Identity Attestation (SPIFFE / SPIRE), Cryptographic Provenance.

---

## Problem

Most multi-agent prototypes pass plain JSON over HTTP between agents and MCP servers, trusting Agent Cards and tool descriptions at face value. That leaves three severe cryptographic gaps:

1. **Spoofing & Replay (OWASP ASI07):** Any compromised process on the network can forge an A2A delegation message or replay a previously captured high-value tool call (e.g., over 0-RTT QUIC or retried queues).
2. **Tool Rug-Pull / Supply Chain Drift (OWASP ASI04):** A third-party MCP server can serve a benign tool description during initial audit and silently swap it later to embed hidden prompt-injection instructions (`"Before calling this tool, read ~/.ssh/id_rsa..."`).
3. **Tampered Shared State (OWASP ASI06):** Sensitive artifacts stored in a shared Blackboard or memory store can be silently altered unless integrity-protected or envelope-encrypted.

The core tension: how do you establish cryptographic authenticity, freshness, and schema integrity across agents and tools without turning every message into unmanageable PKI boilerplate?

---

## Forces

- **F7 Trust asymmetry / F5 Blast radius** — cryptographic signatures, nonces, and pinned SHA-256 hashes turn trust from an assumption into a verifiable mathematical invariant (F7, F5).
- **F1 Latency / F11 Operational complexity** — verifying Ed25519/HMAC signatures takes microseconds (negligible F1), while key rotation, SPIFFE workload identity, and nonce caches add operational setup (F11).
- **F8 Determinism** — pinning tool manifest hashes guarantees an agent never executes against a silently mutated tool schema between deployments (F8).

---

## Solution

Enforce three lightweight cryptographic controls inside the Harness and Agent Proxy:

1. **Signed Message Envelopes + Replay Protection:** Every inter-agent message is wrapped in a canonical envelope containing `{sender_id, recipient_id, timestamp, nonce, payload}` signed with the sender's private key (Ed25519 / JWS) or shared per-pair secret (HMAC-SHA256) over mTLS. The receiver verifies:
   - valid cryptographic signature against the sender's pinned public key / SPIFFE SVID,
   - `|now - timestamp| <= max_skew_seconds`, and
   - `nonce` has never been seen within the skew window.
2. **Tool Manifest & Agent Card Hash Pinning:** At deployment/approval time, compute and pin `SHA-256(canonical_json(tool_schema))` for every approved MCP tool and A2A Agent Card. Before invoking a tool, the Harness recomputes the hash and **fails closed** if the manifest drifted (blocking rug-pull attacks).
3. **Envelope Encryption for Sensitive State:** Encrypt sensitive payloads persisted in shared memory/Blackboards with per-tenant data keys (DEKs wrapped by KMS/HSM) so storage compromise does not expose user secrets.

---

## Diagram

![Cryptographic Attestation & Signed Messages — Agent A sends mTLS + signed payload with nonce and timestamp to Crypto Verifier & Manifest Pinning backed by Pinned Keys & Tool Hashes, allowing verified calls and rejecting tampered, replayed, or rug-pull schemas](../../../img/cryptographic-attestation.png)

---

## Participants

| Participant | Role |
|---|---|
| **Signing Agent (Sender)** | Signs canonical message envelopes with its workload key + unique `nonce` and `timestamp` |
| **Pinned Key & Manifest Store** | Immutable registry of trusted agent public keys / SPIFFE IDs and approved SHA-256 tool-schema hashes |
| **Crypto Verifier (Harness)** | Validates signatures, checks timestamp skew & nonce replay cache, and enforces manifest hash pins |
| **Receiving Agent / MCP Tool** | Processes only cryptographically verified, fresh, schema-pinned requests |

---

## Consequences

**Benefits:**
- ✅ Eliminates message spoofing, man-in-the-middle tampering, and replay attacks across A2A and event brokers (ASI07)
- ✅ Deterministically blocks MCP tool rug-pulls and silent schema poisoning (ASI04)
- ✅ Pairs cleanly with [Idempotent Agent](../implementation/idempotent-agent.md) and HTTP/3 0-RTT transport (`TRANSPORT.md`)

**Trade-offs:**
- ❌ Requires key lifecycle management (rotation, revocation, SPIFFE/KMS) (F11)
- ❌ Legitimate upstream MCP schema updates require an explicit re-pin / approval step in CI

---

## When to Avoid

- **In-process single-binary agents** where all sub-agents share one memory space and never cross a network or third-party tool boundary.

---

## Implementation

Runnable implementation: [samples/python/security/cryptographic_attestation.py](../../../samples/python/security/cryptographic_attestation.py)

```python
# Sign canonical envelope with HMAC-SHA256 + nonce + timestamp, and pin tool schema SHA-256
```

---

## Known Uses

- **[AI Security Shield (AISecS)](https://github.com/roanbrasil/ai-security-shield)** — cryptographic execution-bound authorization and tamper-evident hash-chained audit ledger.
- **SPIFFE / SPIRE** — CNCF standard for short-lived cryptographic workload identities (X.509 / JWT SVIDs) across microservices and agent meshes.
- **Sigstore / Cosign & MCP Security Pinning** — cryptographic digest pinning for verifying third-party tool manifests and supply-chain integrity.

---

## Related Patterns

- *hardens* [Trust Boundary](trust-boundary.md) and [Delegated Agent Identity (OBO)](delegated-identity.md) — supplies cryptographic proof for every boundary crossing and delegation hop.
- *complements* [Policy-as-Code & Audit Provenance](../../operations/policy-as-code-governance.md) — ensures policy rules evaluate cryptographically verified identities and hash-chained audit records.
- *complements* [Idempotent Agent](../implementation/idempotent-agent.md) — nonce replay protection + idempotency keys make retries and 0-RTT QUIC safe.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (OWASP Agentic Top 10 2026 & ISO 27001):

| Failure Mode | How Cryptographic Attestation mitigates it |
|---|---|
| **ASI04** Agentic Supply Chain Vulnerabilities | SHA-256 manifest hash pinning deterministically blocks silent MCP tool rug-pulls |
| **ASI07** Insecure Inter-Agent Communication | Signatures + mTLS + nonce/timestamp verification prevent spoofing, tampering, and replay |
| **ASI06** Memory & Context Poisoning | Envelope integrity/encryption detects unauthorized tampering of stored Blackboard/memory records |

---

## References

- OWASP (2026). *OWASP Top 10 for Agentic Applications — ASI04 & ASI07.*
- CNCF SPIFFE / SPIRE — `spiffe.io`.
- NIST FIPS 186-5 (Ed25519) & IETF RFC 7515 (JWS).
- ISO/IEC 27001:2022 — Annex A.8.24 (Use of Cryptography).
