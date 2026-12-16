// Pattern: Exception Handler Chain
// Typed chain of responsibility for structured agent error recovery.

#[derive(Debug, PartialEq)]
enum ErrorClass {
    Transient,
    Schema,
    Policy,
}

fn handle_exception(err_class: ErrorClass, detail: &str) -> String {
    match err_class {
        ErrorClass::Transient => format!("retry_with_backoff({})", detail),
        ErrorClass::Schema => format!("fallback_repair_prompt({})", detail),
        ErrorClass::Policy => format!("escalate_dead_letter(policy:{})", detail),
    }
}

fn main() {
    println!("=== Exception Handler Chain Pattern ===\n");
    println!("  {}", handle_exception(ErrorClass::Transient, "429 rate limit"));
    println!("  {}", handle_exception(ErrorClass::Schema, "invalid JSON"));
    println!("  {}", handle_exception(ErrorClass::Policy, "blocked PII export"));
}
