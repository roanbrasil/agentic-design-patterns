package com.agents.patterns.security;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * Pattern: Delegated Identity
 * Issues attenuation-only, time-bounded delegated tokens for sub-agents.
 * Effective scopes are always the strict intersection of the parent's scopes
 * and the requested scopes, preventing privilege escalation across hops.
 */
public class DelegatedIdentity {

    public record DelegatedToken(
            String subject,
            Set<String> scopes,
            List<String> delegationChain,
            Instant expiresAt) {

        public boolean isExpired(Instant now) {
            return now.isAfter(expiresAt);
        }

        public boolean hasScope(String scope, Instant now) {
            return !isExpired(now) && scopes.contains(scope);
        }
    }

    private final int maxDelegationDepth;

    public DelegatedIdentity(int maxDelegationDepth) {
        if (maxDelegationDepth < 1) {
            throw new IllegalArgumentException("maxDelegationDepth must be >= 1");
        }
        this.maxDelegationDepth = maxDelegationDepth;
    }

    public DelegatedToken issueRootToken(String subject, Set<String> scopes, Instant expiresAt) {
        return new DelegatedToken(subject, Set.copyOf(scopes), List.of(subject), expiresAt);
    }

    /**
     * Delegates a narrower token to a downstream agent. Effective scopes are the
     * intersection of parent scopes and requested scopes, and expiration cannot
     * exceed the parent token's expiration.
     */
    public DelegatedToken delegate(
            DelegatedToken parent,
            String delegateSubject,
            Set<String> requestedScopes,
            Instant requestedExpiry,
            Instant now) {

        if (parent.isExpired(now)) {
            throw new SecurityException("Cannot delegate from an expired token");
        }
        if (parent.delegationChain().size() > maxDelegationDepth) {
            throw new SecurityException("Maximum delegation depth exceeded: " + maxDelegationDepth);
        }

        Set<String> attenuatedScopes = parent.scopes().stream()
                .filter(requestedScopes::contains)
                .collect(Collectors.toUnmodifiableSet());

        Instant effectiveExpiry = requestedExpiry.isBefore(parent.expiresAt())
                ? requestedExpiry
                : parent.expiresAt();

        List<String> chain = new ArrayList<>(parent.delegationChain());
        chain.add(delegateSubject);

        return new DelegatedToken(delegateSubject, attenuatedScopes, List.copyOf(chain), effectiveExpiry);
    }
}
