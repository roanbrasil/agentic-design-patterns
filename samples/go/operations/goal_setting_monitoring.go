package operations

import "fmt"

// GoalMonitor evaluates verifiable completion criteria and detects zero-progress stalls.
type GoalMonitor struct {
	MaxStalls    int
	bestMet      int
	stallCounter int
}

func (g *GoalMonitor) Check(met, total int) string {
	if met >= total {
		return "ACHIEVED"
	}
	if met > g.bestMet {
		g.bestMet = met
		g.stallCounter = 0
		return "PROGRESSING"
	}
	g.stallCounter++
	if g.stallCounter >= g.MaxStalls {
		return "STALLED"
	}
	return "PROGRESSING"
}

// RunGoalSettingMonitoring demonstrates Goal Setting & Monitoring.
func RunGoalSettingMonitoring() {
	fmt.Println("=== Goal Setting & Monitoring Pattern ===")
	m := &GoalMonitor{MaxStalls: 2}
	for step, met := range []int{1, 1, 1, 3} {
		fmt.Printf("  step %d (met=%d/3): %s\n", step+1, met, m.Check(met, 3))
	}
	fmt.Println()
}
