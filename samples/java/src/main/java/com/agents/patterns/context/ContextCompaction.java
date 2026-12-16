package com.agents.patterns.context;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * Pattern: Context Compaction
 * Keeps conversation history within a token budget by preserving pinned/system
 * messages and recent turns while summarizing older turns into a compact block.
 */
public class ContextCompaction {

    public record Message(String role, String content, boolean pinned) {
        public int estimatedTokens() {
            return Math.max(1, (content.length() + 3) / 4);
        }
    }

    private final int maxTokens;
    private final int retainRecentCount;
    private final Function<List<Message>, String> summarizer;

    public ContextCompaction(int maxTokens, int retainRecentCount, Function<List<Message>, String> summarizer) {
        if (maxTokens <= 0) {
            throw new IllegalArgumentException("maxTokens must be positive");
        }
        this.maxTokens = maxTokens;
        this.retainRecentCount = Math.max(1, retainRecentCount);
        this.summarizer = summarizer;
    }

    public int totalTokens(List<Message> messages) {
        return messages.stream().mapToInt(Message::estimatedTokens).sum();
    }

    /**
     * Compacts the message list if total estimated tokens exceed maxTokens.
     */
    public List<Message> compact(List<Message> history) {
        if (totalTokens(history) <= maxTokens) {
            return List.copyOf(history);
        }

        List<Message> pinned = new ArrayList<>();
        List<Message> unpinned = new ArrayList<>();
        for (Message msg : history) {
            if (msg.pinned()) {
                pinned.add(msg);
            } else {
                unpinned.add(msg);
            }
        }

        if (unpinned.size() <= retainRecentCount) {
            return List.copyOf(history);
        }

        int splitIndex = unpinned.size() - retainRecentCount;
        List<Message> older = unpinned.subList(0, splitIndex);
        List<Message> recent = unpinned.subList(splitIndex, unpinned.size());

        String summaryText = summarizer.apply(List.copyOf(older));
        Message summaryMessage = new Message("system", "[Compacted Summary] " + summaryText, false);

        List<Message> result = new ArrayList<>(pinned.size() + 1 + recent.size());
        result.addAll(pinned);
        result.add(summaryMessage);
        result.addAll(recent);
        return List.copyOf(result);
    }
}
