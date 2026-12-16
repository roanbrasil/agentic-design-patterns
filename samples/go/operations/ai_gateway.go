package operations

import (
	"fmt"
	"strings"
)

// AIGateway centralizes PII redaction, tenant quotas, caching, and multi-provider failover.
type AIGateway struct {
	Quotas map[string]float64
	Spend  map[string]float64
	Cache  map[string]string
}

func NewAIGateway(quotas map[string]float64) *AIGateway {
	return &AIGateway{
		Quotas: quotas,
		Spend:  make(map[string]float64),
		Cache:  make(map[string]string),
	}
}

func (g *AIGateway) Invoke(tenant, prompt string, primaryDown bool) (string, string, error) {
	clean := strings.ReplaceAll(prompt, "alice@example.com", "[REDACTED_EMAIL]")
	if cached, ok := g.Cache[clean]; ok {
		return cached, "cache", nil
	}
	if g.Spend[tenant]+0.01 > g.Quotas[tenant] {
		return "", "", fmt.Errorf("tenant %q quota exceeded", tenant)
	}
	provider := "primary-llm"
	if primaryDown {
		provider = "failover-llm"
	}
	g.Spend[tenant] += 0.01
	out := provider + ":" + clean
	g.Cache[clean] = out
	return out, provider, nil
}

// RunAIGateway demonstrates the AI Gateway pattern.
func RunAIGateway() {
	fmt.Println("=== AI Gateway Pattern ===")
	gw := NewAIGateway(map[string]float64{"team-pay": 0.05})
	o1, p1, _ := gw.Invoke("team-pay", "Summarize ticket for alice@example.com", true)
	o2, p2, _ := gw.Invoke("team-pay", "Summarize ticket for alice@example.com", true)
	fmt.Printf("  call 1 [%s]: %s\n", p1, o1)
	fmt.Printf("  call 2 [%s]: %s\n\n", p2, o2)
}
