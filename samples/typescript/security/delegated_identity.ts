/**
 * Delegated Agent Identity Pattern — OBO (RFC 8693) attenuated scope intersection.
 *
 * Exchanges a user's subject token + an agent's actor identity for a
 * short-lived delegated token whose effective scopes are strictly the
 * intersection of the user's scopes, the agent's allowed scopes, and the
 * requested task scopes (never privilege-escalating).
 */

export interface SubjectToken {
  sub: string;
  scopes: string[];
  expiresAtMs: number;
}

export interface AgentIdentity {
  agentId: string;
  maxAllowedScopes: string[];
}

export interface DelegatedToken {
  sub: string;
  act: { sub: string; chain: string[] };
  scopes: string[];
  expiresAtMs: number;
}

export function exchangeOnBehalfOf(params: {
  subjectToken: SubjectToken;
  agent: AgentIdentity;
  requestedScopes: string[];
  ttlMs?: number;
  nowMs?: number;
  priorChain?: string[];
}): DelegatedToken {
  const now = params.nowMs ?? Date.now();
  if (params.subjectToken.expiresAtMs <= now) {
    throw new Error("Subject token has expired");
  }

  const userScopeSet = new Set(params.subjectToken.scopes);
  const agentScopeSet = new Set(params.agent.maxAllowedScopes);

  const effectiveScopes = Array.from(
    new Set(
      params.requestedScopes.filter(
        (scope) => userScopeSet.has(scope) && agentScopeSet.has(scope)
      )
    )
  ).sort();

  const ttlMs = params.ttlMs ?? 5 * 60 * 1000;
  const expiresAtMs = Math.min(params.subjectToken.expiresAtMs, now + ttlMs);

  return {
    sub: params.subjectToken.sub,
    act: {
      sub: params.agent.agentId,
      chain: [...(params.priorChain ?? []), params.agent.agentId],
    },
    scopes: effectiveScopes,
    expiresAtMs,
  };
}

export function hasDelegatedScope(
  token: DelegatedToken,
  requiredScope: string,
  nowMs: number = Date.now()
): boolean {
  if (token.expiresAtMs <= nowMs) return false;
  return token.scopes.includes(requiredScope);
}
