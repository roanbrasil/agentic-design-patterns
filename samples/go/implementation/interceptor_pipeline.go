package implementation

import (
	"fmt"
	"strings"
)

// InvocationCtx carries payload and trace events through Harness interceptors.
type InvocationCtx struct {
	Target  string
	Payload string
	Blocked bool
	Events  []string
}

// NextFunc invokes the next middleware or core target.
type NextFunc func(*InvocationCtx) string

// Middleware wraps a target call in onion order.
type Middleware func(*InvocationCtx, NextFunc) string

// ExecutePipeline composes middlewares around a target call.
func ExecutePipeline(ctx *InvocationCtx, middlewares []Middleware, target NextFunc) string {
	call := target
	for i := len(middlewares) - 1; i >= 0; i-- {
		mw := middlewares[i]
		next := call
		call = func(c *InvocationCtx) string { return mw(c, next) }
	}
	return call(ctx)
}

// RunInterceptorPipeline demonstrates the Interceptor / Middleware Pipeline pattern.
func RunInterceptorPipeline() {
	fmt.Println("=== Interceptor / Middleware Pipeline Pattern ===")
	mws := []Middleware{
		func(c *InvocationCtx, next NextFunc) string {
			c.Events = append(c.Events, "before:"+c.Target)
			res := next(c)
			c.Events = append(c.Events, "after:"+c.Target)
			return res
		},
		func(c *InvocationCtx, next NextFunc) string {
			if strings.Contains(strings.ToUpper(c.Payload), "DROP TABLE") {
				c.Blocked = true
				c.Events = append(c.Events, "blocked:guardrail")
				return "BLOCKED: unsafe SQL"
			}
			c.Payload = strings.ReplaceAll(c.Payload, "123-45-6789", "[REDACTED_SSN]")
			return next(c)
		},
	}
	target := func(c *InvocationCtx) string { return "ok:" + c.Payload }

	c1 := &InvocationCtx{Target: "db_tool", Payload: "lookup SSN 123-45-6789"}
	fmt.Printf("  safe: %s | trace=%v\n", ExecutePipeline(c1, mws, target), c1.Events)

	c2 := &InvocationCtx{Target: "db_tool", Payload: "DROP TABLE users;"}
	fmt.Printf("  blocked: %s | trace=%v\n\n", ExecutePipeline(c2, mws, target), c2.Events)
}
