---
name: writer-create
description: Write a piece in the author's voice, tone, style and structure. Use when the user says "escreve um post no LinkedIn sobre", "rascunha um artigo sobre", "write a newsletter about", "quero um texto no meu tom sobre X", or runs /writer-create followed by what they want. The channel is just named in the request (LinkedIn, X, blog, Slack, email...) and only sets the character limit and which sample set to imitate; it needs no setup. Builds one prompt from the author's guardrails, raw samples, accumulated corrections, the position stated in the request and what eis-personal-map returns for the topic, generates once, fits the limit, saves the draft and shows the text. "--brief PATH" writes from a writer-ideate brief. "--eval" also runs the style and opinion judges. "--snippet TEXT" seeds the continuation. "--data-root PATH" names the workspace. A correction to the draft changes only that draft; keeping it for future pieces is writer-calibrate. Not for finding a theme (writer-ideate) or setup (writer-setup).
allowed-tools: Read Write Edit Glob Grep Bash(wc *) Bash(ls *) Bash(test *) Bash(date *) Agent
---

# writer-create

Writes one piece in the author's voice and shows it. The user says what the text is about and where it goes; the skill does the rest without asking. Judging is opt-in with `--eval`.

Paths in this skill are relative to this skill's folder. Sub-agents are the files in `../../agents/`: on a host that does not register plugin agents, run a sub-agent whose instructions are that file, and pass every path it must read as an absolute path in the brief.

## Step 0 — Find the workspace

Follow `../../references/data-root.md`: a `--data-root` path or a path in prose wins; then the plugin option `${user_config.data_root}` when the host substituted it (skip if the literal text is still visible); then `config.json` with `"plugin": "eis-writer"` in the connected folder (or the working directory) or one level down; then `EIS_WRITER_DATA_ROOT` or a path the host keeps in memory. Nothing else. Not found: stop with

```
STATUS: BLOCKED
No writer workspace found. Connect the folder that holds it, pass --data-root PATH, set EIS_WRITER_DATA_ROOT, set the plugin's "Writer workspace folder" option, or run /writer-setup first.
```

Besides a `--brief` path that does not exist (Step 1), this is the only `BLOCKED`. A request with no topic goes to `writer-ideate` (Step 1) instead of generating.

Then read `## User rules` in the workspace's `AGENTS.md` and follow the rules that apply to this piece. When the author states a lasting rule, in the request or in an edit round, save it there ("User rules" in `data-root.md`).

## Step 1 — Read the request

From the request, take:

- **Channel**: where the text goes, as the user named it ("post no LinkedIn", "thread no X", "mensagem no Slack"). Not named: a long-form text with no limit.
- **Topic**: what the text is about.
- **Author's position**: whatever the user said they think about the topic, and why. Used as given, never extended.
- **Snippet**: lines the user marked as the opening (`--snippet`, a quoted passage introduced as "começa assim", or similar). Prose explaining the topic is not a snippet.
- **Brief**: a file of `ideation/briefs/` named with `--brief` or in prose. A path that does not exist or holds no brief: stop with `STATUS: BLOCKED` naming the path. Its `topic` is the topic and its `channel` the channel, unless the request names another (an empty `channel` and none in the request: a long-form text with no limit); its `Author's position` section is the author's position, as if stated in the request; its `Outline` sets the order of the piece; its `Sources` are the only material the piece draws on, named or linked only as `../../references/authorship.md` says; what its `Open gaps` lists stays out of the piece.

The user asks to discuss before writing ("vamos discutir antes de escrever"), or has no topic yet: do not generate. Follow the `writer-ideate` skill (its `SKILL.md` is `../writer-ideate/SKILL.md`, relative to this skill's folder) with the request's topic and sources, and come back to Step 2 with the brief it saves when the author asks for the text. Several pieces in one request ("dois artigos"): run Steps 2–3 once per piece, each with its own slug and file.

Some requests are not a generation from samples, or carry extra rules. Read the reference when the request is one of these:

- Text the author dictates, block by block, into a document they are already writing: `../../references/dictated-blocks.md`, followed instead of Steps 2 to 5.
- A source text turned into the author's own arguments for an internal discussion, not a publishable piece: `../../references/argument-notes.md`, followed instead of Steps 2 to 5.
- A message sent in the author's name (Slack, email, WhatsApp): a normal generation, plus `../../references/short-messages.md`.
- A piece that teaches a concept, standard or practice: a normal generation, plus `../../references/explanatory-pieces.md`.
- An image or diagram for a piece: `../../references/article-diagrams.md` decides what to draw. The skill that the user rules name for images draws it, and replaces the build steps of that reference. With no such skill, and a design system the author names: also `references/images-from-a-design-system.md` (in this skill's folder).
- An existing draft to redo ("refaça esse texto", with a path): a normal generation, plus "Redoing an existing draft" below.

Read `../../references/channel-limits.md` and resolve the **character limit** and the **sample set** from the channel. Never ask which channel; never stop because the channel is not in `config.json`.

Compute `slug` from the topic (kebab-case, short), `channel` as a kebab-case slug of the channel named (`linkedin`, `x`, `slack`; `texto` when none), and `today` from the system date.

## Step 2 — Assemble the prompt

Read `../../references/prompt-assembly.md` now and follow it. In short, one prompt with these blocks in this order: `voice/guardrails.md`, declared as yielding to the samples and the corrections; opening and closing passages of every sample of the chosen set, each with an equal share of the fixed 1000-word budget; `voice/corrections.md` in full; the author's position from the request plus the entries and USER items the personal map returns for the topic; the snippet; a one-line continuation instruction carrying the character limit. `voice/voice-fingerprint.md` is not read in this step or the next: the author's fingerprint is the style judge's answer key (Step 4), never material for writing or editing the draft.

Positions: read `../../references/personal-map.md` and run `pmap-faq --lookup <topic> --type opinion --user` (the eis-personal-map plugin's skill) before assembling the block. The draft defends only what the author said in the request and what that lookup returns. The plugin is not installed, the skill is unavailable, or it finds nothing: that is the same as no position — the text takes no stance, generation continues, and Step 5 adds a one-line note. Never read the author's personal-map files directly and never invent a position.

Sources: read `../../references/authorship.md`. The piece is the author's own: every idea is written as the author's claim, and sources are cited as support for facts and in the references block, as that reference says. Keep a list of every source the author supplies from the request on: the block needs all of them. Requests with extra rules:

- **Rewriting source files the author points at** (a folder of course lessons, notes, a transcript: "um texto para cada arquivo daqui", "reescreva no meu tom"): the argument comes only from those files. Do not search the web for other arguments or a new structure: that turns the rewrite into another piece. Do search for a public page behind each real case and number of the files, open it, and link it inline: "no links to the paid source" bans that source, not the evidence, and a real case with no link leaves the reader nothing to check. When no public page supports what the text says about a case, replace the case with one that has a source or with a declared hypothetical example, or cut it. When the page contradicts the files, follow the page and tell the author. A few outside references and the author's own articles may season the piece as support for a point already in it. The piece is agnostic to the original: no link to it, no name of the course, its author, its publisher or its own tool names, no quote from its instructors, and no lesson order, recurring case or "in the last lesson" bridge carried over. A paid source is never linked, not even through a public page of the same publisher. The links that stay are the author's own published articles, when the user rules ask for them. Check each case of the files against the user rules as they are worded: do not widen a rule about one company or theme to its whole sector, and when a rule would remove a central case, ask the author what it covers. Then search the finished files for the names above before saving.
- **An earlier piece named as the model** ("use o mesmo estilo e formato desse texto"): read that file as it is now, and the user's messages in the session that made it, for the corrections given there. Copy its form (frontmatter, heading style, images with captions, kind of closing), not its opening case, its fictional example or its sources.
- **Data of a named survey** ("coloca os dados da X"): the figures go in the body with what they measure, the sample size, the period and whether respondents could mark more than one option, so the number stands on its own. Say when the survey measures something close to the thesis but not the thesis itself. Name and link follow `authorship.md`. When the request comes with a brief, add the survey to the brief's `Sources` first, from the opened page: the draft may use only what the brief lists.

Facts and examples: read `../../references/facts-and-examples.md`. Only what a public source or the author states goes in as real; an invented example is announced to the reader as hypothetical.

## Step 3 — Generate once

Send the assembled prompt and take the completion as the draft. One call. Do not ask for alternatives, do not regenerate, do not rewrite for taste ("tighten this", "make it punchier"). If the model returns anything other than the piece (a preface, a note, options), keep only the piece.

When the session's own model is the generator (no separate completion call), writing the draft is the one call. Two failures the judges catch in that mode: connective reasoning the author never gave (why X happens, what Y enables), which the opinion judge flags as having no recorded position; and prose shorter, more symmetrical and more polished than the samples, with a one-line punch closing each paragraph. Follow the samples' sentence length and punctuation instead.

Then, in this order, the only edits allowed (three, plus a fourth with a brief):

1. **Humanizer pass (bounded).** Run the `humanizer` skill over the draft, restricted to tells that `voice/corrections.md` also rejects, or tells at a rate no author sustains on purpose:
   - Always fix: any sentence that breaks `../../references/authorship.md` ("Fulano diz exatamente isso e eu concordo", "é o que Ciclano ensina nesse artigo", "li um artigo do Fulano que me fez pensar"): rewrite it as the author's claim, with no attribution; the "não X, mas Y" / "not X but Y" family, especially split across two sentences; chatbot residue; decorative bold; dashes as the universal connector; stock AI vocabulary; staged-reveal openers and any sentence whose only job is to announce what comes next; unsupported market claims ("almost nobody does X", "most teams get stuck"); decorative bold closers and one-line closers that restate the paragraph; more than about two standalone one-line paragraphs (merge the weaker ones); awkward parenthetical questions; jargon from another language when the piece's language has a plain equivalent (keep the terms the author uses themselves).
   - Rate rule: more than two occurrences of the same construction in one piece, even an authorized one, cut down to one or two, keep the strongest.
   - Never touch constructions that the samples use, at the rate the samples use them. Spelling and grammar habits the samples show stay as they are; mention them in one line instead.
   - No facts, numbers, names, links or claims added or dropped, except the attributions that `authorship.md` keeps out.
2. **Fact check.** Run "Check before saving" of `facts-and-examples.md`: remove what has no origin, add the notice a hypothetical example lacks, add the link a fact from a public source lacks, and complete the references block of `authorship.md`. Nothing else is added.
3. **Length fit.** Count the characters of the body. Over the limit: cut whole sentences or paragraphs, weakest first, until it fits, as `channel-limits.md` says. No rewording. The notice of a hypothetical example is cut only together with the example, and the references block is not cut to fit.
4. **Trace cut (only with a brief).** Reread every sentence of the body (the references block is not part of this cut) and drop any that is not traceable to the positions block (the brief's `Thesis`, `Author's position`, the author's answers in `Objections`, and the lookup entries) or one of the brief's `Sources` (motive disclaimers, predictions, asides about what matters to the reader, closers that extend the thesis). The cut can hollow a section out: count the sections again afterwards. A section left thin stays thin and is named in Step 5; the author fills it in the edit round. Never pad it with reasoning the author did not give.

Save to `drafts/<today>-<slug>.md`. The channel goes in the frontmatter, never in the file name. When that name is taken by another piece (the same topic for another channel), add `-2`, `-3`…

The draft carries the frontmatter the finished piece will have, so it can go to its destination with no rewrite of the header. Start from `templates/draft.md`, the default for every channel, and replace its placeholders:

- `{{channel}}`: the channel slug from Step 1, in the tag and in `channel`.
- `{{excerpt}}`: a summary of the finished body, at most 280 characters including spaces, in the language of the piece. It says only what the piece says and follows `voice/corrections.md`. It is a header field, not an edit of the body: write it after the edits above, with no fact, number or claim the body lacks, and say an example is hypothetical when it mentions one. Count the characters, and shorten it when it is over.
- `{{today}}`: today's date.

Then add the author's own keys from `config.json` (the `frontmatter` for every draft and the one of the sample set used), as `../../references/data-root.md` says. Write valid YAML: quote a value that needs it, and escape a double quote inside a quoted value.

Nothing about the run goes in the frontmatter: no character limit or count, no sample set, no snippet flag.

Body: the draft.

## Step 4 — Judge (only with --eval)

Skip this step unless the request has `--eval`.

Read `../../references/eval-report.md`. Spawn two sub-agents with file paths, not pasted content, on `config.judgeModel` (passed as the model override; if the host cannot override, run anyway and mark `WARN` saying the judge ran on the same model as the generator):

- `style-judge`: the draft path, the paths of the two oldest samples of the set used, the path of `voice/corrections.md`, the path of `voice/voice-fingerprint.md`, and the set slug. Returns wins out of three rounds and the fingerprint deviations.
- `opinion-judge`: the draft path, the topic and the path of the positions block. Write the block exactly as it entered the prompt (the request's position, the lookup entries, the USER items) to `.eval-positions.md` at the root of `DATA_ROOT` first, replacing the one of the previous run, and pass that path; the judge looks nothing up itself. No position at all: skip this judge and report the axis as `sem posição registrada`.

`style-judge` reads `corrections.md` to know what the author already rejected and the fingerprint as its answer key; neither judge reads `guardrails.md`. The fingerprint is for the judge only: never read it to assemble the prompt or to edit the draft. The report is printed in Step 5 and saved nowhere. Several pieces: judge one piece at a time, because the positions file is replaced on every run.

## Step 5 — Show the text and stop

Print the draft as saved (body only), ready to copy. After it, one line with the path and the count:

```
drafts/<today>-<slug>.md · <chars>/<limit> caracteres
```

Add one more line only when it applies:

- No position from the request and nothing from the personal map on the topic: say the text does not take a stance, and say the position can be recorded with `pmap-faq` (eis-personal-map). Say in the same line when the lookup was impossible because the plugin is not installed.
- A position came from the request or from a brief's `Author's position` (beyond the entries the lookup returned): say it was used but not saved, and point to `pmap-faq` to record it.
- The fact check removed something, or the argument lacks a fact: name it, so the author can bring the source.
- A source the author supplied has no public link and stayed out of the references: name it.
- With a brief: the sections the trace cut left thin, and any sentence that joins two of the author's statements.
- A step could not run as described (the `humanizer` skill is not installed, the judge model could not be overridden): say which, in one line. Never imply a check ran when it did not.

With `--eval`, the report from `eval-report.md` follows. Then stop: no summary of the draft, no offer to regenerate, no suggested edits. When the voice is off, the author says what is off or sends their own version, and the next section applies.

Several pieces: print each body with its own path line, then the extra lines once. When the bodies together are too long to read in a chat (about four articles or more), give a table with title, path and count instead, and say that the bodies are in the files. In a series, give each piece its own opening case, fictional example and closing, because the author publishes them side by side.

## Redoing an existing draft

The author names a draft and asks for it again, often with no reason given. Do not ask what is wrong: run Steps 2 to 5 with these differences.

1. Copy the file to the scratch folder first, and check right before writing that it has not changed since you read it. The new text replaces the old one in the same file, with the same name and `created` date.
2. Take the topic, channel and thesis from the draft. Its other sentences are material, not recorded positions: an earlier generation may have written them.
3. Diagnose the old draft against `authorship.md`, `corrections.md` and the user rules before writing. Check first whether its outline is one source's method in that source's order: then rebuild the order around the author's argument, because rewording the sentences leaves the piece a commentary on the source.
4. Open every source again. A link already in the draft does not prove that the page states the fact.
5. Keep an embedded image only where the new text still makes its point, and check that each path resolves. Leave the files of dropped images in place.
6. After the text, say in a few lines what changed in the structure, which facts, sources and images left, and where the copy of the old version is.

## Edits the author asks for after delivery

A question ("você consegue...?") or a request to see an example changes nothing in the draft: answer it or show the example, and edit only when the author asks for the edit.

To link one of the author's own published articles, find the public URL by search or in the site's `sitemap-posts.xml`, and confirm that the page opens. Do not build the URL from the title: sites use different paths, and similar titles exist.

Each round edits the draft file in place: one piece, one file, no `-v2`. Read the file again right before changing it: the author may have edited it in their own editor since you wrote it, and a stale copy overwrites their change. When the author asks to read the piece, show the body from the file verbatim, never a summary. Text the author dictates goes in verbatim. Apply only what was asked (see "Revision rounds" in `pre-writing-discussion.md`), and rewrite the `excerpt` only when it says something the body no longer says; a source the author supplies in a round also enters the references block. When the author asks to edit and to calibrate in the same message, first copy the file as it is to `drafts/.before-edit.md`, which `writer-calibrate` reads, and delete that copy when the round ends. A new file is written only when the author asks to keep both versions.

**Plain-language pass on a piece in the author's voice** ("passe a asd-ste100 nesse texto"): copy the original to a backup first. Take from that skill only the structure: shorter sentences, one topic per paragraph, lists for enumerations, the key sentence alone in its paragraph. Keep the author's expressions, rhetorical questions, asides and sharp closers, because the full rewrite makes the text flat and the author asks for the voice back. Keep links, numbers, images and captions, and compare them in code with the original. Do not turn into lists a passage that argues for running prose. Show the new text in the chat before saving the first piece, and name any sentence you added; after the approval, apply the same form to the other pieces of the series.

**File name and title.** Some Obsidian vaults have a plugin that replaces the H1 with the file name when the note opens. When the author sees the slug as the title, rename the file to the title through the Obsidian CLI: restoring only the H1 does not last.

**A correction stays in the text it was made for.** Editing a draft changes that draft and nothing else: do not record it in `voice/corrections.md`, and do not offer to. Only when the author asks to keep it for future pieces ("calibra com isso", "aprende com essa correção") follow the `writer-calibrate` skill (its `SKILL.md` is `../writer-calibrate/SKILL.md`, relative to this skill's folder) from its Step 2.

## What this skill never does

- Ask which channel, or block because a channel is not configured.
- Generate more than once per request.
- Rewrite the draft for taste (the bounded humanizer pass, the fact check, cutting to fit the limit and, with a brief, the trace cut are the only edits; they drop or fix, and add only what the fact check lists).
- Mix sample sets, or pick samples by topic.
- Summarize or describe the samples or the corrections in the prompt, or put the author's fingerprint in it or use it to edit the draft.
- Invent a position the author did not state in the request or in the personal map, or read the personal map's files instead of using the lookup.
- Write in `## User rules` a rule the author did not state, or a correction of style, tone or structure.
- Present an invented example, number or case as real.
- Structure the piece as commentary on its sources, or say or imply that it was based on or inspired by one.
- Write a point a brief lists in `Open gaps`, or cite a source that neither the brief lists nor the author supplied.
- Turn a correction of a text into a rule for future pieces when the author did not ask for it.
- Save the eval report, or read an earlier one.
- Combine the eval axes into a score or decide for the author whether the draft is good.