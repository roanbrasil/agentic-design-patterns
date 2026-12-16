package context

import (
	"fmt"
	"strings"
)

// HistoryMessage represents a turn with provenance trust tier.
type HistoryMessage struct {
	Role      string
	Content   string
	TrustTier string // "trusted" | "untrusted"
}

// CompactedHistory holds summarized older turns and kept recent turns.
type CompactedHistory struct {
	Summary       string
	Recent        []HistoryMessage
	StrippedTools int
}

// CompactForHandoff strips raw tool blobs and summarizes older turns.
func CompactForHandoff(msgs []HistoryMessage, keepRecent int) CompactedHistory {
	var filtered []HistoryMessage
	stripped := 0
	for _, m := range msgs {
		if m.Role == "tool" {
			stripped++
			continue
		}
		filtered = append(filtered, m)
	}
	if len(filtered) <= keepRecent {
		return CompactedHistory{Recent: filtered, StrippedTools: stripped}
	}
	older := filtered[:len(filtered)-keepRecent]
	recent := filtered[len(filtered)-keepRecent:]
	parts := make([]string, 0, len(older))
	for _, m := range older {
		parts = append(parts, fmt.Sprintf("[%s:%s] %s", m.TrustTier, m.Role, m.Content))
	}
	return CompactedHistory{
		Summary:       "Summary: " + strings.Join(parts, " | "),
		Recent:        recent,
		StrippedTools: stripped,
	}
}

// RunContextCompaction demonstrates Context Compaction & Handoff Filter.
func RunContextCompaction() {
	fmt.Println("=== Context Compaction & Handoff Filter Pattern ===")
	msgs := []HistoryMessage{
		{"user", "Audit invoice #42", "trusted"},
		{"tool", "RAW_HTML_50KB_BLOB", "untrusted"},
		{"assistant", "Invoice #42 total is $1,250", "trusted"},
		{"user", "Hand off to billing specialist", "trusted"},
	}
	out := CompactForHandoff(msgs, 2)
	fmt.Printf("  %s (stripped_tools=%d, kept=%d)\n\n", out.Summary, out.StrippedTools, len(out.Recent))
}
