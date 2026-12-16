package com.agents.patterns.security;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * Pattern: Layered Guardrails
 * Applies defense-in-depth validation across ordered guardrail layers
 * (e.g., length bounds, prompt-injection filter, PII redaction/blocking).
 * Any layer can block execution immediately while preserving a trace of
 * all evaluated layers.
 */
public class LayeredGuardrails {

    public record LayerDecision(boolean allowed, String reason) {
        public static LayerDecision allow() {
            return new LayerDecision(true, "OK");
        }

        public static LayerDecision block(String reason) {
            return new LayerDecision(false, reason);
        }
    }

    public record GuardrailLayer(String name, Function<String, LayerDecision> evaluator) {}

    public record GuardrailResult(boolean allowed, String blockedByLayer, String reason, List<String> evaluatedLayers) {}

    private final List<GuardrailLayer> layers = new ArrayList<>();

    public LayeredGuardrails addLayer(String name, Function<String, LayerDecision> evaluator) {
        layers.add(new GuardrailLayer(name, evaluator));
        return this;
    }

    public GuardrailResult evaluate(String content) {
        List<String> evaluated = new ArrayList<>();
        for (GuardrailLayer layer : layers) {
            evaluated.add(layer.name());
            LayerDecision decision = layer.evaluator().apply(content);
            if (!decision.allowed()) {
                return new GuardrailResult(false, layer.name(), decision.reason(), List.copyOf(evaluated));
            }
        }
        return new GuardrailResult(true, null, "Passed all layers", List.copyOf(evaluated));
    }
}
