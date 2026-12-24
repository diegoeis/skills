# eis-personal-map (maintenance)

Maintainer material for the `eis-personal-map` plugin (`eis-personal-map/` at the repo root). Not a skill.

The plugin keeps the owner's personal map: `USER.md` (who I am, principles, beliefs, how I reason, what I reject) and the FAQs, one file per `about`. `pmap-setup` creates and edits the workspace, `pmap-user` writes `USER.md`, `pmap-faq` keeps the FAQs and serves `--lookup`.

## Where things live

| What | Where |
| --- | --- |
| Decisions of v0.1 (source of truth: change it there first) | [`docs/spec-v0.1.md`](docs/spec-v0.1.md) |
| Why each choice was made | [`docs/decisions.md`](docs/decisions.md) |
| Contracts read by skills and agents | `eis-personal-map/references/` (`config.md`, `faq.md`, `user-format.md`, `lookup.md`, `evaluation.md`) |
| Judges | `eis-personal-map/agents/` (`user-judge`, `faq-judge`, structural `map-auditor`) |
| Copy of the shared eis-ops rules and script | `eis-personal-map/eis-ops/`. Never edit it; change the source and sync. |
| Evals and the deterministic checker | [`../evals/eis-personal-map/`](../evals/eis-personal-map/README.md) |

## Rules

- **One source of truth.** A rule lives in one file: the reference states it, the skill points at the reference. Never restate a format rule inside a `SKILL.md`.
- **`pmap-faq --lookup` is a fixed contract**: name, options and output block (`references/lookup.md`) are what eis-writer and other agents depend on. A change there breaks them.
- **The map is the owner's words.** Only `pmap-faq --from`, the duplicate review and the proposals of `pmap-user` draft text, and all of them write only what the owner approved.
- **Writing scope**: the workspace `eis-ops/personal-map/`, plus a ` ^block-id` appended to a line of one of the owner's notes.
- The plugin depends on no other plugin: no `entities.json`, no ontology graph.
- Prose in this repo is English; the five `USER.md` section headings and text written for the owner follow `language` in `config.json`.
- Keep the plugin harness-agnostic: no harness-specific variables, tool names or commands. Reach other files with paths relative to the skill's folder.
- `eis-personal-map/plugin.json` is the manifest and the single source of the version. Bump it on each release.
- Run the whole eval suite after any change in `eis-personal-map/`; a change with a failing case is not done.
- Sensitive terms: one denylist (`~/.config/eis-skills/denylist.txt`) and one guard, `maintainers/scripts/check-sensitive.sh`. Run it before pushing; it also runs as the pre-push hook.

## Check a workspace

```
python3 maintainers/evals/eis-personal-map/check_map.py <workspace folder>
```
