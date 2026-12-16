package com.agents.patterns.coordination;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;

/**
 * Pattern: Mediator
 * Centralizes communication between collaborating agents so participants
 * interact only through the mediator rather than holding direct references
 * to one another.
 */
public class Mediator {

    public record Envelope(String from, String to, String topic, String payload) {}

    private final Map<String, BiConsumer<Envelope, Mediator>> participants = new LinkedHashMap<>();
    private final List<Envelope> auditLog = new ArrayList<>();

    public void register(String agentId, BiConsumer<Envelope, Mediator> handler) {
        participants.put(agentId, handler);
    }

    /**
     * Routes a message from one agent to a specific target agent.
     */
    public void send(String from, String to, String topic, String payload) {
        BiConsumer<Envelope, Mediator> target = participants.get(to);
        if (target == null) {
            throw new IllegalArgumentException("Unknown target agent: " + to);
        }
        Envelope envelope = new Envelope(from, to, topic, payload);
        auditLog.add(envelope);
        target.accept(envelope, this);
    }

    /**
     * Broadcasts a message to all registered participants except the sender.
     */
    public void broadcast(String from, String topic, String payload) {
        for (Map.Entry<String, BiConsumer<Envelope, Mediator>> entry : participants.entrySet()) {
            if (!entry.getKey().equals(from)) {
                Envelope envelope = new Envelope(from, entry.getKey(), topic, payload);
                auditLog.add(envelope);
                entry.getValue().accept(envelope, this);
            }
        }
    }

    public List<Envelope> getAuditLog() {
        return List.copyOf(auditLog);
    }
}
