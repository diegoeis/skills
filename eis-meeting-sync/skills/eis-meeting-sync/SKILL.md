---
name: eis-meeting-sync
description: Use when syncing meetings (Granola or Anarlog) into Markdown notes.
---

# eis-meeting-sync

Turns each recorded meeting into two Markdown files: a note (written by you, the agent) and a transcript (written by the script). Works with any agent that can run a shell command and write a file.

Triggers: a scheduled sync run, or the user asking to sync or re-sync meetings. To configure the routine ("configure o eis-meeting-sync", "set up eis-meeting-sync", switch Granola ↔ Anarlog, change folders), use the **eis-meeting-setup** skill instead.

The script does everything deterministic: it lists meetings from the configured source, dedupes by `<source>_id` against the notes on disk, names the files, fills the YAML and links, and writes the transcript. **Your only job is to write the body of each pending note.** Do not list meetings, search the notes, call the source's API, CLI or MCP, or read the template: the context file already has all of it.

## Commands

Paths are relative to this skill's folder (the folder of this SKILL.md). Every command prints JSON.

- `python3 scripts/eis_meeting_sync.py precheck` — fetches recent meetings, writes missing transcripts, queues the notes to write. Its last line is `{"wakeAgent": false}` when there is nothing to do. A scheduled run usually gives you this output already.
- `python3 scripts/eis_meeting_sync.py pending` — the queue: `id`, `note_path`, `context_file`, `note_exists`.
- `python3 scripts/eis_meeting_sync.py check <id>` — validates the note and removes it from the queue. The `precheck` output also carries the absolute command in `check_command`.

The settings are found automatically (`--settings <file>` overrides). If any command prints `setup_required`, stop and tell the user to run the **eis-meeting-setup** skill; give the `next_step` text.

## Per pending meeting

1. Read its `context_file` once (header, participants, manual notes, source summary, body structure, writing instructions, transcript). The script already picked the template for this meeting (`template_rules`): follow the context file, not the default template.
2. Write the file at `note_path`. It must start with the text between `<<<HEADER` and `HEADER>>>`, byte for byte (YAML + H1), with one exception: fill the `description:` line as the writing instructions say. Don't add, remove or reorder YAML keys. If `note_exists` is true, the file is the partial output of an earlier failed run: overwrite it. Never write any other existing file.
3. Body: one section per `## ` heading of "Estrutura do corpo", in that order and with those exact headings, written as "Instruções de escrita" says.
4. Run `check <id>`. If it returns errors, fix the note and run it again (at most 2 attempts). If it still fails, report the meeting as failed: it stays in the queue and the next run retries it.

## Rules

- Never invent participants, dates, actions or quotes that aren't in the notes, summary or transcript. A field without data stays empty.
- The transcript file was already written by the script. Don't touch it.
- Titles can contain invisible characters (e.g. a non-breaking space). Retyping the H1 by hand fails `check` with "YAML/H1 differ". Copy the header from the context file programmatically (slice between `<<<HEADER\n` and `HEADER>>>`), or byte-diff it when `check` fails.
- Don't edit the `.eis-meeting-sync/` folder next to the notes: the script manages the queue there.
- Never print or repeat the API keys in the settings file.
- Dedup is by `<source>_id` only. A history import into the source tool (e.g. a Granola export into Anarlog) gives old meetings new IDs, so meetings inside `lookback_days` that already have a note get queued again. Before such an import, set `lookback_days` to 0 (eis-meeting-setup `--lookback-days 0`) or pause the scheduled job. After it, run `precheck` + `pending` and check for meetings that already have a note under the old source. Then restore the lookback.

## Final answer

- When nothing was created, nothing failed and there's nothing ambiguous, answer exactly `[SILENT]` (scheduled runs stay quiet).
- Otherwise list: the notes created (full path) with their transcript, the ones that failed (title + reason), and the `ambiguous` items from the pre-check (`key` + reason). If there's a `scan_error`, report it word for word.
