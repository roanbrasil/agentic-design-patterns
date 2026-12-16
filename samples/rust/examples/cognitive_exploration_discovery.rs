// Pattern: Exploration & Discovery (Hypothesis-Driven Frontier Search)

fn main() {
    println!("=== Exploration & Discovery Pattern ===\n");
    let hypotheses = vec![
        ("H1: DNS latency spike", 0.20_f64),
        ("H2: Connection pool exhaustion", 0.88),
        ("H3: Unindexed query triggered pool exhaustion", 0.96),
    ];
    let max_rounds = 3;
    let best = hypotheses
        .iter()
        .take(max_rounds)
        .max_by(|a, b| a.1.partial_cmp(&b.1).unwrap())
        .unwrap();
    println!("  top finding (budget={} rounds): {} (score={:.2})", max_rounds, best.0, best.1);
}
