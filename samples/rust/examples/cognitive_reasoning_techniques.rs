// Pattern: Reasoning Techniques (Self-Consistency Majority Vote)
use std::collections::HashMap;

fn self_consistency<'a>(samples: &[&'a str]) -> &'a str {
    let mut counts: HashMap<&str, usize> = HashMap::new();
    for &s in samples {
        *counts.entry(s).or_insert(0) += 1;
    }
    counts.into_iter().max_by_key(|&(_, c)| c).map(|(k, _)| k).unwrap_or("")
}

fn main() {
    println!("=== Reasoning Techniques Pattern ===\n");
    let winner = self_consistency(&["42", "42", "41", "42", "43"]);
    println!("  Self-Consistency majority winner: {}", winner);
}
