// Pattern: Context Compaction & Handoff Filter
// Prunes verbose tool dumps, summarizes older turns, and preserves trust provenance.

#[derive(Clone)]
struct Msg {
    role: &'static str,
    content: &'static str,
    trust_tier: &'static str,
}

fn main() {
    println!("=== Context Compaction & Handoff Filter Pattern ===\n");
    let history = vec![
        Msg { role: "user", content: "Audit invoice #42", trust_tier: "trusted" },
        Msg { role: "tool", content: "RAW_HTML_50KB_BLOB", trust_tier: "untrusted" },
        Msg { role: "assistant", content: "Invoice #42 total is $1,250", trust_tier: "trusted" },
        Msg { role: "user", content: "Hand off to billing specialist", trust_tier: "trusted" },
    ];

    let mut stripped = 0;
    let filtered: Vec<Msg> = history
        .into_iter()
        .filter(|m| {
            if m.role == "tool" {
                stripped += 1;
                false
            } else {
                true
            }
        })
        .collect();

    let keep_recent = 2;
    let split = filtered.len().saturating_sub(keep_recent);
    let summary: Vec<String> = filtered[..split]
        .iter()
        .map(|m| format!("[{}:{}] {}", m.trust_tier, m.role, m.content))
        .collect();

    println!("  Summary: {}", summary.join(" | "));
    println!("  Stripped tools: {}, Kept recent: {}", stripped, filtered[split..].len());
}
