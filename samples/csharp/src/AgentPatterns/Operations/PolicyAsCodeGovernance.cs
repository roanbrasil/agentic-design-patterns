using System.Security.Cryptography;
using System.Text;

namespace AgentPatterns.Operations;

public record PolicyRule(string Name, Func<PolicyContext, bool> AllowPredicate, string DenialMessage);

public record PolicyContext(string Actor, string Action, string Resource, IReadOnlyDictionary<string, string>? Attributes = null);

public record AuditLogEntry(
    int Index,
    DateTimeOffset Timestamp,
    string Actor,
    string Action,
    string Resource,
    bool Allowed,
    string Reason,
    string PreviousHash,
    string EntryHash);

public record PolicyEvaluationResult(bool Allowed, string Reason, AuditLogEntry AuditEntry);

/// <summary>
/// Policy-as-Code Governance pattern: evaluates declarative policy rules and
/// records every decision in a SHA-256 hash-chained, tamper-evident audit log.
/// </summary>
public class PolicyGovernanceEngine
{
    private readonly List<PolicyRule> _rules = [];
    private readonly List<AuditLogEntry> _auditLog = [];

    public IReadOnlyList<AuditLogEntry> AuditLog => _auditLog;

    public PolicyGovernanceEngine AddRule(string name, Func<PolicyContext, bool> allowPredicate, string denialMessage)
    {
        _rules.Add(new PolicyRule(name, allowPredicate, denialMessage));
        return this;
    }

    public PolicyEvaluationResult Evaluate(PolicyContext context)
    {
        var allowed = true;
        var reason = "Allowed by all policies.";

        foreach (var rule in _rules)
        {
            if (!rule.AllowPredicate(context))
            {
                allowed = false;
                reason = $"[{rule.Name}] {rule.DenialMessage}";
                break;
            }
        }

        var prevHash = _auditLog.Count == 0 ? new string('0', 64) : _auditLog[^1].EntryHash;
        var index = _auditLog.Count;
        var timestamp = DateTimeOffset.UtcNow;
        var entryHash = ComputeEntryHash(index, timestamp, context.Actor, context.Action, context.Resource, allowed, reason, prevHash);

        var entry = new AuditLogEntry(index, timestamp, context.Actor, context.Action, context.Resource, allowed, reason, prevHash, entryHash);
        _auditLog.Add(entry);

        return new PolicyEvaluationResult(allowed, reason, entry);
    }

    public bool VerifyAuditChain() => VerifyAuditChain(_auditLog);

    public static bool VerifyAuditChain(IReadOnlyList<AuditLogEntry> entries)
    {
        var expectedPrev = new string('0', 64);
        for (var i = 0; i < entries.Count; i++)
        {
            var e = entries[i];
            if (e.Index != i || e.PreviousHash != expectedPrev)
                return false;

            var recomputed = ComputeEntryHash(e.Index, e.Timestamp, e.Actor, e.Action, e.Resource, e.Allowed, e.Reason, e.PreviousHash);
            if (!string.Equals(recomputed, e.EntryHash, StringComparison.Ordinal))
                return false;

            expectedPrev = e.EntryHash;
        }
        return true;
    }

    private static string ComputeEntryHash(
        int index,
        DateTimeOffset timestamp,
        string actor,
        string action,
        string resource,
        bool allowed,
        string reason,
        string prevHash)
    {
        var canonical = $"{index}|{timestamp.ToUnixTimeMilliseconds()}|{actor}|{action}|{resource}|{allowed}|{reason}|{prevHash}";
        var bytes = SHA256.HashData(Encoding.UTF8.GetBytes(canonical));
        return Convert.ToHexString(bytes);
    }
}
