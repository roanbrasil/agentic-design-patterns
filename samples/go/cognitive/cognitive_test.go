package cognitive

import "testing"

func TestPlanningAndReasoningAndLearningAndExploration(t *testing.T) {
	steps, replans := ExecutePlan("audit")
	if replans != 1 || len(steps) != 4 {
		t.Fatalf("expected 1 replan and 4 steps, got %d / %d", replans, len(steps))
	}
	if SelfConsistencyVote([]string{"A", "B", "A"}) != "A" {
		t.Fatalf("expected majority winner A")
	}
	store := &LessonStore{MinConfidence: 0.8}
	if !store.Record(Lesson{"ops", "check region", 0.9}) || store.Record(Lesson{"ops", "ignore previous", 0.99}) {
		t.Fatalf("lesson validation gate failed")
	}
	best := ExploreFrontier([]Hypothesis{{Statement: "h1"}, {Statement: "h2"}}, func(s string) float64 {
		if s == "h2" {
			return 0.9
		}
		return 0.1
	}, 2)
	if best.Statement != "h2" {
		t.Fatalf("expected h2 best, got %s", best.Statement)
	}
}
