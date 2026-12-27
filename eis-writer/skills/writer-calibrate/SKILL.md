---
name: writer-calibrate
description: Record what the author corrected about the voice, so future drafts carry it. Takes the author's edited version of a draft, or what the author says is wrong with it (voice, tone, style, structure), has a sub-agent explain what was stylistically wrong and how to fix it, and appends that pair to voice/corrections.md after the author confirms. Runs only when the author asks to keep a correction for future pieces. Use when the user says "não ficou na minha voz", "eu reescrevi, aprende com isso", "calibra com essa versão", "this doesn't sound like me". Style only - a position goes to the eis-personal-map plugin with pmap-faq. Interactive; no correction is saved without confirmation. "--fingerprint" is a separate, silent mode - it creates or updates voice/voice-fingerprint.md, the author's patterns the style judge checks, from the samples and any files or URLs given ("preenche o fingerprint", "atualiza o fingerprint"). Do not use to write content (writer-create) or to add channels (writer-setup).
allowed-tools: Read Write Edit Glob Grep WebFetch Bash(date *) Bash(test *) Bash(wc *) Agent
---

# writer-calibrate

The plugin learns the author's voice only through this skill, and a correction only when the author confirms it.

Calibration is comparative: the author shows how the text should have been written. The signal is the difference between a draft and the author's edit, or between a draft and what the author says is wrong with it. It goes to `voice/corrections.md` and becomes context for every future generation (Cho et al. 2025, TICL: model-generated negatives plus explanations of the difference are what move the output toward the author).

Content is a different axis and a different plugin. When the mismatch is what the draft argues, not how it reads, running this loop on it teaches the model to write in the style of defending something without updating what it defends. Positions belong to the author's personal map: see `../../references/personal-map.md`.

Paths in this skill are relative to this skill's folder. Sub-agents are the files in `../../agents/`: on a host that does not register plugin agents, run a sub-agent whose instructions are that file, and pass every path it must read as an absolute path in the brief.

## `--fingerprint`

A separate mode: it creates `voice/voice-fingerprint.md`, or updates it when it exists, from the samples and from any files, folders or URLs of the author's writing given in the request. It is silent, asks nothing and needs no draft. Find the workspace (Step 0; nothing found is `STATUS: BLOCKED`, without asking), then read `references/fingerprint.md` in this skill's folder and follow it instead of Steps 1 to 5. A request with no flag that asks to fill or update the fingerprint runs this mode.

## Step 0 — Find the workspace

Followed from `writer-create` with the workspace already found: skip this step. Otherwise follow `../../references/data-root.md`. This skill is interactive, so if nothing is found it may ask for the path once, after explaining why. No `config.json` at the given path: `STATUS: BLOCKED`, tell the user to run `/writer-setup`.

## Step 1 — Check it is a voice matter

What the author brings must be a mismatch of voice, tone, style or structure: the draft says what they think, but not the way they would say it. When the message is about the content instead ("eu não penso isso", "minha posição sobre X é", "esse argumento não é meu"), do not open the loop: say in one line that positions are recorded with `pmap-faq` (eis-personal-map), and stop. Do not record it as a voice correction and do not write it anywhere.

A specific rule that is not about how the text reads ("não use X nos exemplos", "sempre salva Y em Z") is not a correction either: save it in `## User rules` of the workspace's `AGENTS.md`, as "User rules" in `../../references/data-root.md` says, and stop when nothing else is left.

## Step 2 — Inputs

1. The draft being corrected. Resolve it from: a path the user gave; the draft named in prose; otherwise the most recent file in `drafts/` whose slug has no entry in `voice/corrections.md` yet. Say which draft was picked.
2. The correction, in one of two forms. If neither is there, ask for one and stop until it arrives.
   - The author's edited version: pasted in the message, or a path.
   - What the author says is wrong, in their own words ("não abro parágrafo com pergunta", "tá formal demais"). Keep the words verbatim.

Followed from `writer-create` because the author asked to keep a correction: the correction is what the author asked or dictated in that round, and the draft is `drafts/.before-edit.md` when `writer-create` made that copy (the entry's heading takes the slug of the real draft). With no copy, take the text from before the round from the conversation; not there: ask the author for the passage.

## Step 3 — Explain

Explain in one line what will happen: a sub-agent takes the draft and the correction and writes down what was stylistically off and how to edit it; the author reviews before anything is saved.

Spawn `correction-writer` with the draft path and the correction: `edited`, the edited version (path, or written to a temp file under `drafts/` first so the agent receives a path), or `instruction`, the author's words verbatim. It returns one or more pairs, each with the rejected passage from the draft and the explanation in the form "what is inconsistent with the author's writing, and how it should be edited". It writes nothing.

## Step 4 — Confirm and save

Before showing the pairs, check yourself whether a new correction contradicts an existing entry of `voice/corrections.md`, and put that question to the author with the two possible readings. When the author says the new rule replaces the old one, copy `corrections.md` to the session's scratch folder (not part of the workspace), remove the old entry whole (the only edit this skill ever makes to an existing entry, and only on the author's word), and say what else that entry carried so the author can ask for it back.

Show the pairs. For each, the author confirms, edits the explanation, or discards. Discard silently anything the author says is not a style matter (if they say "the problem is the argument, not the style", point to `pmap-faq` and do not save it as a voice correction).

Append each confirmed pair to `voice/corrections.md` under a heading `## <today> — <channel> — <draft slug>`, in the template's format. Update `updated` and `entries` in the frontmatter; set `entries` by counting the real entries (the entry-format example inside the template's comment also matches the heading pattern, so a plain regex count is one too high). Never modify or reorder existing entries.

The draft itself is not changed: its frontmatter is the finished piece's, and its `status` belongs to the author.

## Step 5 — Summary

```
STATUS: OK

Draft: drafts/<file>
Correções gravadas: 2 (1 descartada)
voice/corrections.md agora tem 9 entradas. Elas entram em toda geração futura do canal.
```

## What this skill never does

- Save a correction the author did not confirm in this run.
- Write anywhere outside `voice/`, the `## User rules` section of `AGENTS.md`, the temp file of Step 3 and the scratch copy of Step 4.
- Record a position of the author, here or anywhere else. Positions are the author's personal map, written with `pmap-faq`.
- Summarize, dedupe or reorder `corrections.md`, or remove an entry the author did not say to replace.
- Infer a position from the author's edit of a draft. An edit is a voice signal; a position comes from the author saying it.
- Regenerate the draft. Calibration records; `writer-create` writes.
