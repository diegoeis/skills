# eis-writer

Writes content in the author's voice: tone, style, structure and opinions. Every design decision comes from published research on LLM style imitation; the plan in `maintainers/eis-writer/docs/PRD.md` cites each one.

## What it does

- **`/writer-setup`** — you point to 5 texts per channel that sound like you. In the generation the texts carry the voice; no style description enters the prompt.
- **`/writer-ideate`** — finds what to write about. You list your sources once in `ideation/sources.md` (feeds, pages, searches, local folders and files), each with what to read in it and whether it is read always or only when you name it. With no topic, it returns 3 to 5 candidate themes with where each came from and whether you have a recorded position; with a topic or a source you hand it for the run (a PDF, a note, a link), it returns angles on it. You pick one, discuss it (thesis, objections, outline) and it saves a brief. It never writes the piece.
- **`/writer-create`** — say what the text is about and where it goes ("um post no LinkedIn sobre X"). The channel needs no setup: it sets the character limit and which of your sample sets to imitate. Assembles one prompt (guardrails → your samples → accumulated corrections → your positions → your opening lines), generates once, fits the limit and shows the text. The same skill follows extra rules for a message sent in your name, a piece that teaches a concept, a diagram for a piece, text you dictate into a document, and a source turned into your own arguments (`references/`). Your positions come from the **eis-personal-map** plugin, through `pmap-faq --lookup`; without it the text takes no stance. `--eval` adds the two judges and the three-axis report; the style judge also checks the draft against your fingerprint, the patterns `/writer-calibrate --fingerprint` found in your texts.
- **`/writer-calibrate --fingerprint`** — reads your samples, and any other files or URLs of your writing you point to, and writes `voice-fingerprint.md`: the patterns that make a text recognizably yours, each with a passage of yours. Only the style judge reads it.
- **`/writer-calibrate`** — you paste your edited version, or say what is off; the plugin writes a correction pair (what it got wrong, how to fix it) to `corrections.md`. Every future draft carries those corrections, and the style judge reads them. It runs only when you ask: correcting a draft changes that draft and nothing else. Voice only: what you think is recorded in eis-personal-map with `pmap-faq`.

## What it refuses to do

- Put a description of how you write in the generation prompt (research shows LLM style descriptions are worse than random there). The fingerprint is for the judge only.
- Rewrite a draft in passes (research shows rewriting loses the author's markers; single-pass continuation keeps them).
- Present an invented example, number or case as real. Hypothetical examples are announced to the reader.
- Invent a position you never stated. Positions come from eis-personal-map or from your request, never from the model.
- Give a single score. Style and opinion are judged separately, by a model different from the one that wrote.

## Install

```
claude --plugin-dir /path/to/eis-writer
```

Then run `/writer-setup` in a session with your notes folder connected. Flow: `/writer-ideate` → brief → `/writer-create --brief <path>`, or `/writer-create` straight away when you already know what to write.

## State

Lives in a folder you name during setup (`DATA_ROOT`): samples, fingerprint, guardrails, corrections, ideation sources and briefs, drafts, and an `AGENTS.md`/`CLAUDE.md` that tell other agents how to behave in it. Everything is Markdown with YAML frontmatter, except `config.json`.

Your positions and your USER.md are not here. They belong to the **eis-personal-map** plugin, which this one reads through `pmap-faq --lookup` and never writes to. Without that plugin installed, `/writer-create` still works; it just never takes a position you did not state in the request.