package cognitive

import "fmt"

// SelfConsistencyVote aggregates N reasoning samples via majority vote.
func SelfConsistencyVote(samples []string) string {
	counts := make(map[string]int)
	best, bestCount := "", 0
	for _, s := range samples {
		counts[s]++
		if counts[s] > bestCount {
			best, bestCount = s, counts[s]
		}
	}
	return best
}

// RunReasoningTechniques demonstrates Self-Consistency & bounded reasoning selection.
func RunReasoningTechniques() {
	fmt.Println("=== Reasoning Techniques Pattern ===")
	winner := SelfConsistencyVote([]string{"42", "42", "41", "42", "43"})
	fmt.Printf("  Self-Consistency majority winner: %s\n\n", winner)
}
