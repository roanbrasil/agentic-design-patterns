// Pattern: Resource-Aware Optimization
// Response cache + complexity routing + hard USD budget cap.
use std::collections::HashMap;

struct ResourceRouter {
    budget_usd: f64,
    spent_usd: f64,
    cache: HashMap<String, String>,
}

impl ResourceRouter {
    fn invoke(&mut self, prompt: &str, complexity: &str) -> Result<(String, &'static str), String> {
        if let Some(hit) = self.cache.get(prompt) {
            return Ok((hit.clone(), "cache"));
        }
        let (cost, tier) = if complexity == "complex" { (0.015, "frontier") } else { (0.001, "small-fast") };
        if self.spent_usd + cost > self.budget_usd {
            return Err(format!("budget ${:.4} exceeded", self.budget_usd));
        }
        self.spent_usd += cost;
        let out = format!("{}({})", tier, prompt);
        self.cache.insert(prompt.to_string(), out.clone());
        Ok((out, tier))
    }
}

fn main() {
    println!("=== Resource-Aware Optimization Pattern ===\n");
    let mut r = ResourceRouter { budget_usd: 0.05, spent_usd: 0.0, cache: HashMap::new() };
    for (p, c) in [("check status", "simple"), ("check status", "simple"), ("design consensus", "complex")] {
        println!("  {:?}", r.invoke(p, c));
    }
    println!("  spent=${:.4} / ${:.4}", r.spent_usd, r.budget_usd);
}
