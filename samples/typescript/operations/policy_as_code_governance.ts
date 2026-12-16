/**
 * Policy-as-Code & Audit Provenance Pattern.
 *
 * Evaluates deterministic policy rules against proposed agent actions and
 * appends every decision to a tamper-evident SHA-256 hash-chained audit log.
 */

import { createHash } from "node:crypto";

export interface PolicyInput {
  actorId: string;
  action: string;
  resource: string;
  environment: "dev" | "staging" | "prod";
}

export interface PolicyRule {
  id: string;
  effect: "allow" | "deny";
  matches: (input: PolicyInput) => boolean;
  reason: string;
}

export interface AuditEntry {
  index: number;
  timestampMs: number;
  input: PolicyInput;
  decision: "allow" | "deny";
  matchedRuleId: string;
  prevHash: string;
  hash: string;
}

function hashAuditEntry(payload: Omit<AuditEntry, "hash">): string {
  return createHash("sha256").update(JSON.stringify(payload)).digest("hex");
}

export class PolicyGovernanceEngine {
  private readonly log: AuditEntry[] = [];

  constructor(private readonly rules: PolicyRule[]) {}

  evaluate(input: PolicyInput, nowMs: number = Date.now()): AuditEntry {
    // Deny-overrides: any matching deny rule wins immediately.
    const denyMatch = this.rules.find((r) => r.effect === "deny" && r.matches(input));
    const allowMatch = this.rules.find((r) => r.effect === "allow" && r.matches(input));

    const decision: "allow" | "deny" = denyMatch
      ? "deny"
      : allowMatch
        ? "allow"
        : "deny";
    const matchedRuleId = denyMatch?.id ?? allowMatch?.id ?? "default-deny";

    const prevHash = this.log.length > 0 ? this.log[this.log.length - 1].hash : "GENESIS";
    const unsigned: Omit<AuditEntry, "hash"> = {
      index: this.log.length,
      timestampMs: nowMs,
      input,
      decision,
      matchedRuleId,
      prevHash,
    };

    const entry: AuditEntry = { ...unsigned, hash: hashAuditEntry(unsigned) };
    this.log.push(entry);
    return entry;
  }

  getAuditLog(): AuditEntry[] {
    return this.log.map((e) => ({ ...e, input: { ...e.input } }));
  }

  verifyAuditChain(entries: AuditEntry[] = this.log): boolean {
    let expectedPrev = "GENESIS";
    for (let i = 0; i < entries.length; i++) {
      const entry = entries[i];
      if (entry.index !== i || entry.prevHash !== expectedPrev) {
        return false;
      }
      const { hash, ...unsigned } = entry;
      if (hashAuditEntry(unsigned) !== hash) {
        return false;
      }
      expectedPrev = hash;
    }
    return true;
  }
}
