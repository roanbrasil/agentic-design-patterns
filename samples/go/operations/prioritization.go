package operations

import "fmt"

// PrioritizedTask models a unit of work with urgency, impact, dependencies, and aging.
type PrioritizedTask struct {
	ID         string
	Urgency    int
	Impact     int
	DependsOn  string
	WaitTicks  int
}

// PickNextTask selects the highest-scoring ready task (dependencies satisfied) and ages the rest.
func PickNextTask(tasks []PrioritizedTask, completed map[string]bool) (PrioritizedTask, []PrioritizedTask, bool) {
	bestIdx := -1
	bestScore := -1.0
	for i, t := range tasks {
		if t.DependsOn != "" && !completed[t.DependsOn] {
			continue
		}
		score := float64(t.Urgency)*2.0 + float64(t.Impact)*1.5 + float64(t.WaitTicks)*0.5
		if score > bestScore {
			bestScore = score
			bestIdx = i
		}
	}
	if bestIdx == -1 {
		return PrioritizedTask{}, tasks, false
	}
	chosen := tasks[bestIdx]
	rem := append([]PrioritizedTask{}, tasks[:bestIdx]...)
	rem = append(rem, tasks[bestIdx+1:]...)
	for i := range rem {
		rem[i].WaitTicks++
	}
	return chosen, rem, true
}

// RunPrioritization demonstrates dependency-aware Prioritization with aging.
func RunPrioritization() {
	fmt.Println("=== Prioritization Pattern ===")
	queue := []PrioritizedTask{
		{ID: "t1-low", Urgency: 1, Impact: 1},
		{ID: "t2-outage", Urgency: 5, Impact: 5},
		{ID: "t3-hotfix", Urgency: 5, Impact: 5, DependsOn: "t2-outage"},
	}
	done := map[string]bool{}
	for len(queue) > 0 {
		t, nextQ, ok := PickNextTask(queue, done)
		if !ok {
			break
		}
		fmt.Printf("  running %s (waited=%d ticks)\n", t.ID, t.WaitTicks)
		done[t.ID] = true
		queue = nextQ
	}
	fmt.Println()
}
