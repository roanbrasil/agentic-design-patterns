package context

import "fmt"

// SkillDef models an agentskills.io SKILL.md entry with progressive disclosure.
type SkillDef struct {
	Name         string
	Description  string // <= 1024 chars (Tier 1 discovery)
	Instructions string // Tier 2 on-demand body
	RequiredRole string
}

// SkillRegistry exposes only lightweight metadata upfront and lazy-loads full skills.
type SkillRegistry struct {
	skills map[string]SkillDef
}

func NewSkillRegistry(defs []SkillDef) *SkillRegistry {
	m := make(map[string]SkillDef, len(defs))
	for _, d := range defs {
		m[d.Name] = d
	}
	return &SkillRegistry{skills: m}
}

func (r *SkillRegistry) LightweightIndex(role string) []string {
	var idx []string
	for _, s := range r.skills {
		if s.RequiredRole == role {
			idx = append(idx, s.Name+": "+s.Description)
		}
	}
	return idx
}

func (r *SkillRegistry) Load(name, role string) (SkillDef, error) {
	s, ok := r.skills[name]
	if !ok {
		return SkillDef{}, fmt.Errorf("unknown skill: %s", name)
	}
	if s.RequiredRole != role {
		return SkillDef{}, fmt.Errorf("unauthorized role %q for skill %q", role, name)
	}
	return s, nil
}

// RunProgressiveSkillDisclosure demonstrates Progressive Skill & Tool Disclosure.
func RunProgressiveSkillDisclosure() {
	fmt.Println("=== Progressive Skill & Tool Disclosure Pattern ===")
	reg := NewSkillRegistry([]SkillDef{
		{"sql-audit", "Validate read-only SQL queries against policy.", "Full SQL audit playbook...", "analyst"},
		{"prod-deploy", "Trigger blue-green production rollout.", "Full release checklist...", "sre"},
	})
	fmt.Println("  Tier 1 index (analyst):", reg.LightweightIndex("analyst"))
	s, err := reg.Load("sql-audit", "analyst")
	fmt.Printf("  Tier 2 loaded: %s (err=%v)\n\n", s.Name, err)
}
