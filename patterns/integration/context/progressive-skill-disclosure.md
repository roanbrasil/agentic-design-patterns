# Progressive Skill & Tool Disclosure

> Expose only a lightweight index of available skills and tools in the initial prompt and lazy-load full tool schemas, instructions, and resources on demand — cutting prompt token bloat and dramatically improving tool-selection accuracy.

**Category:** context
**Maturity:** ★★ Established
**EIP Analog:** Claim Check / Lazy Load (schema & capability loading)

---

## Also Known As

Lazy Tool Loading, Dynamic Skill Loading, Deferred Tool Search (MCP), Progressive Context Disclosure (`SKILL.md` pattern).

---

## Problem

Enterprise agents routinely connect to 5–15 MCP servers exposing 50–200+ tools and dozens of domain playbooks. Injecting every full JSON tool schema and instruction block into the system prompt on turn 1 causes three immediate failures: (1) massive fixed token overhead (10k–40k+ tokens per call before the user even speaks), (2) tool-selection confusion where the model picks wrong or overlapping tools, and (3) **context pollution (F13)** that crowds out actual task reasoning.

The core tension: how do you give an agent access to a large catalog of tools and specialized skills without paying the token cost and accuracy penalty of loading all of them upfront?

---

## Forces

- **F3 Token cost / F4 Answer quality vs. F1 Latency** — lazy-loading schemas slashes input tokens by 80–95% (F3) and sharpens tool selection (F4), at the cost of one lightweight discovery/load step when a skill is first needed (F1).
- **F13 Context pollution** — keeping unused schemas and instructions out of the active window prevents distraction and error fixation (F13).
- **F5 Blast radius** — combining progressive disclosure with [Least-Privilege Tool Scope](../security/least-privilege-tool-scope.md) ensures an agent can only discover and load skills authorized for its role (F5).

---

## Solution

Split capability exposure into **three progressive tiers** managed by the Harness:

1. **Tier 1 — Lightweight Index (Always Loaded):** Inject only `(name, one_line_description)` for each authorized skill/tool group (~15–30 tokens per entry).
2. **Tier 2 — On-Demand Schema / Skill Load:** When the task matches a capability, the Agent calls a lightweight `load_skill(name)` / `search_tools(query)` meta-tool (or the Harness loads it automatically via semantic routing), injecting *only* the full instructions and typed JSON schemas for that specific skill.
3. **Tier 3 — Auxiliary References & Scripts (Loaded Only If Needed):** Deep reference docs (`references/`), static templates (`assets/`), and deterministic executable scripts (`scripts/*.sh`, `scripts/*.py`) remain on disk/MCP Resources and are read or executed only when a specific subtask requires them.

### The `agentskills.io` (`SKILL.md`) Open Specification
The portable Agent Skills standard (`agentskills.io`, supported across Claude Code, Codex, Cursor, Gemini/Antigravity, and Copilot) codifies progressive disclosure via a strict directory layout and YAML frontmatter:

```text
my-skill/
├── SKILL.md           # YAML frontmatter + concise instructions (<500 lines / ~5,000 tokens)
├── scripts/           # Deterministic bash/python/node helpers the agent invokes instead of guessing
├── references/        # Deep specs/docs loaded on demand
└── assets/            # Static templates, schemas, or boilerplate
```

| Frontmatter Field | Constraint | Purpose |
|---|---|---|
| `name` *(required)* | **Max 64 chars**, lowercase `a-z0-9-` | Unique identifier matching directory name |
| `description` *(required)* | **Max 1024 chars** | Only text scanned at Discovery (~100 tokens/skill); must clearly state *what* it does and *when* to trigger |
| `compatibility` *(optional)* | **Max 500 chars** | Required runtime/CLI/network dependencies |
| `allowed-tools` *(optional)* | Space-separated tool list | Pre-approved tool scope for the skill |

**Markdown + Shell Scripts (`SKILL.md` + `scripts/`):** Instead of asking the LLM to regenerate complex `jq`/`awk`/API/PDF commands from scratch on every run, bundle tested, deterministic shell or Python scripts in `scripts/` and instruct the agent in `SKILL.md` *when* and *how* to call them. The LLM handles intent and orchestration; the script guarantees deterministic execution (and can be unit-tested in CI and run inside an [Execution Sandbox](../security/execution-sandbox.md)).

### Complementary Standard: `AGENTS.md` (Linux Foundation / AAIF)
While `SKILL.md` packages **reusable task workflows**, **`AGENTS.md`** (governed under the Linux Foundation's AAIF) is a **"README for agents"** providing repo-level build/test commands, conventions, and module boundaries via cascading directory scope (`~/.agents/AGENTS.md` → repo root → subdirectory `AGENTS.md`). Best practice: keep `AGENTS.md` minimal — never duplicate rules that a linter, compiler, or CI check already enforces deterministically.

---

## Diagram

![Progressive Skill & Tool Disclosure — Full Skill & Tool Catalog stays outside the prompt; Agent sees a lightweight index and lazy-loads exact schemas and instructions on demand through the Harness Skill & Schema Loader](../../../img/progressive-skill-disclosure.png)

---

## Participants

| Participant | Role |
|---|---|
| **Full Skill & Tool Catalog** | External registry of full `SKILL.md` playbooks, MCP tool schemas, and reference resources |
| **Lightweight Index** | Compact manifest of `(name, summary)` injected into the base system prompt |
| **Skill & Schema Loader (Harness)** | Searches/fetches authorized full definitions on demand and binds them into the active session |
| **Agent** | Inspects the index, requests only relevant skills/tools, and executes with a clean context window |

---

## Consequences

**Benefits:**
- ✅ Cuts fixed system-prompt token overhead by 80–95% on large MCP/tool deployments
- ✅ Measurably improves tool-selection accuracy by presenting 3–8 relevant tools instead of 100+
- ✅ Scales cleanly to hundreds of modular team-maintained skills (`SKILL.md`)

**Trade-offs:**
- ❌ Adds one extra discovery/load round-trip when a new skill is activated (F1)
- ❌ Poorly written 1-line index descriptions can cause the agent to miss a relevant skill

---

## When to Avoid

- **Small agents with ≤ 8 simple tools** where loading all schemas upfront costs <1,500 tokens and avoids an extra round-trip.

---

## Implementation

Runnable implementation: [samples/python/context/progressive_skill_disclosure.py](../../../samples/python/context/progressive_skill_disclosure.py)

```python
loader = SkillRegistry(skills)
index = loader.lightweight_index()       # Always in system prompt (tiny)
full_skill = loader.load("sql_audit")    # Lazy-loaded only when needed
```

---

## Known Uses

- **[Engineer-Grade Agent Skills](https://github.com/roanbrasil/engineer-grade-agent-skills)** — production-grade polyglot `SKILL.md` catalog designed for progressive disclosure.
- **Claude Code / Anthropic Skills / Antigravity Skills** — three-tier progressive disclosure (`metadata → SKILL.md → references/`).
- **MCP Deferred Tool Search** — dynamic tool discovery avoiding full schema dumps for large MCP server fleets.

---

## Related Patterns

- *complements* [Tool Provider](tool-provider.md) — Tool Provider defines the MCP invocation contract; Progressive Disclosure controls *when* schemas enter context.
- *complements* [Context Compaction & Handoff Filter](context-compaction.md) — evicts previously loaded skills once a subtask completes.
- *protected-by* [Least-Privilege Tool Scope](../security/least-privilege-tool-scope.md) — filters the index so unauthorized skills are never even visible.

---

## Failure Modes Mitigated

Per [FAILURE-MAP.md](../../FAILURE-MAP.md) (MAST, Cemri et al. 2025):

| MAST Failure Mode | How Progressive Skill & Tool Disclosure mitigates it |
|---|---|
| **FM-1.1** Disobey task specification | Loading exact domain `SKILL.md` instructions on demand keeps specifications fresh in active attention |
| **FM-1.4** Loss of conversation history / context | Eliminating 20k+ tokens of unused tool schemas preserves context window for real task state |
| **FM-2.6** Reasoning–action mismatch | Narrowing active tool schemas reduces hallucinated tool names and mismatched arguments |

---

## References

- Agent Skills Open Specification — `agentskills.io` (`SKILL.md` standard).
- `AGENTS.md` Specification — Linux Foundation Agentic AI Foundation (AAIF), `agents.md`.
- Anthropic (2025). *Building Agents with Skills & Progressive Disclosure.*
- [Engineer-Grade Agent Skills](https://github.com/roanbrasil/engineer-grade-agent-skills).
- Model Context Protocol (2025–2026). *Dynamic Tool Discovery.*
