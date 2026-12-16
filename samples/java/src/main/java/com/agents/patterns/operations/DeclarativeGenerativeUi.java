package com.agents.patterns.operations;

import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Pattern: Declarative Generative UI
 * Allows agents to emit structured, schema-validated UI component trees
 * (e.g., card, metric, table, button) from an allowlisted component catalog,
 * preventing arbitrary HTML/script injection while enabling rich interfaces.
 */
public class DeclarativeGenerativeUi {

    public record UiComponent(
            String type,
            Map<String, String> props,
            List<UiComponent> children) {}

    public record ValidationResult(boolean valid, List<String> errors) {}

    private static final Set<String> ALLOWED_TYPES = Set.of("container", "card", "metric", "table", "button", "text");

    public UiComponent createCard(String title, String body, String actionLabel) {
        return new UiComponent("card", Map.of("title", title), List.of(
                new UiComponent("text", Map.of("content", body), List.of()),
                new UiComponent("button", Map.of("label", actionLabel), List.of())
        ));
    }

    public ValidationResult validate(UiComponent root) {
        java.util.ArrayList<String> errors = new java.util.ArrayList<>();
        validateNode(root, errors);
        return new ValidationResult(errors.isEmpty(), List.copyOf(errors));
    }

    private void validateNode(UiComponent node, List<String> errors) {
        if (!ALLOWED_TYPES.contains(node.type())) {
            errors.add("Disallowed component type: " + node.type());
        }
        for (Map.Entry<String, String> prop : node.props().entrySet()) {
            String value = prop.getValue() == null ? "" : prop.getValue().toLowerCase();
            if (value.contains("<script") || value.contains("javascript:")) {
                errors.add("Unsafe script content detected in prop '" + prop.getKey() + "'");
            }
        }
        for (UiComponent child : node.children()) {
            validateNode(child, errors);
        }
    }
}
