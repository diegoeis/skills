---
name: eis-meeting-setup
description: Use when configuring eis-meeting-sync (tool, folders, template, API key).
---

# eis-meeting-setup

Configures the **eis-meeting-sync** skill (install both skills side by side). Triggers: "configure o eis-meeting-sync", "set up eis-meeting-sync", "configure the meeting sync", switching Granola ↔ Anarlog, changing the notes or transcripts folder, adding or listing template rules (another template for some meetings), or eis-meeting-sync answering `setup_required`.

All settings live in one file the user owns: `<notes folder>/eis-meeting-sync-settings-local.json` (API keys + options). The script creates it from the example as soon as the notes folder is known, never overwrites it, sets mode 600 where the OS supports it, and remembers its path in a pointer file in the OS config folder (`pointer` in the output).

## Command

Paths are relative to this skill's folder. Every answer becomes a flag; omitted flags keep the current value. Prints JSON.

```
python3 scripts/setup.py --show                       # current settings (keys masked), detected tools; writes nothing
python3 scripts/setup.py --notes-folder <folder> [--source granola|anarlog] [--transcripts-folder F]
                         [--template P] [--instructions P] [--link-style markdown|wikilink]
                         [--people-notes-folder F] [--my-name N] [--owner-email E]
                         [--lookback-days N] [--timezone TZ]
python3 scripts/setup.py --rule-template P (--rule-title-contains T | --rule-folder F) [--rule-instructions P]
python3 scripts/setup.py --remove-rule N               # N = position in template_rules, from 1
```

Relative paths (transcripts folder, template, people folder) are relative to the notes folder.

## Flow (interactive; one question per message, detected default in brackets)

1. Run `--show`. `exists` tells whether settings exist; `settings_values` has the current values (or the defaults); `detected` lists the meeting tools found on this machine. Skip questions already answered unless the user wants to change them.
2. **Tool** (`--source`): propose the one detected; if both or none, ask. Granola needs an API key; Anarlog needs the app installed and opened once.
3. **Notes folder** (`--notes-folder`): any existing folder, absolute path. Run setup right away with `--notes-folder` and `--source`: this creates the settings file.
4. If the output has `next_step`, send it to the user **verbatim** (e.g. "Edite a linha GRANOLA_API_KEY, colocando a sua chave de API do Granola, no arquivo <path>/eis-meeting-sync-settings-local.json"). Never ask for the key in chat and never print it. Continue with the other questions; validate the key at the end.
5. Ask the rest, then run setup once more with those flags (the settings are found by the pointer, no `--notes-folder` needed):
   - **Transcripts folder** (`--transcripts-folder`, default `transcripts`; files go in `<folder>/YYYY-MM/`).
   - **Template** (`--template`, default `templates/meet.md`). A missing template is created from the example and never overwritten. Writing rules go in `<template>.instructions.md` next to it (`--instructions` overrides).
   - **Links** (`--link-style`): `markdown` (default, relative links, works anywhere) or `wikilink` (`[[Note]]`, for Obsidian and similar).
   - **People and teams** (`--people-notes-folder`, default off): a folder searched for notes with `type: person` / `type: team` in the YAML, to link participants and the owning team. Only if the user keeps such notes.
   - **Your name** (`--my-name`, your speaker name, removed from participants) and **e-mail** (`--owner-email`).
   - **Days to look back** (`--lookback-days`, default 4) and **time zone** (`--timezone`, IANA name; empty = system).
   - **Template rules** (optional; ask only if the user wants another template for some meetings, e.g. a recurring series): one rule per answer. Condition: text in the title (`--rule-title-contains`, preferred: the title comes from the calendar) or the meeting's folder in the tool (`--rule-folder`, only when the user files meetings before the sync runs). Then the template (`--rule-template`, must already exist with `## ` headings) and, optionally, its writing rules (`--rule-instructions`; default: `<template>.instructions.md` next to it, else the default template's). First match wins; `--remove-rule N` removes one.
6. Read the JSON and report: `problems` (fix with the user and re-run), `copied` + `edit` (where to edit the template and instructions), `template_rules` (each rule with its template, sections and instructions), `missing`, `source_check`. Done when `ok` is true.
7. Offer to test: `python3 ../eis-meeting-sync/scripts/eis_meeting_sync.py precheck` (no agent, no tokens; nothing new ends with `{"wakeAgent": false}`).
8. Scheduling is per agent tool: point the user to the "Schedule it" section of the repository README. Create the job only if the user asks and your tool supports it.

Switching tools later = `--source <other>`; other keys are kept. Setup never switches tool without `--source`.
