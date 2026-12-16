// Pattern: AI Gateway
// Centralized PII redaction, tenant quotas, caching, and multi-provider failover.
use std::collections::HashMap;

struct AIGateway {
    quotas: HashMap<&'static str, f64>,
    spend: HashMap<&'static str, f64>,
    cache: HashMap<String, String>,
}

impl AIGateway {
    fn invoke(&mut self, tenant: &'static str, prompt: &str, primary_down: bool) -> Result<(String, &'static str), String> {
        let clean = prompt.replace("alice@example.com", "[REDACTED_EMAIL]");
        if let Some(hit) = self.cache.get(&clean) {
            return Ok((hit.clone(), "cache"));
        }
        let spent = *self.spend.get(tenant).unwrap_or(&0.0);
        let quota = *self.quotas.get(tenant).unwrap_or(&0.0);
        if spent + 0.01 > quota {
            return Err(format!("tenant {} quota exceeded", tenant));
        }
        let provider = if primary_down { "failover-llm" } else { "primary-llm" };
        self.spend.insert(tenant, spent + 0.01);
        let out = format!("{}:{}", provider, clean);
        self.cache.insert(clean, out.clone());
        Ok((out, provider))
    }
}

fn main() {
    println!("=== AI Gateway Pattern ===\n");
    let mut gw = AIGateway {
        quotas: HashMap::from([("team-pay", 0.05)]),
        spend: HashMap::new(),
        cache: HashMap::new(),
    };
    println!("  call 1: {:?}", gw.invoke("team-pay", "Ticket for alice@example.com", true));
    println!("  call 2: {:?}", gw.invoke("team-pay", "Ticket for alice@example.com", true));
}
