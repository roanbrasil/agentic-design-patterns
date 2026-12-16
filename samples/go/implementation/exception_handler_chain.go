package implementation

import "fmt"

// ErrorClass categorizes agent execution failures for targeted recovery.
type ErrorClass string

const (
	ErrTransient ErrorClass = "transient"
	ErrSchema    ErrorClass = "schema"
	ErrPolicy    ErrorClass = "policy"
)

// ExceptionHandler handles a specific failure class or delegates to the next handler.
type ExceptionHandler func(errClass ErrorClass, detail string) (string, bool)

// HandleException traverses handlers in order until one recovers the failure.
func HandleException(errClass ErrorClass, detail string, chain []ExceptionHandler) string {
	for _, h := range chain {
		if outcome, handled := h(errClass, detail); handled {
			return outcome
		}
	}
	return "unhandled:" + detail
}

// RunExceptionHandlerChain demonstrates the Exception Handler Chain pattern.
func RunExceptionHandlerChain() {
	fmt.Println("=== Exception Handler Chain Pattern ===")
	chain := []ExceptionHandler{
		func(c ErrorClass, d string) (string, bool) {
			if c == ErrTransient {
				return "retry_with_backoff(" + d + ")", true
			}
			return "", false
		},
		func(c ErrorClass, d string) (string, bool) {
			if c == ErrSchema {
				return "fallback_repair_prompt(" + d + ")", true
			}
			return "", false
		},
		func(c ErrorClass, d string) (string, bool) {
			return "escalate_dead_letter(" + string(c) + ":" + d + ")", true
		},
	}

	fmt.Println(" ", HandleException(ErrTransient, "429 rate limit", chain))
	fmt.Println(" ", HandleException(ErrSchema, "invalid JSON", chain))
	fmt.Println(" ", HandleException(ErrPolicy, "blocked PII export", chain))
	fmt.Println()
}
