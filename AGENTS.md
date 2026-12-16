# AGENTS.md

Repository instructions for AI coding agents working in `roanbrasil/agentic-design-patterns`.

## Repository Overview

- `patterns/` — 50 framework-agnostic agentic design patterns across `integration/` (39), `cognitive/` (4), and `operations/` (7), plus architectural guides (`ARCHITECTURE-DESIGN-GUIDE.md`, `RAG-AND-CONTEXT-GUIDE.md`, `AGENTICOPS-GUIDE.md`, `PRODUCTION-PLAYBOOK.md`, `ZERO-TRUST-SECURITY-GUIDE.md`, `AI-THREAT-MODELING-GUIDE.md`, `GOVERNANCE-STANDARDS.md`, `FAILURE-MAP.md`, `FORCES.md`, `TRANSPORT.md`).
- `agent-driven-design/` — Conceptual framework (ADD: `Agent = Model + Harness`, `HDD vs LLMDD`, Fraud Agent reference system).
- `samples/` — Runnable pattern implementations in Python (`samples/python/`), Java, TypeScript, C#, Rust, and Go.
- `img/` — Excalidraw-style hand-drawn PNG diagrams following `img/visual-grammar.png`.

## Verification Commands

```bash
# Run full Python pattern test suite (offline, zero API keys required)
cd samples/python && python3 -m pytest tests/ -v

# Build all Go pattern packages
cd samples/go && go build ./...
```

## Conventions

1. **Pattern documents** must follow `patterns/_template.md` and include explicit **Forces** (`F1`–`F16`), **When to Avoid**, **Known Uses**, **Related Patterns**, and **Failure Modes Mitigated** (MAST / OWASP 2026).
2. **No ASCII diagrams** in pattern docs — embed Excalidraw-style PNGs from `img/` matching `img/visual-grammar.png`.
3. **Zero-API-key samples & tests:** Every new Python pattern sample must run cleanly offline (`python3 <category>/<pattern>.py`) and include deterministic `pytest` unit tests.
4. **Git commits:** Never add `Co-Authored-By` AI trailers to commit messages.
