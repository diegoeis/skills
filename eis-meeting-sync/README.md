# eis-meeting-sync

Copies meetings into a folder of Markdown notes: one note per meeting (summary and analysis, written by an AI agent) and one transcript (written by a script). The meeting tool is pluggable: **Granola** (public API) or **Anarlog** (local CLI).

It is agent-agnostic. The two skills follow the [Agent Skills](https://agentskills.io) format (a folder with `SKILL.md` + `scripts/`), so they run in Claude Code, Codex, Hermes or any agent that loads skills. It does not assume Obsidian: notes and transcripts go to any folders you pick, and links are plain Markdown unless you ask for wikilinks.

| skill | does |
|---|---|
| [`skills/eis-meeting-setup`](skills/eis-meeting-setup/) | asks the questions, creates the settings file, validates everything |
| [`skills/eis-meeting-sync`](skills/eis-meeting-sync/) | the sync: the script fetches and queues meetings, the agent writes each note |

## Getting started

### 1. Prerequisites

- Python 3.9+ (`python3`). The scripts use the standard library only.
- `grep` on `PATH` (macOS and Linux have it; on Windows use Git Bash or WSL).
- An agent that loads Agent Skills (Claude Code, Codex, Hermes, …).
- One meeting tool:
  - **Granola**: an API key from Granola (you paste it into the settings file in step 3); or
  - **Anarlog**: the app installed and opened once. Its CLI (`anarlog-cli`) ships with the app. The script finds it in `/Applications/Anarlog.app` on macOS, else on `PATH`; on Windows or Linux, when the CLI is not on `PATH`, set its path in `anarlog_cli` in the settings file.

### 2. Install the skills

```bash
git clone https://github.com/diegoeis/skills.git ~/eis-skills
```

The set is in `~/eis-skills/eis-meeting-sync/`. It is a plugin (`plugin.json`, `.claude-plugin/plugin.json`), so an agent that loads plugins installs both skills at once:

```bash
claude --plugin-dir ~/eis-skills/eis-meeting-sync
```

Otherwise, make both folders under its `skills/` visible to your agent, side by side (the setup skill calls the sync skill's script). Copy them, or symlink them so `git pull` updates stay live:

| agent | command |
|---|---|
| Claude Code | `ln -s ~/eis-skills/eis-meeting-sync/skills/eis-meeting-{sync,setup} ~/.claude/skills/` |
| Codex | `ln -s ~/eis-skills/eis-meeting-sync/skills/eis-meeting-{sync,setup} ~/.codex/skills/` |
| Hermes | `ln -s ~/eis-skills/eis-meeting-sync/skills/eis-meeting-{sync,setup} ~/.hermes/skills/`, or list the clone in `skills.external_dirs` |
| any agent reading `~/.agents/skills` | `ln -s ~/eis-skills/eis-meeting-sync/skills/eis-meeting-{sync,setup} ~/.agents/skills/` |

### 3. Set it up

Ask your agent: **"configure o eis-meeting-sync"** (or "set up eis-meeting-sync"). The `eis-meeting-setup` skill asks one question at a time: meeting tool, notes folder, transcripts folder, template, link style, people notes (optional), your name and e-mail, look-back days, time zone.

As soon as you give the notes folder, it creates `<notes folder>/eis-meeting-sync-settings-local.json` from `skills/eis-meeting-sync/assets/eis-meeting-sync-settings.example.json`. With Granola it then tells you:

> Edite a linha GRANOLA_API_KEY, colocando a sua chave de API do Granola, no arquivo `<notes folder>/eis-meeting-sync-settings-local.json`

Open the file, paste the key between the quotes of `"GRANOLA_API_KEY": ""`, save. Never paste the key in the chat.

Or run setup yourself (every answer is a flag; omitted flags keep the current value):

```bash
S=~/eis-skills/eis-meeting-sync/skills
python3 $S/eis-meeting-setup/scripts/setup.py --notes-folder ~/Documents/notes --source granola
# edit GRANOLA_API_KEY in ~/Documents/notes/eis-meeting-sync-settings-local.json, then:
python3 $S/eis-meeting-setup/scripts/setup.py --transcripts-folder transcripts --my-name "Your Name" \
  --owner-email you@example.com --timezone America/Sao_Paulo
python3 $S/eis-meeting-setup/scripts/setup.py --show       # current settings (keys masked) + detected tools
python3 $S/eis-meeting-sync/scripts/eis_meeting_sync.py precheck   # end-to-end check, no agent, no tokens
```

`setup` prints JSON. Anything wrong is listed in `problems` (exit code 1); fix it and run `setup` again. Done when `ok` is true. With no new meeting, `precheck` ends with `{"wakeAgent": false}`.

### 4. Schedule it

The `precheck` command gates the agent: run it first, and wake the agent only when its last line is not `{"wakeAgent": false}`. Runs with nothing new cost no tokens. Examples (hourly, 08–22h, weekdays):

**Hermes** (cron runs only scripts in `~/.hermes/scripts`, so add a two-line shim first):

```bash
cat > ~/.hermes/scripts/eis_meeting_sync_precheck.py <<'EOF'
import os, sys
os.execv(sys.executable, [sys.executable, os.path.expanduser("~/eis-skills/eis-meeting-sync/skills/eis-meeting-sync/scripts/eis_meeting_sync.py"), "precheck"])
EOF
hermes cron create "0 8-22 * * 1-5" \
  "Sync meetings to the notes following the eis-meeting-sync skill. The pre-check output above lists the pending items. Do not run setup." \
  --name "Sync - Meetings" --script eis_meeting_sync_precheck.py --skill eis-meeting-sync --deliver local
```

**Claude Code** (headless, from the system scheduler): a shell script that runs `precheck` and calls `claude -p` only when there is work:

```bash
#!/bin/sh
# ~/bin/meeting-sync.sh
S=~/eis-skills/eis-meeting-sync/skills/eis-meeting-sync
OUT=$(python3 $S/scripts/eis_meeting_sync.py precheck)
echo "$OUT" | tail -1 | grep -q '"wakeAgent": false' && exit 0
echo "$OUT" | claude -p "Sync meetings following the eis-meeting-sync skill. The pre-check output is on stdin." \
  --allowedTools "Bash,Read,Write,Edit"
```

Codex works the same way with `codex exec "<prompt>"` in place of `claude -p`.

**cron** (Linux/macOS): `0 8-22 * * 1-5 /bin/sh ~/bin/meeting-sync.sh >> ~/meeting-sync.log 2>&1`

**launchd** (macOS): a `~/Library/LaunchAgents/com.you.meeting-sync.plist` with `ProgramArguments` = `/bin/sh`, `~/bin/meeting-sync.sh` and a `StartCalendarInterval` per hour; load it with `launchctl load <plist>`.

## Settings

One file, `<notes folder>/eis-meeting-sync-settings-local.json`, holds the API keys and every option. The example file in `skills/eis-meeting-sync/assets/` is the single source of the keys and their defaults; keys missing from your file take the example value.

| key | default | meaning |
|---|---|---|
| `GRANOLA_API_KEY` | `""` | Granola API key (only for `source: granola`). Env var of the same name is a fallback. |
| `source` | `""` | `granola` or `anarlog`. Only `setup --source` changes it. |
| `transcripts_folder` | `transcripts` | transcripts go in `<folder>/YYYY-MM/` |
| `template` | `templates/meet.md` | note template (created from the example when missing, never overwritten) |
| `instructions` | `<template>.instructions.md` | writing rules for the agent |
| `template_rules` | `[]` | other templates for some meetings, picked by title or folder (see [Template rules](#template-rules)) |
| `link_style` | `markdown` | `markdown` = `[Name](relative/path.md)`; `wikilink` = `[[Name]]` (Obsidian and similar) |
| `people_notes_folder` | `""` (off) | folder searched for `type: person` / `type: team` notes, to link participants (by e-mail, name or alias) and set `owner` to the team |
| `my_name`, `owner_email` | `""` | you: your speaker name, removed from participants |
| `lookback_days` | `4` | how far back each run looks (dedupe makes overlap safe) |
| `timezone` | system | IANA name used for meeting dates |
| `anarlog_cli` | auto | path to `anarlog-cli` when not in the app bundle or on `PATH` |

Relative paths are relative to the notes folder (the folder of the settings file). The notes themselves go in that folder.

**How the script finds the settings**, first match wins: `--settings <file or folder>`; the env var `EIS_MEETING_SYNC_SETTINGS`; the pointer file `settings-path` (one line with the path), written by `setup` in the config folder of your OS: `%APPDATA%\eis-meeting-sync\` on Windows; `$XDG_CONFIG_HOME/eis-meeting-sync/` or `~/.config/eis-meeting-sync/` on macOS and Linux. The pointer holds no secret. `setup --no-pointer` leaves it alone (useful for a test settings file).

**State and queue**: `<notes folder>/.eis-meeting-sync/` (`state.json` + `pending/`). Dot-folders are hidden in Obsidian and most editors.

**The settings file holds your API key.** `setup` sets it to mode 600 (macOS and Linux). If the notes folder is a git repo or syncs to a cloud, the key goes with it: add `eis-meeting-sync-settings-local.json` to your `.gitignore` if you don't want that.

## How it works

- `skills/eis-meeting-sync/scripts/eis_meeting_sync.py` (stdlib only) does the deterministic part and knows nothing about the tool:
  - asks the source for meetings updated in the last `lookback_days`; meetings that haven't started yet, and calendar placeholders with nothing recorded, are skipped until they have content
  - dedupes by `<source>_id` against the notes folder and the transcripts folder (outside `.trash`, `.git`)
  - sanitizes file names and fills the YAML from the template
  - links the note and its transcript (`hasPart` in the note, `isPartOf` in the transcript) in the configured link style
  - optionally resolves participants and the owning team from person/team notes
  - writes the transcript (consecutive lines from the same speaker merged into one paragraph)
  - queues the note in `.eis-meeting-sync/pending/` with a context file for the agent
- `scripts/sources/<tool>.py` turns each tool's data into one normalized meeting (see `scripts/sources/__init__.py`). Adding a tool = one module (with its `KEYS`) + its name in `sources.NAMES` + its keys in the example settings.
- The agent writes the note body and the `description` line, then runs `check`.

### The template is the single source of the note structure

- **Structure**: the `## ` headings of the template. `check` requires exactly those headings (headings with `{{…}}` or `<%…%>` placeholders are ignored). Change the template, and new notes and `check` follow; no code change.
- **Writing rules**: a Markdown file next to the template, `<template name>.instructions.md`. Its content is copied into every context file. Put per-section rules and the `description` rule there.
- `check` also requires: the header (YAML + H1) byte-identical except `description:`, a non-empty `description` when the template has that key, no template placeholders, and a body of at least 400 characters.

### Template rules

A rule gives some meetings another template, so their notes get another structure and other YAML (another `type`, `tags` or `database`). The script reads the rules in order; the first rule that matches wins; a meeting no rule matches gets `template`. Example (fictional):

```json
"template_rules": [
  {"title_contains": "Mentoria", "template": "templates/mentoring.md"},
  {"folder": "Clientes", "template": "templates/client-call.md", "instructions": "templates/client-call.rules.md"}
]
```

- Conditions (case-insensitive; a rule with two conditions needs both):
  - `title_contains`: text in the meeting title. The title usually comes from the calendar event, so it exists before the meeting starts. Prefer it.
  - `folder`: the folder of the meeting in the tool (Anarlog folder path, Granola folder name). `"Clientes"` also matches `Clientes/Norte`. You usually file a meeting after it ends, so a scheduled run can see it before it is in the folder.
- `template`: the note template for these meetings. It must exist (setup does not copy the example for a rule) and have `## ` headings: `check` requires those headings.
- `instructions` (optional): the writing rules. Without it, `<template>.instructions.md` next to the rule's template, and when that file does not exist, the instructions of the default template.
- The rest stays the same for every meeting: dedupe, file name, `hasPart` (added at the end of the YAML when the rule's template has no `hasPart` key) and the transcript, whose YAML always comes from the default template.

With setup: `--rule-title-contains T` and/or `--rule-folder F` with `--rule-template P` (and optional `--rule-instructions P`) adds a rule, or replaces the rule with the same conditions; `--remove-rule N` removes rule N; `--show` lists them. Changing a rule does not touch notes already written.

### Dedupe keys

Each source stores its own id key: `granola_id` / `granola_url`, `anarlog_id` (Anarlog has no web URL). The keys are filled in place when the template has them and appended at the end of the YAML when it doesn't. The index reads every `<source>_id` it knows, so notes written from either tool are never recreated. A meeting is synced when a non-transcript file with its id exists. The script never overwrites files (mode `x`); a name taken by another meeting gets an 8-char id suffix. A note that fails `check` stays queued and is retried on the next run.

For Granola the stable id is the UUID in the note's `web_url`; the API note id → UUID map is cached in `state.json`, so a run with nothing new is one API call.

## Development

Tests and maintenance notes: [`maintainers/eis-meeting-sync/`](../maintainers/eis-meeting-sync/).
