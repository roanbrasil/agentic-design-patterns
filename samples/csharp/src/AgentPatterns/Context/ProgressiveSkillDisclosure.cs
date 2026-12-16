namespace AgentPatterns.Context;

public record SkillMetadata(string Name, string Description, IReadOnlyList<string> Keywords);

public record SkillDefinition(
    SkillMetadata Metadata,
    string Instructions,
    IReadOnlyDictionary<string, string> Resources);

/// <summary>
/// Progressive Skill Disclosure pattern: exposes only lightweight skill metadata
/// initially (Tier 1), loads full instructions on demand (Tier 2), and fetches
/// detailed reference resources only when explicitly requested (Tier 3).
/// </summary>
public class ProgressiveSkillRegistry
{
    private readonly Dictionary<string, SkillDefinition> _skills = new(StringComparer.OrdinalIgnoreCase);

    public void Register(SkillDefinition skill) => _skills[skill.Metadata.Name] = skill;

    /// <summary>Tier 1: Lightweight catalog metadata only.</summary>
    public IReadOnlyList<SkillMetadata> ListCatalog() =>
        _skills.Values.Select(s => s.Metadata).ToList();

    /// <summary>Tier 1 matching: find relevant skills by query keywords without loading full instructions.</summary>
    public IReadOnlyList<SkillMetadata> MatchSkills(string query)
    {
        var lower = query.ToLowerInvariant();
        return _skills.Values
            .Where(s => s.Metadata.Keywords.Any(k => lower.Contains(k, StringComparison.OrdinalIgnoreCase))
                        || lower.Contains(s.Metadata.Name, StringComparison.OrdinalIgnoreCase))
            .Select(s => s.Metadata)
            .ToList();
    }

    /// <summary>Tier 2: Load full skill instructions on demand.</summary>
    public string LoadInstructions(string skillName)
    {
        if (!_skills.TryGetValue(skillName, out var skill))
            throw new KeyNotFoundException($"Skill '{skillName}' not found.");
        return skill.Instructions;
    }

    /// <summary>Tier 3: Load a specific reference resource on demand.</summary>
    public string LoadResource(string skillName, string resourceKey)
    {
        if (!_skills.TryGetValue(skillName, out var skill))
            throw new KeyNotFoundException($"Skill '{skillName}' not found.");
        if (!skill.Resources.TryGetValue(resourceKey, out var content))
            throw new KeyNotFoundException($"Resource '{resourceKey}' not found in skill '{skillName}'.");
        return content;
    }
}
