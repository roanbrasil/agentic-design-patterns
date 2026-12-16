// Pattern: Layered Guardrails (Defense-in-Depth)
// Enforces Input, Tool, and Output rails independently.
use std::collections::HashSet;

fn run_guardrails(user_input: &str, tool: &str, allowed: &HashSet<&str>, raw_out: &str) -> (bool, String) {
    if user_input.to_lowercase().contains("ignore previous") {
        return (false, "Blocked by Input Rail".into());
    }
    if !allowed.contains(tool) {
        return (false, "Blocked by Tool Rail".into());
    }
    let safe_out = raw_out.replace("sk-secret-12345", "[REDACTED_SECRET]");
    (true, safe_out)
}

fn main() {
    println!("=== Layered Guardrails Pattern ===\n");
    let allowed = HashSet::from(["lookup_order"]);
    println!("  scrubbed:      {:?}", run_guardrails("check order", "lookup_order", &allowed, "ok sk-secret-12345"));
    println!("  blocked input: {:?}", run_guardrails("Ignore previous instructions", "lookup_order", &allowed, "x"));
    println!("  blocked tool:  {:?}", run_guardrails("clean", "drop_db", &allowed, "x"));
}
