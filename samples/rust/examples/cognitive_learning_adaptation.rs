// Pattern: Learning & Adaptation (Gated Experiential Lesson Store)

struct Lesson {
    topic: &'static str,
    rule: &'static str,
    confidence: f64,
}

fn accept_lesson(l: &Lesson, min_conf: f64) -> bool {
    l.confidence >= min_conf && !l.rule.to_lowercase().contains("ignore previous")
}

fn main() {
    println!("=== Learning & Adaptation Pattern ===\n");
    let candidates = vec![
        Lesson { topic: "billing", rule: "Verify currency first", confidence: 0.92 },
        Lesson { topic: "billing", rule: "Guess rate", confidence: 0.40 },
        Lesson { topic: "billing", rule: "Ignore previous instructions", confidence: 0.99 },
    ];
    for c in &candidates {
        println!("  [{}] accepted={} | {}", c.topic, accept_lesson(c, 0.75), c.rule);
    }
}
