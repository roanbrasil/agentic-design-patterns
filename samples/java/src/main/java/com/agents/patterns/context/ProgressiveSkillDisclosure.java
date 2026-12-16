package com.agents.patterns.context;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.LinkedHashSet;

/**
 * Pattern: Progressive Skill Disclosure
 * Exposes only lightweight skill metadata (name + brief summary) in the initial
 * prompt and loads full skill instructions on demand when activated, minimizing
 * prompt token overhead.
 */
public class ProgressiveSkillDisclosure {

    public record SkillMetadata(String name, String summary) {}

    public record SkillDefinition(String name, String summary, String fullInstructions, List<String> examples) {}

    private final Map<String, SkillDefinition> catalog = new LinkedHashMap<>();
    private final Set<String> activatedSkills = new LinkedHashSet<>();

    public void registerSkill(SkillDefinition skill) {
        catalog.put(skill.name(), skill);
    }

    /**
     * Returns only lightweight metadata for all registered skills (Stage 1).
     */
    public List<SkillMetadata> listCatalog() {
        return catalog.values().stream()
                .map(s -> new SkillMetadata(s.name(), s.summary()))
                .toList();
    }

    /**
     * Activates a skill and returns its full instructions (Stage 2).
     */
    public Optional<SkillDefinition> activateSkill(String name) {
        SkillDefinition skill = catalog.get(name);
        if (skill != null) {
            activatedSkills.add(name);
            return Optional.of(skill);
        }
        return Optional.empty();
    }

    /**
     * Builds the active context prompt: lightweight catalog plus full instructions
     * only for activated skills.
     */
    public String buildPromptContext() {
        StringBuilder sb = new StringBuilder("Available Skills:\n");
        for (SkillDefinition skill : catalog.values()) {
            sb.append("- ").append(skill.name()).append(": ").append(skill.summary()).append("\n");
        }
        if (!activatedSkills.isEmpty()) {
            sb.append("\nLoaded Skill Instructions:\n");
            for (String name : activatedSkills) {
                SkillDefinition skill = catalog.get(name);
                sb.append("## ").append(skill.name()).append("\n")
                        .append(skill.fullInstructions()).append("\n");
            }
        }
        return sb.toString();
    }

    public Set<String> getActivatedSkills() {
        return Set.copyOf(activatedSkills);
    }
}
