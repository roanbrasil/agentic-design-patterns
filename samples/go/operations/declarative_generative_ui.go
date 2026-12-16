package operations

import (
	"fmt"
	"strings"
)

// ValidateDeclarativeUI checks A2UI/AG-UI JSON against a closed component catalog and blocks XSS.
func ValidateDeclarativeUI(component, body string) (bool, string) {
	allowed := map[string]bool{"Card": true, "ApprovalForm": true, "MetricBadge": true}
	if !allowed[component] {
		return false, "text_fallback: unknown component " + component
	}
	if strings.Contains(strings.ToLower(body), "<script") {
		return false, "text_fallback: XSS blocked"
	}
	return true, "native_ui:" + component + "(" + body + ")"
}

// RunDeclarativeGenerativeUI demonstrates Declarative Generative UI (A2UI / AG-UI).
func RunDeclarativeGenerativeUI() {
	fmt.Println("=== Declarative Generative UI Pattern (A2UI / AG-UI) ===")
	ok1, r1 := ValidateDeclarativeUI("ApprovalForm", "Approve refund $2,500")
	ok2, r2 := ValidateDeclarativeUI("Card", "<script>alert(1)</script>")
	ok3, r3 := ValidateDeclarativeUI("RawHtmlBlock", "<b>hi</b>")
	fmt.Printf("  valid=%v -> %s\n  xss=%v -> %s\n  unknown=%v -> %s\n\n", ok1, r1, ok2, r2, ok3, r3)
}
