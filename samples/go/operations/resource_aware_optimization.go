package operations

import "fmt"

// ResourceRouter combines caching, complexity routing, confidence cascading, and budget caps.
type ResourceRouter struct {
	BudgetUSD float64
	SpentUSD  float64
	cache     map[string]string
}

func NewResourceRouter(budgetUSD float64) *ResourceRouter {
	return &ResourceRouter{BudgetUSD: budgetUSD, cache: make(map[string]string)}
}

func (r *ResourceRouter) Invoke(prompt, complexity string) (string, string, error) {
	if cached, ok := r.cache[prompt]; ok {
		return cached, "cache", nil
	}
	cost, tier := 0.001, "small-fast"
	if complexity == "complex" {
		cost, tier = 0.015, "frontier"
	}
	if r.SpentUSD+cost > r.BudgetUSD {
		return "", "", fmt.Errorf("budget $%.4f exceeded", r.BudgetUSD)
	}
	r.SpentUSD += cost
	out := tier + "(" + prompt + ")"
	r.cache[prompt] = out
	return out, tier, nil
}

// RunResourceAwareOptimization demonstrates Resource-Aware Optimization.
func RunResourceAwareOptimization() {
	fmt.Println("=== Resource-Aware Optimization Pattern ===")
	r := NewResourceRouter(0.05)
	for _, tc := range []struct{ p, c string }{
		{"check status", "simple"},
		{"check status", "simple"},
		{"design consensus", "complex"},
	} {
		out, tier, err := r.Invoke(tc.p, tc.c)
		fmt.Printf("  tier=%-10s out=%s err=%v\n", tier, out, err)
	}
	fmt.Printf("  spent=$%.4f / $%.4f\n\n", r.SpentUSD, r.BudgetUSD)
}
