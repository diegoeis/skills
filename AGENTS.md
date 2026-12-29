# skills

Public repo of AI skills and prompts, written to be used by anyone.

## Shareable by design

Everything here must be shareable and usable by other people: nothing may be tied to its author's name, machine, folders, notes vault, company, tools, accounts, tokens or credentials. Use placeholders (`<company>`, `<path-to-notes>`, `<your-name>`) and say in the file when a skill needs a specific tool or paid service. A skill must not require a particular language or setup unless it says so; prompts written in Portuguese are fine as content. The author line (`author: Diego Eis`) is allowed. Never commit names of people or companies (public figures used as personas are fine), emails, phones, personal IDs, tokens, keys, passwords, absolute paths (`/Users/<name>/...`), project or vault addresses, or internal URLs. Eval fixtures are fictional. The pre-push guard (`maintainers/scripts/check-sensitive.sh`) blocks most of this, but it does not replace a careful read.

## Layout

- Skills sit at the repo root (`area-report/`, `profile-analysis/`, `eis-writer/`, `eis-personal-map/`, `eis-meeting-sync/`, `eis-ds-images/`); a set keeps its skills in `<set>/skills/<skill>/` next to its `plugin.json`; `SKILL.md` frontmatter must be valid YAML.
- A skill set with its own maintenance folder (`maintainers/<set>/`) has rules there: read them before editing it. For `eis-writer`, run `bash maintainers/eis-writer/scripts/validate.sh` before delivering a change; for `eis-personal-map`, run its evals in `maintainers/evals/eis-personal-map/`; for `eis-meeting-sync`, run its tests in `maintainers/eis-meeting-sync/tests/`.
- `prompts/` has its own conventions in `prompts/AGENTS.md`.
- `maintainers/` is tooling (hooks, scripts, tests, evals), not content; see `maintainers/README.md`.
