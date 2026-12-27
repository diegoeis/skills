---
name: writer-setup
description: "Set up the writer workspace the other writer-* skills depend on. Use when the user says \"configura o writer\", \"setup do plugin de escrita\", \"quero escrever com a minha voz\", \"adiciona um canal\", \"troca os textos de exemplo\", or runs /writer-setup. Modes via argument - none creates the data folder, config and one or more channels with 5 author-picked sample texts each; \"--channel SLUG\" adds a channel; \"--samples SLUG\" replaces the samples of a channel. Interactive by nature. Never generates a description of the author's style, never edits a sample. The author's positions are not set up here: they live in the eis-personal-map plugin. Do not use to write content (writer-create) or to record corrections (writer-calibrate)."
allowed-tools: Read Write Edit Glob Grep Bash(mkdir *) Bash(ls *) Bash(test *) Bash(wc *) Bash(cp *) Bash(echo *) Agent
---

# writer-setup

Creates the state every other `writer-*` skill reads: a data folder chosen by the user, `config.json`, one folder of raw sample texts per channel, the voice files from templates, and the `AGENTS.md` and `CLAUDE.md` that tell any agent entering the folder how to behave.

One thing this skill never does, because the research behind the plugin says it hurts: it never writes a description of how the author writes. The samples carry the voice. The fingerprint file it creates is an empty form: `writer-calibrate --fingerprint` fills it from the author's texts, and only the style judge reads it.

It also never records what the author thinks. Positions and USER.md belong to the eis-personal-map plugin (`pmap-faq`, `pmap-user`); see `../../references/personal-map.md`.

Paths in this skill are relative to this skill's folder. Sub-agents are the files in `../../agents/`: on a host that does not register plugin agents, run a sub-agent whose instructions are that file, and pass every path it must read as an absolute path in the brief.

## Step 0 — Find existing state

Before anything else. Follow the layers in `../../references/data-root.md`: a path in the request; the plugin option `${user_config.data_root}` when the host substituted it (if that literal text is still visible, skip); `config.json` containing `"plugin": "eis-writer"` in the connected folder (or the working directory) or one level down; `EIS_WRITER_DATA_ROOT` or a path the host keeps in memory. Nothing under `~/.claude/` by the skill itself, nothing in `${CLAUDE_PLUGIN_DATA}`, no walking up.

Found: `DATA_ROOT` is its folder. Say so in one line. If `AGENTS.md` or `CLAUDE.md` at its root, `voice/voice-fingerprint.md` or `ideation/sources.md` is missing, create the missing one from its template and say so in one line. If `voice/rules.md` is there, say in one line that the plugin no longer reads it and leave the file as it is. With no argument, offer to add a channel or replace samples instead of starting over; with a flag, go to that mode. Not found: with no argument, go to Round 1; with any flag, stop with `STATUS: BLOCKED` and say to run `/writer-setup` first.

## References and templates

Read only when the step needs them:

- `../../references/data-root.md` — before writing `config.json` (schema) and before copying samples (sample frontmatter).
- `templates/` — `config.json`, `guardrails.md`, `corrections.md`, `voice-fingerprint.md`, `sources.md` (becomes `ideation/sources.md`), `agents-template.md` (becomes `AGENTS.md`), `claude-template.md` (becomes `CLAUDE.md`). Each is read right before it is written. Every `{{placeholder}}` is replaced with a real value; none survives.

## Principles

- Answer in the language the user writes in. Never ask which language.
- Every question or picker is preceded by one or two sentences saying why it is asked and what will be done with the answer. On hosts that collapse text between tool calls (Cowork), send that context with the user-message tool before the picker or question tool.
- Ask only what cannot be inferred. Group related fields; at most five per round.
- Nothing about style is asked. Not tone, not audience, not "how would you describe your writing". The five texts answer that.
- Samples are copied verbatim. No trimming, no cleanup, no fixing typos.

## Mode: full setup (no argument)

### Round 1 — Where to write

There is no hidden default. Explain, then ask for the folder that will hold the workspace (`DATA_ROOT`). Reference wording, adapt to the user's language:

> Preciso de uma pasta pra guardar o workspace de escrita: seus textos de exemplo, o fingerprint da sua voz e as correções que vamos acumular. Onde você quer que ela fique?

If a folder is connected, offer `<connected>/writer-workspace/` as one option alongside "another path", and say that on hosts which only write inside the connected folder (Cowork) a path outside it will fail. If nothing is connected, ask for the absolute path with the same warning.

Then create `DATA_ROOT`, `voice/samples/`, `ideation/briefs/`, `drafts/`. If the write fails, stop with `STATUS: BLOCKED`, name the path, and ask the user to connect that folder or choose one inside the connected folder. Do not try other locations.

When the session has no connected folder holding `DATA_ROOT` and the host keeps memory or a user instructions file across sessions, offer to save the path there (or as `EIS_WRITER_DATA_ROOT`), so the other skills find it (layer 4 of `data-root.md`). Save only after a yes.

### Round 2 — Channels

Explain that the voice varies by channel (the same model imitates an author well on formal channels and badly on informal ones, so samples are kept separate) and ask which channels to configure now. Offer `blog` as the first; the user may add others (`linkedin`, `newsletter`, `livro`, or any slug). Slugs are kebab-case. Nothing about budget is asked; the sample budget is a constant. Record each channel's `format` without asking: `short` for messages and chat (Slack, WhatsApp, Telegram...), `long` otherwise. Say that `writer-create` can write for any channel named in the request, configured or not; a set here only adds samples closer to that channel.

Write `config.json` from the template with all channels. Then create `voice/guardrails.md`, `voice/corrections.md`, `voice/voice-fingerprint.md` and `ideation/sources.md` from the templates. Also write `AGENTS.md` and `CLAUDE.md` at the root of `DATA_ROOT` from `templates/agents-template.md` and `templates/claude-template.md`. Write the `AGENTS.md` template as it is. A specific rule the author states during setup goes in its `## User rules`, as `../../references/data-root.md` says; how the author writes does not: that comes from the samples and from `writer-calibrate`. Never overwrite an existing `AGENTS.md` or `CLAUDE.md`: the author may have edited it.

### Round 3 — Samples, one channel at a time

For each channel, explain and ask for five texts:

> Pra o canal `blog`, me aponte os 5 textos seus que mais soam como você. Podem ser paths, wikilinks do vault ou URLs. Eu copio o texto inteiro, sem mexer em nada. Escolha textos do mesmo gênero do canal (post de blog pra `blog`, capítulo pra `livro`); misturar gêneros no mesmo canal confunde a voz.

Accept fewer than five if the user insists, and say in the summary that the channel is under-sampled. Do not accept more than five; each extra sample shrinks every sample's share of the fixed generation budget.

For each text: read it, copy it verbatim to `voice/samples/<channel>/<slug>.md` with the frontmatter from `data-root.md` (`title`, `source`, `date`, `words`). Count words with `wc -w` on the body. Never alter the body. If a source cannot be read, say which and continue.

After copying, list the samples with their word counts. If a sample looks like a different genre from the channel (a book chapter under `blog`), say so in one line; the author decides.

### Summary

```
STATUS: OK | WARN

DATA_ROOT: <path>
Canais: blog (5 samples)
Agentes: AGENTS.md e CLAUDE.md na raiz
Fingerprint: voice/voice-fingerprint.md vazio — rode /writer-calibrate --fingerprint pra preencher a partir dos exemplos; o juiz do --eval confere o draft contra ele
Posições: registre o que você pensa com /pmap-faq (plugin eis-personal-map); sem isso, o texto não toma posição
Ideação: ideation/sources.md sem fontes — liste ali onde buscar temas (feeds, páginas, buscas, pastas); /writer-ideate lê de lá
Próximo passo: /writer-create blog "<tema>"
```

`WARN` when a channel has fewer than five samples.

## Mode: `--channel SLUG`

Requires existing `config.json`. Add the channel to `config.json`, create `voice/samples/<slug>/` and run Round 3 for that channel. Summary scoped to the channel.

## Mode: `--samples SLUG`

Requires existing `config.json` and the channel. Explain that the current samples will be replaced, ask for the new five, run Round 3 for that channel. Summary scoped to the channel.
