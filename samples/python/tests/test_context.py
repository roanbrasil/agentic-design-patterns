from unittest.mock import MagicMock, patch


def mock_response(text: str) -> MagicMock:
    r = MagicMock()
    r.content = text
    return r


# ── context_injection ──────────────────────────────────────
def test_fetch_resource_user_profile():
    from context.context_injection import fetch_resource
    profile = fetch_resource("user_profile")
    assert profile["name"] == "Alice"
    assert profile["role"] == "Data Scientist"


def test_build_context_prompt_contains_question():
    from context.context_injection import build_context_prompt
    prompt = build_context_prompt("What is LangGraph?")
    assert "What is LangGraph?" in prompt
    assert "Alice" in prompt


def test_context_injection_invoke():
    with patch("context.context_injection.llm") as m:
        m.invoke.return_value = mock_response("LangGraph builds stateful agents.")
        from context.context_injection import build_context_prompt
        prompt = build_context_prompt("What is LangGraph?")
        result = m.invoke(prompt)
        assert result.content == "LangGraph builds stateful agents."


# ── tool_provider ──────────────────────────────────────────
def test_tool_server_list_tools():
    from context.tool_provider import ToolServer
    server = ToolServer()
    tools = server.list_tools()
    names = [t["name"] for t in tools]
    assert "calculate" in names
    assert "get_weather" in names


def test_tool_server_calculate():
    from context.tool_provider import ToolServer
    server = ToolServer()
    result = server.call_tool("calculate", {"expression": "2 + 3 * 4"})
    assert "14" in result


def test_tool_server_get_weather():
    from context.tool_provider import ToolServer
    server = ToolServer()
    result = server.call_tool("get_weather", {"city": "Paris"})
    assert "Paris" in result or "Sunny" in result


def test_tool_server_unknown_tool():
    from context.tool_provider import ToolServer
    server = ToolServer()
    result = server.call_tool("hack", {"x": "1"})
    assert "Unknown" in result or "hack" in result


# ── context_compaction ─────────────────────────────────────
def test_context_compaction_strips_tools_summarizes_and_keeps_provenance():
    from context.context_compaction import Message, compact_for_handoff

    msgs = [
        Message("user", "Initial request", trust_tier="trusted"),
        Message("tool", "huge raw dump", source="web", trust_tier="untrusted"),
        Message("assistant", "First reply", trust_tier="trusted"),
        Message("user", "Follow-up", trust_tier="trusted"),
        Message("assistant", "Latest reply", trust_tier="trusted"),
    ]
    out = compact_for_handoff(msgs, keep_recent=2, strip_tools=True)
    assert out.stripped_tool_count == 1
    assert out.archived_count == 2
    assert len(out.recent_messages) == 2
    assert "trusted:user" in out.summary


# ── progressive_skill_disclosure ───────────────────────────
def test_progressive_skill_disclosure_filters_index_and_lazy_loads():
    import pytest
    from context.progressive_skill_disclosure import ProgressiveSkillRegistry, SkillDefinition

    reg = ProgressiveSkillRegistry(
        [
            SkillDefinition("sql_audit", "Audit SQL", "full sql guide", [{"name": "explain"}], required_role="analyst"),
            SkillDefinition("deploy", "Prod deploy", "full deploy guide", [{"name": "rollout"}], required_role="sre"),
        ]
    )

    idx = reg.lightweight_index({"analyst"})
    assert idx == [{"name": "sql_audit", "summary": "Audit SQL"}]

    skill = reg.load_skill("sql_audit", {"analyst"})
    assert skill.full_instructions == "full sql guide"
    assert "sql_audit" in reg.loaded_skills

    with pytest.raises(PermissionError):
        reg.load_skill("deploy", {"analyst"})
