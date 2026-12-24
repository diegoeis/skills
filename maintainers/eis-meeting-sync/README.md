# eis-meeting-sync (maintenance)

Maintainer material for the `eis-meeting-sync` set (`eis-meeting-sync/` at the repo root). Not a skill.

## Tests

```
python3 -m unittest discover -s maintainers/eis-meeting-sync/tests
MEETING_SYNC_LIVE_ANARLOG=1 python3 -m unittest discover -s maintainers/eis-meeting-sync/tests   # also reads the local Anarlog DB
```

Fixtures in `tests/fixtures/` are fictional (names, e-mails, titles, ids). Keep them that way.

## Rules

- Agent-agnostic: the skills follow the Agent Skills format; scripts are reached by paths relative to the skill folder. No harness paths or commands in the skills or the scripts; scheduling examples live in the set README only.
- One source of truth: the example settings (`skills/eis-meeting-sync/assets/eis-meeting-sync-settings.example.json`) defines every key and default; the template's `## ` headings define the note structure.
- Paths with `pathlib`/`os.path`, no fixed separators. The settings pointer and the Anarlog CLI are resolved per OS; a change there needs the per-OS tests to pass.
- The user's settings file holds API keys: never print a key; `setup` sets mode 600 and does nothing else to the user's folder (no `.gitignore` edits).
- Adding a meeting tool = one module in `scripts/sources/` (with its `KEYS`), its name in `sources.NAMES`, its keys in the example settings, a fictional fixture and tests.
