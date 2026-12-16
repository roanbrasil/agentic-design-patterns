// Pattern: Policy-as-Code & Audit Provenance
// Deterministic default-deny Harness policy engine + hash-chained audit ledger.
use std::hash::{DefaultHasher, Hash, Hasher};

#[derive(Debug)]
enum Decision {
    Allow,
    RequireHitl,
    Deny,
}

fn evaluate(tenant_region: &str, resource_region: &str, action: &str, amount: f64) -> Decision {
    if tenant_region != resource_region {
        return Decision::Deny;
    }
    if action == "refund" && amount >= 1000.0 {
        return Decision::RequireHitl;
    }
    if action == "refund" || action == "read_order" {
        return Decision::Allow;
    }
    Decision::Deny
}

fn audit_hash(prev: u64, action: &str, decision: &Decision) -> u64 {
    let mut h = DefaultHasher::new();
    prev.hash(&mut h);
    action.hash(&mut h);
    format!("{:?}", decision).hash(&mut h);
    h.finish()
}

fn main() {
    println!("=== Policy-as-Code & Audit Provenance Pattern ===\n");
    let mut prev = 0_u64;
    for (tr, rr, act, amt) in [
        ("EU", "EU", "refund", 250.0),
        ("EU", "EU", "refund", 2500.0),
        ("US", "EU", "read_order", 0.0),
        ("EU", "EU", "drop_table", 0.0),
    ] {
        let d = evaluate(tr, rr, act, amt);
        prev = audit_hash(prev, act, &d);
        println!("  {:?} | {} | audit_hash={:016x}", d, act, prev);
    }
}
