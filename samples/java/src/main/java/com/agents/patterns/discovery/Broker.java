package com.agents.patterns.discovery;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.function.Function;

/**
 * Pattern: Broker
 * Decouples task requesters from specialist agents. The broker maintains
 * agent registrations with capabilities and cost/latency metadata, selecting
 * the best matching agent to fulfill each incoming request.
 */
public class Broker {

    public record RegisteredAgent(
            String id,
            String capability,
            double costPerCall,
            Function<String, String> handler) {}

    public record BrokerResponse(String agentId, String result, double cost) {}

    private final List<RegisteredAgent> agents = new ArrayList<>();

    public void register(RegisteredAgent agent) {
        agents.add(agent);
    }

    /**
     * Dispatches a request to the lowest-cost agent matching the requested capability.
     */
    public BrokerResponse dispatch(String capability, String payload) {
        RegisteredAgent selected = selectBest(capability)
                .orElseThrow(() -> new IllegalStateException(
                        "No agent registered for capability: " + capability));
        String result = selected.handler().apply(payload);
        return new BrokerResponse(selected.id(), result, selected.costPerCall());
    }

    public Optional<RegisteredAgent> selectBest(String capability) {
        return agents.stream()
                .filter(a -> a.capability().equalsIgnoreCase(capability))
                .min(Comparator.comparingDouble(RegisteredAgent::costPerCall));
    }

    public List<RegisteredAgent> listAgents() {
        return List.copyOf(agents);
    }
}
