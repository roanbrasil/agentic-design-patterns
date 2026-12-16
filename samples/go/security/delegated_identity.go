package security

import "fmt"

// DelegatedToken carries end-user identity and monotonically attenuated scopes across hops.
type DelegatedToken struct {
	Subject string
	Chain   []string
	Scopes  map[string]bool
}

// Delegate mints a narrower token: effective = current ∩ agentMaxScopes.
func (t DelegatedToken) Delegate(nextAgent string, agentMaxScopes map[string]bool) DelegatedToken {
	nextScopes := make(map[string]bool)
	for s := range t.Scopes {
		if agentMaxScopes[s] {
			nextScopes[s] = true
		}
	}
	chain := append(append([]string{}, t.Chain...), nextAgent)
	return DelegatedToken{Subject: t.Subject, Chain: chain, Scopes: nextScopes}
}

// Authorize checks whether the delegated token permits requiredScope.
func (t DelegatedToken) Authorize(requiredScope string) bool {
	return t.Scopes[requiredScope]
}

// RunDelegatedIdentity demonstrates Delegated Agent Identity (On-Behalf-Of).
func RunDelegatedIdentity() {
	fmt.Println("=== Delegated Agent Identity (OBO) Pattern ===")
	user := DelegatedToken{
		Subject: "user:alice",
		Scopes:  map[string]bool{"read:orders": true, "refund:small": true},
	}
	hop1 := user.Delegate("agent:orchestrator", map[string]bool{"read:orders": true, "refund:small": true})
	hop2 := hop1.Delegate("agent:billing", map[string]bool{"read:orders": true, "admin:delete": true})

	fmt.Printf("  chain=%s -> %v\n", hop2.Subject, hop2.Chain)
	fmt.Printf("  read:orders=%v | admin:delete=%v (Confused Deputy blocked)\n\n",
		hop2.Authorize("read:orders"), hop2.Authorize("admin:delete"))
}
