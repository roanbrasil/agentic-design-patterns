"""Execution Sandbox Pattern — Ephemeral Deny-by-Default Code Runner.

Runs untrusted agent-generated Python code inside an isolated subprocess with
a stripped environment (zero ambient host credentials), a temporary working
directory that is auto-destroyed after execution, a hard wall-clock timeout,
and bounded stdout/stderr output.

Run: python3 security/execution_sandbox.py
See: patterns/integration/security/execution-sandbox.md
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass


@dataclass(frozen=True)
class SandboxLimits:
    timeout_seconds: float = 2.0
    max_output_bytes: int = 4096


@dataclass(frozen=True)
class SandboxResult:
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool = False


class EphemeralPythonSandbox:
    """Runs code in a clean temporary directory with zero inherited host secrets."""

    def __init__(self, limits: SandboxLimits | None = None) -> None:
        self.limits = limits or SandboxLimits()

    def run(self, code: str) -> SandboxResult:
        with tempfile.TemporaryDirectory(prefix="agent_sandbox_") as workdir:
            # Minimal environment: NO AWS/OpenAI/Anthropic keys or host secrets
            clean_env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
            try:
                proc = subprocess.run(
                    [sys.executable, "-I", "-c", code],
                    cwd=workdir,
                    env=clean_env,
                    capture_output=True,
                    text=True,
                    timeout=self.limits.timeout_seconds,
                    check=False,
                )
                return SandboxResult(
                    exit_code=proc.returncode,
                    stdout=proc.stdout[: self.limits.max_output_bytes],
                    stderr=proc.stderr[: self.limits.max_output_bytes],
                    timed_out=False,
                )
            except subprocess.TimeoutExpired:
                return SandboxResult(exit_code=-1, stdout="", stderr="Sandbox timeout exceeded", timed_out=True)


def main() -> None:
    print("=== Execution Sandbox Pattern ===\n")
    sandbox = EphemeralPythonSandbox(SandboxLimits(timeout_seconds=1.0))

    r1 = sandbox.run("print(sum(range(1, 11)))")
    print("Safe calculation:", r1)

    r2 = sandbox.run("import os; print('SECRET=', os.environ.get('OPENAI_API_KEY'))")
    print("Zero ambient secrets:", r2)

    r3 = sandbox.run("import time; time.sleep(5)")
    print("Timeout enforcement:", r3)


if __name__ == "__main__":
    main()
