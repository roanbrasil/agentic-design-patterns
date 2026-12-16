// Pattern: Human-in-the-Loop (HITL)
// Risk-tiered Harness approval gate outside the Model's control.

#[derive(PartialEq)]
enum RiskTier {
    Low,
    High,
}

fn execute_with_hitl(action: &str, tier: RiskTier, approver: impl Fn(&str) -> bool) -> String {
    if tier == RiskTier::High && !approver(action) {
        return format!("rejected:{}", action);
    }
    format!("executed:{}", action)
}

fn main() {
    println!("=== Human-in-the-Loop (HITL) Pattern ===\n");
    let approver = |a: &str| a != "refund_9000";
    println!("  {}", execute_with_hitl("lookup_order", RiskTier::Low, approver));
    println!("  {}", execute_with_hitl("refund_2500", RiskTier::High, approver));
    println!("  {}", execute_with_hitl("refund_9000", RiskTier::High, approver));
}
