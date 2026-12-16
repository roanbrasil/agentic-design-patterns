package com.agents.patterns.operations;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.function.Predicate;

/**
 * Pattern: Policy-as-Code Governance
 * Evaluates agent actions against declarative deny/allow policy rules and
 * records every governance decision in a tamper-evident SHA-256 hash-chained
 * audit log.
 */
public class PolicyAsCodeGovernance {

    public record ActionContext(String actor, String action, String resource) {}

    public record PolicyRule(String name, boolean denyOnMatch, Predicate<ActionContext> matcher) {}

    public record AuditEntry(
            int sequence,
            Instant timestamp,
            String actor,
            String action,
            String resource,
            boolean allowed,
            String matchedRule,
            String previousHash,
            String entryHash) {}

    private final List<PolicyRule> rules = new ArrayList<>();
    private final List<AuditEntry> auditLog = new ArrayList<>();

    public void addRule(PolicyRule rule) {
        rules.add(rule);
    }

    public AuditEntry evaluate(ActionContext ctx, Instant timestamp) {
        boolean allowed = true;
        String matchedRule = "default-allow";

        for (PolicyRule rule : rules) {
            if (rule.matcher().test(ctx)) {
                allowed = !rule.denyOnMatch();
                matchedRule = rule.name();
                if (!allowed) {
                    break;
                }
            }
        }

        String prevHash = auditLog.isEmpty() ? "GENESIS" : auditLog.get(auditLog.size() - 1).entryHash();
        int seq = auditLog.size() + 1;
        String entryHash = computeHash(seq, timestamp, ctx.actor(), ctx.action(), ctx.resource(),
                allowed, matchedRule, prevHash);

        AuditEntry entry = new AuditEntry(
                seq, timestamp, ctx.actor(), ctx.action(), ctx.resource(),
                allowed, matchedRule, prevHash, entryHash);
        auditLog.add(entry);
        return entry;
    }

    public List<AuditEntry> getAuditLog() {
        return List.copyOf(auditLog);
    }

    /**
     * Verifies the cryptographic hash chain across all audit entries.
     */
    public static boolean verifyAuditChain(List<AuditEntry> entries) {
        String expectedPrev = "GENESIS";
        for (AuditEntry entry : entries) {
            if (!expectedPrev.equals(entry.previousHash())) {
                return false;
            }
            String recomputed = computeHash(
                    entry.sequence(), entry.timestamp(), entry.actor(), entry.action(),
                    entry.resource(), entry.allowed(), entry.matchedRule(), entry.previousHash());
            if (!recomputed.equals(entry.entryHash())) {
                return false;
            }
            expectedPrev = entry.entryHash();
        }
        return true;
    }

    private static String computeHash(
            int seq, Instant ts, String actor, String action, String resource,
            boolean allowed, String rule, String prevHash) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            String payload = seq + "|" + ts.toEpochMilli() + "|" + actor + "|" + action
                    + "|" + resource + "|" + allowed + "|" + rule + "|" + prevHash;
            return HexFormat.of().formatHex(md.digest(payload.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 unavailable", e);
        }
    }
}
