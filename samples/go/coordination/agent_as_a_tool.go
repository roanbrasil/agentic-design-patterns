package coordination

import (
	"fmt"
	"strings"
)

// AgentTool encapsulates a specialist sub-agent behind a synchronous tool interface.
type AgentTool struct {
	Name   string
	Invoke func(input string) string
}

// RunAgentAsATool demonstrates Agent-as-a-Tool where the primary agent retains control.
func RunAgentAsATool() {
	fmt.Println("=== Agent-as-a-Tool Pattern ===")
	translate := AgentTool{
		Name:   "translate_agent",
		Invoke: func(in string) string { return "[pt-BR] " + in },
	}
	sqlAudit := AgentTool{
		Name: "sql_audit_agent",
		Invoke: func(in string) string {
			if strings.Contains(strings.ToUpper(in), "DROP") {
				return "UNSAFE"
			}
			return "SAFE_READ_ONLY"
		},
	}
	fmt.Println("  primary_agent (retains control) ->", translate.Invoke("Invoice approved"))
	fmt.Println("  primary_agent (retains control) ->", sqlAudit.Invoke("SELECT id FROM orders LIMIT 5"))
	fmt.Println()
}
