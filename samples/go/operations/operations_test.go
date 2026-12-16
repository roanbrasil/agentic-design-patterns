package operations

import "testing"

func TestHITL(t *testing.T) {
	if got := ExecuteWithHITL("read", RiskLow, func(string) bool { return false }); got != "executed:read" {
		t.Fatalf("unexpected low-risk result: %s", got)
	}
	if got := ExecuteWithHITL("delete", RiskHigh, func(string) bool { return false }); got != "rejected:delete" {
		t.Fatalf("expected high-risk rejection, got: %s", got)
	}
}

func TestResourceRouterAndBudget(t *testing.T) {
	r := NewResourceRouter(0.01)
	if _, tier, err := r.Invoke("hi", "simple"); err != nil || tier != "small-fast" {
		t.Fatalf("expected small-fast, got tier=%s err=%v", tier, err)
	}
	if _, tier, err := r.Invoke("hi", "simple"); err != nil || tier != "cache" {
		t.Fatalf("expected cache hit, got tier=%s err=%v", tier, err)
	}
	if _, _, err := r.Invoke("hard", "complex"); err == nil {
		t.Fatalf("expected budget exceeded error")
	}
}

func TestGoalMonitor(t *testing.T) {
	m := &GoalMonitor{MaxStalls: 2}
	if m.Check(1, 3) != "PROGRESSING" || m.Check(1, 3) != "PROGRESSING" || m.Check(1, 3) != "STALLED" {
		t.Fatalf("expected stall detection on 2nd non-progressing step")
	}
	if m.Check(3, 3) != "ACHIEVED" {
		t.Fatalf("expected ACHIEVED")
	}
}

func TestPrioritization(t *testing.T) {
	q := []PrioritizedTask{
		{ID: "low", Urgency: 1, Impact: 1},
		{ID: "high", Urgency: 5, Impact: 5},
		{ID: "dep", Urgency: 5, Impact: 5, DependsOn: "high"},
	}
	done := map[string]bool{}
	first, q, ok := PickNextTask(q, done)
	if !ok || first.ID != "high" {
		t.Fatalf("expected high first, got %s", first.ID)
	}
	done["high"] = true
	second, _, ok := PickNextTask(q, done)
	if !ok || second.ID != "dep" {
		t.Fatalf("expected dep second, got %s", second.ID)
	}
}

func TestAIGatewayAndPolicyAndUI(t *testing.T) {
	gw := NewAIGateway(map[string]float64{"t1": 0.02})
	out, prov, err := gw.Invoke("t1", "alice@example.com", true)
	if err != nil || prov != "failover-llm" || out == "failover-llm:alice@example.com" {
		t.Fatalf("unexpected gateway output: %s %s %v", out, prov, err)
	}

	if EvaluatePolicy("US", "EU", "read_order", 0) != DecisionDeny {
		t.Fatalf("expected cross-region deny")
	}
	if EvaluatePolicy("EU", "EU", "refund", 2000) != DecisionRequireHITL {
		t.Fatalf("expected HITL for high refund")
	}

	if ok, _ := ValidateDeclarativeUI("Card", "<script>x</script>"); ok {
		t.Fatalf("expected XSS block")
	}
	if ok, _ := ValidateDeclarativeUI("ApprovalForm", "Approve $500"); !ok {
		t.Fatalf("expected valid A2UI component")
	}
}
