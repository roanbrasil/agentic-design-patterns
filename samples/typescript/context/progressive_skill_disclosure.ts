/**
 * Progressive Skill & Tool Disclosure Pattern.
 *
 * Exposes only compact SKILL.md catalog metadata (<= 1024 chars per skill
 * description) in the initial system prompt, and lazily loads the full skill
 * instructions and tool schemas only when a skill is activated.
 */

export const MAX_CATALOG_DESCRIPTION_CHARS = 1024;

export interface SkillMetadata {
  name: string;
  description: string;
  tags: string[];
}

export interface SkillDefinition {
  metadata: SkillMetadata;
  loadBody: () => string;
  tools: string[];
}

export interface LoadedSkill {
  metadata: SkillMetadata;
  body: string;
  tools: string[];
}

export class ProgressiveSkillRegistry {
  private readonly skills = new Map<string, SkillDefinition>();
  private readonly cache = new Map<string, LoadedSkill>();
  private loadCount = 0;

  register(skill: SkillDefinition): void {
    if (skill.metadata.description.length > MAX_CATALOG_DESCRIPTION_CHARS) {
      throw new Error(
        `Skill "${skill.metadata.name}" description exceeds ${MAX_CATALOG_DESCRIPTION_CHARS} chars`
      );
    }
    this.skills.set(skill.metadata.name, skill);
  }

  getCatalog(): SkillMetadata[] {
    return Array.from(this.skills.values()).map((s) => ({ ...s.metadata }));
  }

  renderCatalogPrompt(): string {
    return this.getCatalog()
      .map((m) => `- ${m.name}: ${m.description}`)
      .join("\n");
  }

  activate(skillName: string): LoadedSkill {
    const cached = this.cache.get(skillName);
    if (cached) return cached;

    const def = this.skills.get(skillName);
    if (!def) {
      throw new Error(`Unknown skill: ${skillName}`);
    }

    this.loadCount += 1;
    const loaded: LoadedSkill = {
      metadata: { ...def.metadata },
      body: def.loadBody(),
      tools: [...def.tools],
    };
    this.cache.set(skillName, loaded);
    return loaded;
  }

  isLoaded(skillName: string): boolean {
    return this.cache.has(skillName);
  }

  getBodyLoadCount(): number {
    return this.loadCount;
  }
}
