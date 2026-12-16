package operations

import "fmt"

// RiskTier classifies proposed tool actions inside the deterministic Harness.
type RiskTier string

const (
	RiskLow    RiskTier = "low"
	RiskMedium RiskTier = "medium"
	RiskHigh   RiskTier = "high"
)

// ExecuteWithHITL auto-executes LOW/MEDIUM actions and pauses HIGH-risk actions for approval.
func ExecuteWithHITL(action string, tier RiskTier, approver func(string) bool) string {
	if tier == RiskHigh && !approver(action) {
		return "rejected:" + action
	}
	return "executed:" + action
}

// RunHumanInTheLoop demonstrates the Human-in-the-Loop (HITL) pattern.
func RunHumanInTheLoop() {
	fmt.Println("=== Human-in-the-Loop (HITL) Pattern ===")
	approver := func(a string) bool { return a != "refund_9000" }
	fmt.Println(" ", ExecuteWithHITL("lookup_order", RiskLow, approver))
	fmt.Println(" ", ExecuteWithHITL("refund_2500", RiskHigh, approver))
	fmt.Println(" ", ExecuteWithHITL("refund_9000", RiskHigh, approver))
	fmt.Println()
}
