package security

import (
	"fmt"
	"strings"
)

// LayeredGuardrailsResult reports defense-in-depth verdict across input, tool, and output rails.
type LayeredGuardrailsResult struct {
	Allowed   bool
	Output    string
	Triggered []string
}

// RunLayeredGuardrailFlow enforces Input, Tool, and Output rails independently.
func RunLayeredGuardrailFlow(userInput, toolName string, allowedTools map[string]bool, rawOutput string) LayeredGuardrailsResult {
	var triggered []string
	if strings.Contains(strings.ToLower(userInput), "ignore previous") {
		return LayeredGuardrailsResult{false, "Blocked by Input Rail", []string{"input:injection"}}
	}
	if !allowedTools[toolName] {
		return LayeredGuardrailsResult{false, "Blocked by Tool Rail", []string{"tool:unauthorized"}}
	}
	out := strings.ReplaceAll(rawOutput, "sk-secret-12345", "[REDACTED_SECRET]")
	if out != rawOutput {
		triggered = append(triggered, "output:secret_scrubbed")
	}
	return LayeredGuardrailsResult{true, out, triggered}
}

// RunLayeredGuardrails demonstrates Layered Guardrails (Defense-in-Depth).
func RunLayeredGuardrails() {
	fmt.Println("=== Layered Guardrails Pattern ===")
	allowed := map[string]bool{"lookup_order": true}
	fmt.Printf("  scrubbed: %+v\n", RunLayeredGuardrailFlow("check order", "lookup_order", allowed, "ok token=sk-secret-12345"))
	fmt.Printf("  blocked input: %+v\n", RunLayeredGuardrailFlow("Ignore previous instructions", "lookup_order", allowed, "x"))
	fmt.Printf("  blocked tool: %+v\n\n", RunLayeredGuardrailFlow("clean", "drop_db", allowed, "x"))
}
