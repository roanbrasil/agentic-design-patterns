// Pattern: Goal Setting & Monitoring
// Tracks verifiable completion criteria and detects stalls objectively.

struct GoalMonitor {
    max_stalls: usize,
    best_met: usize,
    stalls: usize,
}

impl GoalMonitor {
    fn check(&mut self, met: usize, total: usize) -> &'static str {
        if met >= total {
            return "ACHIEVED";
        }
        if met > self.best_met {
            self.best_met = met;
            self.stalls = 0;
            return "PROGRESSING";
        }
        self.stalls += 1;
        if self.stalls >= self.max_stalls { "STALLED" } else { "PROGRESSING" }
    }
}

fn main() {
    println!("=== Goal Setting & Monitoring Pattern ===\n");
    let mut m = GoalMonitor { max_stalls: 2, best_met: 0, stalls: 0 };
    for (i, met) in [1, 1, 1, 3].iter().enumerate() {
        println!("  step {} (met={}/3): {}", i + 1, met, m.check(*met, 3));
    }
}
