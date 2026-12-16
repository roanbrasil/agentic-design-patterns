"""Progressive Skill & Tool Disclosure Pattern — Lazy Schema & Skill Loading.

Exposes only a compact (name, 1-line summary) index to the Agent upfront and
lazy-loads full skill instructions and typed tool schemas on demand, cutting
prompt token bloat and enforcing least-privilege visibility.

Run: python3 context/progressive_skill_disclosure.py
See: patterns/integration/context/progressive-skill-disclosure.md
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SkillDefinition:
    name: str
    summary: str
    full_instructions: str
    tool_schemas: list[dict]
    required_role: str = "general"


class ProgressiveSkillRegistry:
    """Three-tier skill registry: lightweight index upfront, full schema on demand."""

    def __init__(self, skills: list[SkillDefinition]) -> None:
        self._skills = {s.name: s for s in skills}
        self.loaded_skills: set[str] = set()

    def lightweight_index(self, actor_roles: set[str]) -> list[dict[str, str]]:
        """Return only (name, summary) for skills the actor is authorized to see."""
        return [
            {"name": s.name, "summary": s.summary}
            for s in self._skills.values()
            if s.required_role in actor_roles
        ]

    def load_skill(self, name: str, actor_roles: set[str]) -> SkillDefinition:
        skill = self._skills.get(name)
        if skill is None:
            raise KeyError(f"Unknown skill: {name}")
        if skill.required_role not in actor_roles:
            raise PermissionError(f"Actor lacks role {skill.required_role!r} for skill {name!r}")
        self.loaded_skills.add(name)
        return skill


def main() -> None:
    print("=== Progressive Skill & Tool Disclosure ===\n")
    registry = ProgressiveSkillRegistry(
        [
            SkillDefinition(
                name="sql_audit",
                summary="Validate read-only SQL queries against policy",
                full_instructions="Full 1,500-token SQL audit playbook...",
                tool_schemas=[{"name": "explain_sql", "params": {"query": "str"}}],
                required_role="analyst",
            ),
            SkillDefinition(
                name="prod_deploy",
                summary="Trigger blue-green production rollout",
                full_instructions="Full 2,000-token release checklist...",
                tool_schemas=[{"name": "deploy_service", "params": {"tag": "str"}}],
                required_role="sre",
            ),
        ]
    )

    roles = {"analyst"}
    print("Tier 1 (lightweight index for analyst):", registry.lightweight_index(roles))
    loaded = registry.load_skill("sql_audit", roles)
    print("Tier 2 (lazy-loaded skill):", loaded.name, "schemas=", loaded.tool_schemas)


if __name__ == "__main__":
    main()
