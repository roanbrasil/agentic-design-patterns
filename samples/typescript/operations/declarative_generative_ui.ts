/**
 * Declarative Generative UI Pattern — A2UI-style allowlisted component catalog validation.
 *
 * Instead of letting an agent emit arbitrary HTML/JS, the agent returns a
 * declarative UI tree composed strictly from an allowlisted component catalog
 * with validated props, preventing XSS and unsafe widget injection.
 */

export interface ComponentSpec {
  type: string;
  requiredProps: string[];
  allowedProps: string[];
  allowChildren: boolean;
}

export interface UiNode {
  type: string;
  props: Record<string, string | number | boolean>;
  children?: UiNode[];
}

export interface UiValidationResult {
  valid: boolean;
  errors: string[];
}

export const DEFAULT_UI_CATALOG: ComponentSpec[] = [
  {
    type: "Card",
    requiredProps: ["title"],
    allowedProps: ["title", "subtitle"],
    allowChildren: true,
  },
  {
    type: "Metric",
    requiredProps: ["label", "value"],
    allowedProps: ["label", "value", "trend"],
    allowChildren: false,
  },
  {
    type: "ActionButton",
    requiredProps: ["label", "actionId"],
    allowedProps: ["label", "actionId", "variant"],
    allowChildren: false,
  },
];

export function validateDeclarativeUi(
  node: UiNode,
  catalog: ComponentSpec[] = DEFAULT_UI_CATALOG
): UiValidationResult {
  const byType = new Map(catalog.map((spec) => [spec.type, spec]));
  const errors: string[] = [];

  const visit = (current: UiNode, path: string): void => {
    const spec = byType.get(current.type);
    if (!spec) {
      errors.push(`${path}: component type "${current.type}" is not in the allowlisted catalog`);
      return;
    }

    for (const req of spec.requiredProps) {
      if (!(req in current.props)) {
        errors.push(`${path} (${current.type}): missing required prop "${req}"`);
      }
    }

    for (const [key, val] of Object.entries(current.props)) {
      if (!spec.allowedProps.includes(key)) {
        errors.push(`${path} (${current.type}): prop "${key}" is not allowed`);
      }
      if (typeof val === "string" && /<script|javascript:/i.test(val)) {
        errors.push(`${path} (${current.type}): unsafe script payload in prop "${key}"`);
      }
    }

    if (current.children && current.children.length > 0) {
      if (!spec.allowChildren) {
        errors.push(`${path} (${current.type}): children are not permitted`);
      } else {
        current.children.forEach((child, idx) => visit(child, `${path}.children[${idx}]`));
      }
    }
  };

  visit(node, "root");
  return { valid: errors.length === 0, errors };
}
