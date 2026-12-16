/**
 * Context Compaction & Handoff Filter Pattern.
 *
 * Enforces a strict token budget by compacting older turns into a concise
 * summary while preserving pinned/recent messages, and strips internal
 * provenance/scratchpad metadata before handing off context to another agent.
 */

export interface ContextMessage {
  role: "system" | "user" | "assistant" | "tool";
  content: string;
  pinned?: boolean;
  provenance?: {
    internalThought?: string;
    traceId?: string;
    sourceAgent?: string;
  };
}

export interface CompactionOptions {
  maxTokens: number;
  preserveRecentCount?: number;
  stripProvenance?: boolean;
}

export interface CompactionResult {
  messages: ContextMessage[];
  estimatedTokens: number;
  compactedCount: number;
}

export function estimateTokens(text: string): number {
  return Math.max(1, Math.ceil(text.trim().length / 4));
}

export function stripMessageProvenance(msg: ContextMessage): ContextMessage {
  return {
    role: msg.role,
    content: msg.content,
    ...(msg.pinned ? { pinned: true } : {}),
  };
}

export function compactAndFilterContext(
  messages: ContextMessage[],
  options: CompactionOptions
): CompactionResult {
  const preserveRecent = options.preserveRecentCount ?? 2;
  const shouldStrip = options.stripProvenance ?? true;

  const cleaned = shouldStrip ? messages.map(stripMessageProvenance) : [...messages];

  const totalTokens = (list: ContextMessage[]): number =>
    list.reduce((sum, m) => sum + estimateTokens(m.content), 0);

  if (totalTokens(cleaned) <= options.maxTokens) {
    return {
      messages: cleaned,
      estimatedTokens: totalTokens(cleaned),
      compactedCount: 0,
    };
  }

  const pinned = cleaned.filter((m) => m.pinned);
  const nonPinned = cleaned.filter((m) => !m.pinned);

  const recentStart = Math.max(0, nonPinned.length - preserveRecent);
  const older = nonPinned.slice(0, recentStart);
  const recent = nonPinned.slice(recentStart);

  const summaryParts = older.map(
    (m) => `[${m.role}] ${m.content.slice(0, 60).replace(/\s+/g, " ")}`
  );
  const summaryContent =
    older.length > 0
      ? `Compacted summary (${older.length} turns): ${summaryParts.join(" | ")}`
      : "";

  const result: ContextMessage[] = [...pinned];
  if (summaryContent) {
    const budgetForSummary = Math.max(
      16,
      options.maxTokens - totalTokens(pinned) - totalTokens(recent)
    );
    const maxChars = budgetForSummary * 4;
    result.push({
      role: "system",
      content:
        summaryContent.length > maxChars
          ? `${summaryContent.slice(0, Math.max(0, maxChars - 3))}...`
          : summaryContent,
    });
  }
  result.push(...recent);

  return {
    messages: result,
    estimatedTokens: totalTokens(result),
    compactedCount: older.length,
  };
}
