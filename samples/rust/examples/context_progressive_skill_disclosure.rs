// Pattern: Progressive Skill & Tool Disclosure
// Exposes lightweight metadata upfront (agentskills.io <=1024-char description) and lazy-loads full skills.
use std::collections::HashMap;

struct SkillDef {
    name: &'static str,
    description: &'static str,
    instructions: &'static str,
    required_role: &'static str,
}

fn main() {
    println!("=== Progressive Skill & Tool Disclosure Pattern ===\n");
    let mut reg = HashMap::new();
    reg.insert("sql-audit", SkillDef {
        name: "sql-audit",
        description: "Validate read-only SQL queries against policy.",
        instructions: "Full SQL audit playbook...",
        required_role: "analyst",
    });
    reg.insert("prod-deploy", SkillDef {
        name: "prod-deploy",
        description: "Trigger blue-green production rollout.",
        instructions: "Full release checklist...",
        required_role: "sre",
    });

    let role = "analyst";
    let index: Vec<String> = reg
        .values()
        .filter(|s| s.required_role == role)
        .map(|s| format!("{}: {}", s.name, s.description))
        .collect();
    println!("  Tier 1 lightweight index: {:?}", index);

    if let Some(skill) = reg.get("sql-audit").filter(|s| s.required_role == role) {
        println!("  Tier 2 lazy-loaded: {} ({})", skill.name, skill.instructions);
    }
}
