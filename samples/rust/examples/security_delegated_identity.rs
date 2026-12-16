// Pattern: Delegated Agent Identity (On-Behalf-Of)
// Propagates monotonically attenuated scopes across hops to block Confused Deputy attacks.
use std::collections::HashSet;

struct DelegatedToken {
    subject: String,
    chain: Vec<String>,
    scopes: HashSet<String>,
}

impl DelegatedToken {
    fn delegate(&self, next_agent: &str, max_scopes: &[&str]) -> Self {
        let allowed: HashSet<String> = max_scopes.iter().map(|s| s.to_string()).collect();
        let scopes = self.scopes.intersection(&allowed).cloned().collect();
        let mut chain = self.chain.clone();
        chain.push(next_agent.to_string());
        Self { subject: self.subject.clone(), chain, scopes }
    }
}

fn main() {
    println!("=== Delegated Agent Identity (OBO) Pattern ===\n");
    let user = DelegatedToken {
        subject: "user:alice".into(),
        chain: vec![],
        scopes: ["read:orders", "refund:small"].iter().map(|s| s.to_string()).collect(),
    };
    let hop1 = user.delegate("agent:orchestrator", &["read:orders", "refund:small"]);
    let hop2 = hop1.delegate("agent:billing", &["read:orders", "admin:delete"]);

    println!("  chain: {} -> {:?}", hop2.subject, hop2.chain);
    println!("  read:orders={} | admin:delete={} (Confused Deputy blocked)",
        hop2.scopes.contains("read:orders"), hop2.scopes.contains("admin:delete"));
}
