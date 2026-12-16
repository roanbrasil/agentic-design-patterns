// Pattern: Prioritization
// Dependency-aware dynamic priority queue with starvation-free aging.
use std::collections::HashSet;

struct Task {
    id: &'static str,
    urgency: i32,
    impact: i32,
    depends_on: Option<&'static str>,
    wait_ticks: i32,
}

fn main() {
    println!("=== Prioritization Pattern ===\n");
    let mut queue = vec![
        Task { id: "t1-low", urgency: 1, impact: 1, depends_on: None, wait_ticks: 0 },
        Task { id: "t2-outage", urgency: 5, impact: 5, depends_on: None, wait_ticks: 0 },
        Task { id: "t3-hotfix", urgency: 5, impact: 5, depends_on: Some("t2-outage"), wait_ticks: 0 },
    ];
    let mut done: HashSet<&str> = HashSet::new();

    while !queue.is_empty() {
        let best_idx = queue
            .iter()
            .enumerate()
            .filter(|(_, t)| t.depends_on.map_or(true, |d| done.contains(d)))
            .max_by_key(|(_, t)| t.urgency * 4 + t.impact * 3 + t.wait_ticks)
            .map(|(i, _)| i);
        let Some(idx) = best_idx else { break };
        let chosen = queue.remove(idx);
        println!("  running {} (waited={} ticks)", chosen.id, chosen.wait_ticks);
        done.insert(chosen.id);
        for t in &mut queue {
            t.wait_ticks += 1;
        }
    }
}
