# plugins/

Plugins: skills, commands, scripts and pages that work together and install as one unit through the `eis` marketplace (`.claude-plugin/marketplace.json` at the repo root).

## Conventions

- Layout: `plugins/<plugin-name>/` with `.claude-plugin/plugin.json`, `README.md`, and the plugin parts (`skills/<skill>/SKILL.md`, `commands/`, `scripts/`, `tests/`...). Flat: one plugin per folder.
- Folder name = `name` in `plugin.json`: lowercase kebab-case ASCII.
- Every plugin is listed in the root `marketplace.json` (`plugins` array, `source: ./plugins/<plugin-name>`). A renamed plugin keeps its old name in `renames`.
- Bump `version` (semver) in `plugin.json` on every change that ships.
- Skills inside a plugin follow the `skills/` conventions (see `skills/AGENTS.md`).
- Scripts ship with tests; tests must pass before a commit.

## Manifest (`.claude-plugin/plugin.json`)

```json
{
  "name": "<plugin-name>",
  "version": "0.1.0",
  "description": "<what the plugin does, one sentence>",
  "author": { "name": "Diego Eis" }
}
```

## Sensitive data

This repo is public. Never commit names of people or companies (public figures used as personas are fine), emails, phones, personal IDs, tokens, keys, passwords, absolute paths (`/Users/<name>/...`), project or vault addresses, or internal URLs. Use placeholders like `<company>` or `<path-to-notes>`. Runtime data and config with personal values live outside the repo. The pre-push guard (`maintainers/scripts/check-sensitive.sh`) blocks most of this, but it does not replace a careful read.
