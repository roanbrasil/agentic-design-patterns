package com.agents.patterns.implementation;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.Function;
import java.util.function.Predicate;

/**
 * Pattern: Exception Handler Chain
 * Processes agent execution failures through an ordered chain of specialized
 * recovery handlers (e.g., retry transient errors, degrade on rate limits,
 * escalate fatal faults).
 */
public class ExceptionHandlerChain {

    public record RecoveryHandler(
            String name,
            Predicate<Throwable> canHandle,
            Function<Throwable, String> recover) {}

    public record RecoveryResult(boolean recovered, String handlerName, String output) {}

    private final List<RecoveryHandler> handlers = new ArrayList<>();

    public ExceptionHandlerChain addHandler(
            String name,
            Predicate<Throwable> canHandle,
            Function<Throwable, String> recover) {
        handlers.add(new RecoveryHandler(name, canHandle, recover));
        return this;
    }

    public Optional<RecoveryResult> handle(Throwable error) {
        for (RecoveryHandler handler : handlers) {
            if (handler.canHandle().test(error)) {
                return Optional.of(new RecoveryResult(true, handler.name(), handler.recover().apply(error)));
            }
        }
        return Optional.empty();
    }
}
