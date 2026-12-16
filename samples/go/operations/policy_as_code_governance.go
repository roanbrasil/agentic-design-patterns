package operations

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
)

// PolicyDecision is returned deterministically by the Harness Policy-as-Code engine.
type PolicyDecision string

const (
	DecisionAllow       PolicyDecision = "allow"
	DecisionRequireHITL PolicyDecision = "require_hitl"
	DecisionDeny        PolicyDecision = "deny"
)

// EvaluatePolicy enforces deterministic rules outside the prompt (default-deny).
func EvaluatePolicy(tenantRegion, resourceRegion, action string, amount float64) PolicyDecision {
	if tenantRegion != resourceRegion {
		return DecisionDeny
	}
	if action == "refund" && amount >= 1000 {
		return DecisionRequireHITL
	}
	if action == "refund" || action == "read_order" {
		return DecisionAllow
	}
	return DecisionDeny
}

// AuditHash chains each governance decision into a tamper-evident audit ledger.
func AuditHash(prevHash, action string, d PolicyDecision) string {
	sum := sha256.Sum256([]byte(prevHash + "|" + action + "|" + string(d)))
	return hex.EncodeToString(sum[:8])
}

// RunPolicyAsCodeGovernance demonstrates Policy-as-Code & Audit Provenance.
func RunPolicyAsCodeGovernance() {
	fmt.Println("=== Policy-as-Code & Audit Provenance Pattern ===")
	prev := "GENESIS"
	for _, c := range []struct {
		tr, rr, act string
		amt         float64
	}{
		{"EU", "EU", "refund", 250},
		{"EU", "EU", "refund", 2500},
		{"US", "EU", "read_order", 0},
		{"EU", "EU", "drop_table", 0},
	} {
		d := EvaluatePolicy(c.tr, c.rr, c.act, c.amt)
		h := AuditHash(prev, c.act, d)
		fmt.Printf("  %-12s %-10s hash=%s\n", d, c.act, h)
		prev = h
	}
	fmt.Println()
}
