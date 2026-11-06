# skills/

Standalone agent skills: one skill per folder, each with a `SKILL.md`.

## Conventions

- Layout: `skills/<skill-name>/SKILL.md`, plus optional `references/`, `templates/`, `scripts/`, `assets/` inside the skill folder. Flat: no nesting of skills.
- Folder name = `name` in the frontmatter: lowercase kebab-case ASCII.
- `SKILL.md` stays short and procedural: when to use it, the steps, the pitfalls. Long material goes to `references/` and is linked from `SKILL.md`.
- Keep skills agnostic: no tool names tied to one agent platform when a generic verb works, no personal setup (paths, accounts, note titles).
- Scripts ship with tests and run with the standard library when possible.
- Retired skills move to `skills/deprecated/<skill-name>/`; they are kept for reference and not maintained.

## YAML header (`SKILL.md`)

```yaml
---
name: <skill-name, same as the folder>
description: <when to use it and what it does, one or two sentences; this is what the agent reads to decide to load the skill>
author: Diego Eis
---
```

## Sensitive data

This repo is public. Never commit names of people or companies (public figures used as personas are fine), emails, phones, personal IDs, tokens, keys, passwords, absolute paths (`/Users/<name>/...`), project or vault addresses, or internal URLs. Use placeholders like `<company>` or `<path-to-notes>`. The pre-push guard (`maintainers/scripts/check-sensitive.sh`) blocks most of this, but it does not replace a careful read.
