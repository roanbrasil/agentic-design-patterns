package com.agents.patterns.implementation;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Supplier;

/**
 * Pattern: Idempotent Agent
 * Ensures retrying an agent request with the same idempotency key does not
 * re-execute side effects, returning the previously stored result instead.
 */
public class IdempotentAgent {

    public record ExecutionResult(String idempotencyKey, String value, boolean cached) {}

    private final Map<String, String> completedResults = new ConcurrentHashMap<>();

    public ExecutionResult execute(String idempotencyKey, Supplier<String> action) {
        if (idempotencyKey == null || idempotencyKey.isBlank()) {
            throw new IllegalArgumentException("idempotencyKey must not be blank");
        }
        String existing = completedResults.get(idempotencyKey);
        if (existing != null) {
            return new ExecutionResult(idempotencyKey, existing, true);
        }
        String computed = action.get();
        String raceWinner = completedResults.putIfAbsent(idempotencyKey, computed);
        if (raceWinner != null) {
            return new ExecutionResult(idempotencyKey, raceWinner, true);
        }
        return new ExecutionResult(idempotencyKey, computed, false);
    }

    public boolean hasExecuted(String idempotencyKey) {
        return completedResults.containsKey(idempotencyKey);
    }
}
