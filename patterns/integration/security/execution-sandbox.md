# Execution Sandbox

> Execute agent-generated code, shell commands, or untrusted tool payloads inside an ephemeral, deny-by-default isolation boundary with strict CPU/RAM/timeout/network caps and zero ambient host credentials.

**Category:** security
**Maturity:** ★★ Established
**EIP Analog:** No direct analog (OS/container security isolation boundary)

---

## Also Known As

Code Interpreter Sandbox, Ephemeral MicroVM, Isolated Tool Runner, Deny-by-Default Execution Environment (OWASP ASI05 mitigation).

---

## Problem

Modern coding, data-analysis, and automation agents generate and run arbitrary code (Python, Bash, SQL, JavaScript) to inspect files, transform data, and verify answers. Running LLM-generated code directly on the host machine or application container exposes the entire runtime: environment variables (`AWS_SECRET_ACCESS_KEY`, `OPENAI_API_KEY`), internal network metadata endpoints (`169.254.169.254`), and production filesystems become one prompt injection away from complete compromise — **Unexpected Code Execution / RCE (OWASP ASI05)**.

The core tension: how do you give agents the power of real code execution without turning every prompt injection or hallucinated command into a host compromise?

---

## Forces

- **F5 Blast radius / F7 Trust asymmetry** — treating every line of LLM-generated code as untrusted prevents secret exfiltration, lateral movement, and host corruption (F5, F7).
- **F1 Latency vs. F5 Blast radius** — stronger isolation (Firecracker microVMs, gVisor, fresh containers) adds cold-start latency (50–500ms) compared to in-process `exec()` (F1), so pre-warmed sandbox pools are used in production.
- **F11 Operational complexity** — managing ephemeral container/microVM lifecycles, artifact staging, and egress allowlists adds infrastructure overhead (F11).

---

## Solution

Wrap all code/shell execution tools behind a **Sandbox Controller** that enforces five non-negotiable isolation invariants:

1. **Ephemeral Compute Boundary:** Spin up (or claim from a warm pool) an isolated microVM, gVisor container, or WASM runtime per task/session, and destroy it immediately upon completion.
2. **Zero Ambient Credentials:** Never mount host secrets, cloud IAM metadata, or `.env` files into the sandbox. If an authorized external call is required, route it through a scoped host-side proxy.
3. **Network Deny-by-Default:** Disable outbound internet and internal VPC access by default; allow only explicit, audited domains when required.
4. **Strict Resource Caps:** Enforce hard CPU, memory, disk quota, process-count (`pids_limit`), and wall-clock timeout limits to stop fork bombs and infinite loops.
5. **Typed I/O Marshaling:** Pass only explicitly staged input files in, and return only bounded `stdout`, `stderr`, `exit_code`, and declared output artifacts.

---

## Diagram

![Execution Sandbox — Agent sends untrusted code to Sandbox Controller enforcing CPU/RAM/timeout/no-net limits inside an ephemeral deny-by-default sandbox blocking access to host FS, secrets, and internet](../../../img/execution-sandbox.png)

---

## Participants

| Participant | Role |
|---|---|
| **Agent** | Generates candidate code or commands to solve a subtask |
| **Sandbox Controller** | Validates limits, allocates an ephemeral sandbox, enforces timeouts, and destroys the instance |
| **Ephemeral Sandbox** | Isolated runtime (Firecracker / gVisor / Docker / WASM) with read-only rootfs and zero host secrets |
| **Artifact Channel** | Bounded, sanitized pipe returning `stdout`, `stderr`, `exit_code`, and output files |

---

## Consequences

**Benefits:**
- ✅ Contains prompt-injected RCE and hallucinated destructive commands (`rm -rf`, `curl | sh`) completely inside a disposable boundary
- ✅ Prevents credential exfiltration by removing ambient secrets from the execution environment
- ✅ Hard resource caps prevent runaway agent loops from starving host infrastructure

**Trade-offs:**
- ❌ Cold-start latency unless backed by a warm sandbox pool (F1)
- ❌ Operational overhead of sandbox runtime management and image patching (F11)
- ❌ Stateful multi-step coding workflows must persist workspace files explicitly between sandbox invocations

---

## When to Avoid

- **Purely deterministic, parameterized API tools** where the agent never generates arbitrary code or shell commands (use [Least-Privilege Tool Scope](least-privilege-tool-scope.md) and typed schemas instead).

---

## Implementation

Runnable implementation: [samples/python/security/execution_sandbox.py](../../../samples/python/security/execution_sandbox.py)

```python
@dataclass(frozen=True)
class SandboxLimits:
    timeout_seconds: float = 2.0
    max_output_bytes: int = 4096
    allow_network: bool = False
```

---

## Known Uses

- **[Sandbox Coding Agent Lab](https://github.com/roanbrasil/sandbox-coding-agent-lab)** — hands-on isolation lab demonstrating coding-agent sandboxing with `bubblewrap` and Docker Compose.
- **E2B / Modal / Daytona / Fly Machines** — Firecracker microVM and container sandboxes purpose-built for AI agent code execution.
- **OpenAI Code Interpreter / Anthropic Code Execution** — ephemeral, network-isolated sandboxes with strict memory and timeout caps.
- **Claude Code / Cursor / GitHub Copilot Workspace** — OS-level / container sandboxing for agentic terminal commands.

---

## Related Patterns

- *complements* [Least-Privilege Tool Scope](least-privilege-tool-scope.md) — Tool Scope limits *which* tools exist; Execution Sandbox contains *what arbitrary code inside a tool can touch*.
- *complements* [Trust Boundary](trust-boundary.md) — marks the hard perimeter between untrusted agent-generated code and trusted host services.
- *complements* [Human-in-the-Loop](../../operations/human-in-the-loop.md) — require human approval whenever a command must run outside the sandbox.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (OWASP Agentic Top 10 2026):

| Failure Mode | How Execution Sandbox mitigates it |
|---|---|
| **ASI05** Unexpected Code Execution (RCE) | Contains arbitrary code inside a disposable, deny-by-default isolation boundary |
| **ASI02** Tool Misuse & Exploitation | Prevents shell/code tools from accessing host credentials, internal VPCs, or production disks |
| **ASI08** Cascading Failures | Hard CPU/RAM/timeout limits stop runaway scripts from taking down shared infrastructure |

---

## References

- OWASP (2026). *OWASP Top 10 for Agentic Applications — ASI05: Unexpected Code Execution.*
- Firecracker MicroVM — `firecracker-microvm.github.io`; gVisor — `gvisor.dev`.
