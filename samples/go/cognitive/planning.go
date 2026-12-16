package cognitive

import "fmt"

// PlanStep models one sub-task in a dynamic Plan-and-Execute workflow.
type PlanStep struct {
	ID          string
	Description string
	Done        bool
	Result      string
}

// ExecutePlan runs steps and inserts a remediation step if flagged (bounded replan).
func ExecutePlan(goal string) ([]PlanStep, int) {
	steps := []PlanStep{
		{ID: "s1", Description: "Gather records for " + goal},
		{ID: "s2", Description: "Audit against policy"},
		{ID: "s3", Description: "Draft executive summary"},
	}
	replans := 0
	for i := 0; i < len(steps); i++ {
		if steps[i].ID == "s2" {
			steps[i].Result = "FLAGGED: duplicate invoice"
			steps[i].Done = true
			if replans < 2 {
				remediation := PlanStep{ID: "s2b", Description: "Open remediation ticket"}
				steps = append(steps[:i+1], append([]PlanStep{remediation}, steps[i+1:]...)...)
				replans++
			}
			continue
		}
		steps[i].Result = "ok:" + steps[i].ID
		steps[i].Done = true
	}
	return steps, replans
}

// RunPlanning demonstrates the Planning (Plan-and-Execute + Replan) pattern.
func RunPlanning() {
	fmt.Println("=== Planning Pattern ===")
	steps, replans := ExecutePlan("Q3 Audit")
	for _, s := range steps {
		fmt.Printf("  [%s] %s -> %s\n", s.ID, s.Description, s.Result)
	}
	fmt.Printf("  replans=%d\n\n", replans)
}
