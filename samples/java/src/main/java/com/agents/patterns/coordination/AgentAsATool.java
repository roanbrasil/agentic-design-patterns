package com.agents.patterns.coordination;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Pattern: Agent as a Tool
 * Wraps a specialist sub-agent behind a standard tool interface so a parent
 * agent can discover and invoke it uniformly alongside regular tools.
 */
public class AgentAsATool {

    public record ToolSpec(String name, String description, String inputSchema) {}

    public record AgentTool(ToolSpec spec, Function<String, String> executor) {
        public String invoke(String input) {
            return executor.apply(input);
        }
    }

    private final Map<String, AgentTool> tools = new LinkedHashMap<>();

    public void registerAgentTool(String name, String description, String inputSchema,
                                  Function<String, String> agentHandler) {
        tools.put(name, new AgentTool(new ToolSpec(name, description, inputSchema), agentHandler));
    }

    public List<ToolSpec> listToolSpecs() {
        return tools.values().stream().map(AgentTool::spec).toList();
    }

    public String invokeTool(String name, String input) {
        AgentTool tool = tools.get(name);
        if (tool == null) {
            throw new IllegalArgumentException("No agent-tool registered with name: " + name);
        }
        return tool.invoke(input);
    }
}
