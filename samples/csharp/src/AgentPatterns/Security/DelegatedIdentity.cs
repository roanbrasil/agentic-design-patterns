namespace AgentPatterns.Security;

public record DelegatedToken(
    string PrincipalId,
    string ActingAgentId,
    IReadOnlySet<string> Scopes,
    DateTimeOffset ExpiresAt,
    IReadOnlyList<string> DelegationChain)
{
    public bool IsExpired(DateTimeOffset? now = null) => (now ?? DateTimeOffset.UtcNow) >= ExpiresAt;
    public bool HasScope(string scope) => Scopes.Contains(scope);
}

/// <summary>
/// Delegated Identity pattern: narrows permissions via strict scope intersection
/// whenever a principal delegates authority to a sub-agent, preventing privilege escalation.
/// </summary>
public static class DelegatedIdentityManager
{
    public static DelegatedToken IssueRoot(
        string principalId,
        string agentId,
        IEnumerable<string> scopes,
        TimeSpan lifetime)
    {
        var scopeSet = new HashSet<string>(scopes, StringComparer.OrdinalIgnoreCase);
        return new DelegatedToken(
            PrincipalId: principalId,
            ActingAgentId: agentId,
            Scopes: scopeSet,
            ExpiresAt: DateTimeOffset.UtcNow.Add(lifetime),
            DelegationChain: [principalId, agentId]);
    }

    public static DelegatedToken Delegate(
        DelegatedToken parentToken,
        string subAgentId,
        IEnumerable<string> requestedScopes,
        TimeSpan requestedLifetime,
        DateTimeOffset? now = null)
    {
        var currentTime = now ?? DateTimeOffset.UtcNow;
        if (parentToken.IsExpired(currentTime))
            throw new UnauthorizedAccessException("Cannot delegate from an expired token.");

        // Strict intersection: sub-agent can never acquire scopes parent does not hold
        var narrowedScopes = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var scope in requestedScopes)
        {
            if (parentToken.Scopes.Contains(scope))
                narrowedScopes.Add(scope);
        }

        // Lifetime cannot exceed parent token expiration
        var requestedExpiry = currentTime.Add(requestedLifetime);
        var effectiveExpiry = requestedExpiry < parentToken.ExpiresAt ? requestedExpiry : parentToken.ExpiresAt;

        var chain = new List<string>(parentToken.DelegationChain) { subAgentId };
        return new DelegatedToken(
            PrincipalId: parentToken.PrincipalId,
            ActingAgentId: subAgentId,
            Scopes: narrowedScopes,
            ExpiresAt: effectiveExpiry,
            DelegationChain: chain);
    }

    public static bool Authorize(DelegatedToken token, string requiredScope, DateTimeOffset? now = null) =>
        !token.IsExpired(now) && token.HasScope(requiredScope);
}
