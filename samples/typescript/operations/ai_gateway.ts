/**
 * AI Gateway Pattern — PII redaction, rate limiting, provider routing & failover.
 *
 * Acts as a centralized egress control plane for all LLM calls: redacts PII
 * before prompts leave the boundary, enforces per-tenant rate limits, and
 * automatically fails over to secondary providers on transient outages.
 */

export interface GatewayProvider {
  id: string;
  invoke: (sanitizedPrompt: string) => Promise<string> | string;
}

export interface GatewayRequest {
  tenantId: string;
  prompt: string;
}

export interface GatewayResponse {
  providerId: string;
  sanitizedPrompt: string;
  output: string;
  piiRedacted: boolean;
}

const EMAIL_RE = /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g;
const SSN_RE = /\b\d{3}-\d{2}-\d{4}\b/g;

export function redactPii(text: string): { sanitized: string; redacted: boolean } {
  const sanitized = text.replace(EMAIL_RE, "[EMAIL_REDACTED]").replace(SSN_RE, "[SSN_REDACTED]");
  return { sanitized, redacted: sanitized !== text };
}

export class AiGateway {
  private readonly tenantHits = new Map<string, number>();

  constructor(
    private readonly providers: GatewayProvider[],
    private readonly maxRequestsPerTenant: number
  ) {}

  async handle(request: GatewayRequest): Promise<GatewayResponse> {
    const count = this.tenantHits.get(request.tenantId) ?? 0;
    if (count >= this.maxRequestsPerTenant) {
      throw new Error(`Rate limit exceeded for tenant "${request.tenantId}"`);
    }
    this.tenantHits.set(request.tenantId, count + 1);

    const { sanitized, redacted } = redactPii(request.prompt);
    let lastError: unknown;

    for (const provider of this.providers) {
      try {
        const output = await provider.invoke(sanitized);
        return {
          providerId: provider.id,
          sanitizedPrompt: sanitized,
          output,
          piiRedacted: redacted,
        };
      } catch (err) {
        lastError = err;
      }
    }

    throw new Error(
      `All AI gateway providers failed: ${
        lastError instanceof Error ? lastError.message : String(lastError)
      }`
    );
  }
}
