"""Declarative Generative UI Pattern — Catalog-Bound A2UI / AG-UI Validator.

Validates agent-emitted declarative UI JSON against a closed catalog of
pre-approved native components, rejecting unknown components or raw HTML/JS
(XSS prevention) and falling back cleanly to safe plain text on failure.

Run: python3 operations/declarative_generative_ui.py
See: patterns/operations/declarative-generative-ui.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

APPROVED_CATALOG: dict[str, set[str]] = {
    "Card": {"title", "body"},
    "ApprovalForm": {"action_id", "amount", "reason"},
    "MetricBadge": {"label", "value"},
}

DANGEROUS_PATTERNS = ("<script", "javascript:", "onerror=", "onload=", "<iframe")


@dataclass(frozen=True)
class RenderPlan:
    mode: str  # "native_ui" | "text_fallback"
    component: str | None
    props: dict[str, Any] | None
    fallback_text: str | None = None
    rejection_reason: str | None = None


def validate_ui_payload(spec: dict[str, Any], fallback_text: str) -> RenderPlan:
    """Validate declarative UI JSON strictly against the approved native catalog."""
    component = spec.get("component")
    props = spec.get("props")

    if not isinstance(component, str) or component not in APPROVED_CATALOG:
        return RenderPlan("text_fallback", None, None, fallback_text, f"unknown component: {component!r}")

    if not isinstance(props, dict):
        return RenderPlan("text_fallback", None, None, fallback_text, "props must be an object")

    allowed_props = APPROVED_CATALOG[component]
    extra = set(props.keys()) - allowed_props
    if extra:
        return RenderPlan("text_fallback", None, None, fallback_text, f"disallowed props: {sorted(extra)}")

    for k, v in props.items():
        if isinstance(v, str):
            lowered = v.lower()
            if any(bad in lowered for bad in DANGEROUS_PATTERNS):
                return RenderPlan("text_fallback", None, None, fallback_text, f"XSS payload blocked in prop {k!r}")

    return RenderPlan("native_ui", component, dict(props))


def main() -> None:
    print("=== Declarative Generative UI Pattern (A2UI / AG-UI) ===\n")

    valid_spec = {
        "component": "ApprovalForm",
        "props": {"action_id": "refund-42", "amount": 2500, "reason": "Duplicate billing"},
    }
    print("Valid A2UI payload:", validate_ui_payload(valid_spec, "Approve refund-42 ($2,500)?"))

    xss_spec = {
        "component": "Card",
        "props": {"title": "Alert", "body": "<script>alert('xss')</script>"},
    }
    print("Blocked XSS payload:", validate_ui_payload(xss_spec, "Safe text fallback"))

    unknown_spec = {"component": "RawHtmlBlock", "props": {"html": "<b>hi</b>"}}
    print("Blocked unknown component:", validate_ui_payload(unknown_spec, "Safe text fallback"))


if __name__ == "__main__":
    main()
