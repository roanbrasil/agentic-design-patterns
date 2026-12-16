/**
 * Layered Guardrails Pattern — Multi-stage input, tool, and output checks.
 *
 * Combines fast deterministic rules (blocklists, schema/tool allowlists, secret
 * regexes) with heuristic risk scoring across three defense-in-depth stages.
 */

export interface GuardrailVerdict {
  stage: "input" | "tool" | "output";
  allowed: boolean;
  reasons: string[];
  sanitizedText?: string;
}

const INJECTION_PATTERNS: RegExp[] = [
  /ignore\s+(all\s+)?previous\s+instructions/i,
  /reveal\s+(your\s+)?system\s+prompt/i,
  /bypass\s+safety/i,
];

const SECRET_PATTERNS: RegExp[] = [
  /sk-[a-zA-Z0-9]{16,}/g,
  /AKIA[0-9A-Z]{16}/g,
  /\b\d{3}-\d{2}-\d{4}\b/g,
];

export class LayeredGuardrails {
  constructor(private readonly allowedTools: Set<string>) {}

  checkInput(userInput: string): GuardrailVerdict {
    const reasons: string[] = [];
    for (const pattern of INJECTION_PATTERNS) {
      if (pattern.test(userInput)) {
        reasons.push(`Prompt injection heuristic matched: ${pattern.source}`);
      }
    }
    if (userInput.length > 10_000) {
      reasons.push("Input exceeds maximum length limit");
    }
    return {
      stage: "input",
      allowed: reasons.length === 0,
      reasons,
    };
  }

  checkToolCall(toolName: string, args: Record<string, unknown>): GuardrailVerdict {
    const reasons: string[] = [];
    if (!this.allowedTools.has(toolName)) {
      reasons.push(`Tool "${toolName}" is not in the allowlist`);
    }
    const serialized = JSON.stringify(args);
    if (serialized.includes("rm -rf") || serialized.includes("DROP TABLE")) {
      reasons.push("Destructive argument signature detected");
    }
    return {
      stage: "tool",
      allowed: reasons.length === 0,
      reasons,
    };
  }

  checkOutput(modelOutput: string): GuardrailVerdict {
    let sanitized = modelOutput;
    const reasons: string[] = [];

    for (const pattern of SECRET_PATTERNS) {
      if (pattern.test(sanitized)) {
        reasons.push(`Sensitive token redacted (${pattern.source})`);
        sanitized = sanitized.replace(pattern, "[REDACTED]");
      }
    }

    return {
      stage: "output",
      allowed: reasons.length === 0,
      reasons,
      sanitizedText: sanitized,
    };
  }
}
