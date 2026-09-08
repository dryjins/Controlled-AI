# SKILL TEMPLATE — fork this when authoring a new skill

This is a reusable starter for authoring any opencode skill. An opencode skill is a
Markdown file that gives an agent specialized instructions for a class of task. The
file's **frontmatter** (YAML between `---` lines) is what the skill loader reads to
register and match the skill. Two fields are required:

- `name` — a short, kebab-case identifier used to load the skill by name.
- `description` — one sentence that explains what the skill does AND contains literal
  trigger keywords so the skill loader can match incoming user requests to this skill.

Copy the scaffold below, replace the placeholders, and save as `<name>/SKILL.md`.

```markdown
---
name: <skill-name>
description: "<one sentence with trigger keywords>"
---

# <Skill title>

<one paragraph: what this skill does and when>

## Workflow
1. <step>
2. <step>
3. <step>

## Constraints
- <rule>
- <rule>

## Self-check
- [ ] <check>
- [ ] <check>

## See also
- `explain/SKILL.md` for the canonical pattern
- `SKILL-TEMPLATE.md` (this file)
```

Replace each placeholder with your content. Frontmatter description must include
literal trigger keywords so the skill loader can match user requests.
