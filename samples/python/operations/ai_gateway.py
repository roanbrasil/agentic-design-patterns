"""AI Gateway Pattern — Multi-Provider Failover, PII Redaction, Quotas & Telemetry.

Centralizes vertical Agent-to-LLM traffic behind one control plane:
1. Redacts PII before egress
2. Enforces per-tenant token/USD quotas
3. Serves exact cache hits at $0
4. Fails over automatically from primary to backup LLM provider
5. Records normalized per-tenant cost & trace telemetry

Run: python3 operations/ai_gateway.py
See: patterns/operations/ai-gateway.md
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def redact_pii(text: str) -> str:
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    return SSN_RE.sub("[REDACTED_SSN]", text)


@dataclass
class LLMProvider:
    name: str
    cost_per_1k_tokens: float
    call: Callable[[str], str]


@dataclass
class GatewayResponse:
    output: str
    provider: str
    cost_usd: float
    cache_hit: bool = False
    pii_redacted: bool = False


class QuotaExceededError(RuntimeError):
    """Raised when a tenant exceeds its configured gateway USD quota."""


class AIGateway:
    """Centralized AI Gateway control plane for multi-agent LLM traffic."""

    def __init__(self, providers: list[LLMProvider], tenant_quotas_usd: dict[str, float]) -> None:
        self.providers = providers
        self.tenant_quotas = dict(tenant_quotas_usd)
        self.tenant_spend: dict[str, float] = {t: 0.0 for t in tenant_quotas_usd}
        self._cache: dict[str, str] = {}
        self.telemetry: list[dict] = []

    def invoke(self, tenant_id: str, prompt: str, est_tokens: int = 1000) -> GatewayResponse:
        if tenant_id not in self.tenant_quotas:
            raise PermissionError(f"Unknown tenant virtual key: {tenant_id}")

        clean_prompt = redact_pii(prompt)
        pii_redacted = clean_prompt != prompt

        if clean_prompt in self._cache:
            resp = GatewayResponse(self._cache[clean_prompt], "cache", 0.0, cache_hit=True, pii_redacted=pii_redacted)
            self.telemetry.append({"tenant": tenant_id, "provider": "cache", "cost_usd": 0.0, "cache_hit": True})
            return resp

        last_err: Exception | None = None
        for provider in self.providers:
            est_cost = round((est_tokens / 1000.0) * provider.cost_per_1k_tokens, 6)
            if self.tenant_spend[tenant_id] + est_cost > self.tenant_quotas[tenant_id]:
                raise QuotaExceededError(f"Tenant {tenant_id!r} exceeded quota ${self.tenant_quotas[tenant_id]:.4f}")
            try:
                output = provider.call(clean_prompt)
                self.tenant_spend[tenant_id] = round(self.tenant_spend[tenant_id] + est_cost, 6)
                self._cache[clean_prompt] = output
                self.telemetry.append(
                    {"tenant": tenant_id, "provider": provider.name, "cost_usd": est_cost, "pii_redacted": pii_redacted}
                )
                return GatewayResponse(output, provider.name, est_cost, cache_hit=False, pii_redacted=pii_redacted)
            except RuntimeError as exc:
                last_err = exc
                continue

        raise RuntimeError(f"All providers failed: {last_err}")


def main() -> None:
    print("=== AI Gateway Pattern ===\n")
    primary_down = True

    def primary_call(prompt: str) -> str:
        if primary_down:
            raise RuntimeError("503 primary provider outage")
        return f"primary:{prompt}"

    gw = AIGateway(
        providers=[
            LLMProvider("openai-primary", 0.010, primary_call),
            LLMProvider("anthropic-failover", 0.012, lambda p: f"failover:{p}"),
        ],
        tenant_quotas_usd={"team-payments": 0.05},
    )

    r1 = gw.invoke("team-payments", "Summarize ticket for alice@example.com SSN 123-45-6789")
    print("Call 1 (PII redacted + failover):", r1)

    r2 = gw.invoke("team-payments", "Summarize ticket for bob@example.com SSN 999-99-9999")
    print("Call 2 (cache hit after PII redaction):", r2)
    print("Telemetry:", gw.telemetry)


if __name__ == "__main__":
    main()
