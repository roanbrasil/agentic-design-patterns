using System.Text.Json;

namespace AgentPatterns.Operations;

public record UiComponentNode(
    string Type,
    IReadOnlyDictionary<string, string> Props,
    IReadOnlyList<UiComponentNode>? Children = null);

public record UiValidationResult(bool Valid, IReadOnlyList<string> Errors, string? SerializedJson);

/// <summary>
/// Declarative Generative UI pattern: restricts agent-generated interfaces to an
/// allowlisted catalog of safe UI component schemas and validates trees before rendering.
/// </summary>
public class DeclarativeUiRenderer
{
    private readonly Dictionary<string, IReadOnlySet<string>> _catalog = new(StringComparer.OrdinalIgnoreCase);

    public DeclarativeUiRenderer RegisterComponent(string componentType, params string[] allowedProps)
    {
        _catalog[componentType] = new HashSet<string>(allowedProps, StringComparer.OrdinalIgnoreCase);
        return this;
    }

    public UiValidationResult ValidateAndSerialize(UiComponentNode root)
    {
        var errors = new List<string>();
        ValidateNode(root, "root", errors);

        if (errors.Count > 0)
            return new UiValidationResult(false, errors, null);

        var json = JsonSerializer.Serialize(root);
        return new UiValidationResult(true, errors, json);
    }

    private void ValidateNode(UiComponentNode node, string path, List<string> errors)
    {
        if (!_catalog.TryGetValue(node.Type, out var allowedProps))
        {
            errors.Add($"{path}: unknown component type '{node.Type}'.");
            return;
        }

        foreach (var propKey in node.Props.Keys)
        {
            if (!allowedProps.Contains(propKey))
                errors.Add($"{path}: disallowed prop '{propKey}' on '{node.Type}'.");
        }

        if (node.Children is not null)
        {
            for (var i = 0; i < node.Children.Count; i++)
            {
                ValidateNode(node.Children[i], $"{path}.children[{i}]", errors);
            }
        }
    }
}
