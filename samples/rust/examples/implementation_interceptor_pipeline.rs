// Pattern: Interceptor / Middleware Pipeline
// Composable Harness lifecycle hooks around model and tool calls.

struct InvocationCtx {
    target: String,
    payload: String,
    blocked: bool,
    events: Vec<String>,
}

fn run_pipeline(ctx: &mut InvocationCtx) -> String {
    ctx.events.push(format!("before:{}", ctx.target));
    if ctx.payload.to_uppercase().contains("DROP TABLE") {
        ctx.blocked = true;
        ctx.events.push("blocked:guardrail".to_string());
        ctx.events.push(format!("after:{}", ctx.target));
        return "BLOCKED: unsafe SQL".to_string();
    }
    ctx.payload = ctx.payload.replace("123-45-6789", "[REDACTED_SSN]");
    let out = format!("ok:{}", ctx.payload);
    ctx.events.push(format!("after:{}", ctx.target));
    out
}

fn main() {
    println!("=== Interceptor / Middleware Pipeline Pattern ===\n");
    let mut c1 = InvocationCtx {
        target: "db_tool".into(),
        payload: "lookup SSN 123-45-6789".into(),
        blocked: false,
        events: vec![],
    };
    println!("  safe: {} | trace={:?}", run_pipeline(&mut c1), c1.events);

    let mut c2 = InvocationCtx {
        target: "db_tool".into(),
        payload: "DROP TABLE users;".into(),
        blocked: false,
        events: vec![],
    };
    println!("  blocked: {} | trace={:?}", run_pipeline(&mut c2), c2.events);
}
