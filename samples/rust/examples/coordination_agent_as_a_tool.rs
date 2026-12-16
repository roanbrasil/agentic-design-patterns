// Pattern: Agent-as-a-Tool
// Encapsulates specialist sub-agents as synchronous tools without transferring conversation control.

fn translate_agent_tool(text: &str) -> String {
    format!("[pt-BR] {}", text)
}

fn sql_audit_agent_tool(query: &str) -> &'static str {
    if query.to_uppercase().contains("DROP") {
        "UNSAFE"
    } else {
        "SAFE_READ_ONLY"
    }
}

fn main() {
    println!("=== Agent-as-a-Tool Pattern ===\n");
    println!("  primary_agent (retains control) -> {}", translate_agent_tool("Invoice approved"));
    println!("  primary_agent (retains control) -> {}", sql_audit_agent_tool("SELECT id FROM orders LIMIT 5"));
}
