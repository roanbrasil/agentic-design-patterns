// Pattern: Declarative Generative UI (A2UI / AG-UI)
// Validates declarative UI JSON against a closed component catalog and blocks XSS.
use std::collections::HashSet;

fn validate_ui(component: &str, body: &str) -> (bool, String) {
    let allowed = HashSet::from(["Card", "ApprovalForm", "MetricBadge"]);
    if !allowed.contains(component) {
        return (false, format!("text_fallback: unknown component {}", component));
    }
    if body.to_lowercase().contains("<script") {
        return (false, "text_fallback: XSS blocked".into());
    }
    (true, format!("native_ui:{}({})", component, body))
}

fn main() {
    println!("=== Declarative Generative UI Pattern (A2UI / AG-UI) ===\n");
    println!("  valid:   {:?}", validate_ui("ApprovalForm", "Approve refund $2,500"));
    println!("  xss:     {:?}", validate_ui("Card", "<script>alert(1)</script>"));
    println!("  unknown: {:?}", validate_ui("RawHtmlBlock", "<b>hi</b>"));
}
