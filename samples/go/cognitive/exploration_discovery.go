package cognitive

import "fmt"

// Hypothesis represents a candidate investigative lead in a Knowledge Frontier.
type Hypothesis struct {
	Statement string
	Score     float64
	Explored  bool
}

// ExploreFrontier probes hypotheses up to maxRounds and returns the best lead.
func ExploreFrontier(leads []Hypothesis, probe func(string) float64, maxRounds int) Hypothesis {
	best := Hypothesis{}
	for i := 0; i < len(leads) && i < maxRounds; i++ {
		leads[i].Score = probe(leads[i].Statement)
		leads[i].Explored = true
		if leads[i].Score > best.Score {
			best = leads[i]
		}
	}
	return best
}

// RunExplorationDiscovery demonstrates Exploration & Discovery under a round budget.
func RunExplorationDiscovery() {
	fmt.Println("=== Exploration & Discovery Pattern ===")
	scores := map[string]float64{"H1: DNS spike": 0.2, "H2: Pool exhaustion": 0.95}
	best := ExploreFrontier(
		[]Hypothesis{{Statement: "H1: DNS spike"}, {Statement: "H2: Pool exhaustion"}},
		func(s string) float64 { return scores[s] },
		2,
	)
	fmt.Printf("  top finding: %s (score=%.2f)\n\n", best.Statement, best.Score)
}
