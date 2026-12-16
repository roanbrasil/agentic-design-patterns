// Pattern: Planning (Plan-and-Execute + Bounded Replan)

struct Step {
    id: &'static str,
    desc: &'static str,
    result: String,
}

fn main() {
    println!("=== Planning Pattern ===\n");
    let mut steps = vec![
        Step { id: "s1", desc: "Gather Q3 records", result: String::new() },
        Step { id: "s2", desc: "Audit against policy", result: String::new() },
        Step { id: "s3", desc: "Draft executive summary", result: String::new() },
    ];
    let mut replans = 0;
    let mut i = 0;
    while i < steps.len() {
        if steps[i].id == "s2" {
            steps[i].result = "FLAGGED: duplicate invoice".into();
            if replans < 2 {
                steps.insert(i + 1, Step { id: "s2b", desc: "Open remediation ticket", result: String::new() });
                replans += 1;
            }
        } else {
            steps[i].result = format!("ok:{}", steps[i].id);
        }
        i += 1;
    }
    for s in &steps {
        println!("  [{}] {} -> {}", s.id, s.desc, s.result);
    }
    println!("  replans={}", replans);
}
