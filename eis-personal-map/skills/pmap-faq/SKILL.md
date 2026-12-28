---
name: pmap-faq
description: Keep the owner's FAQs - questions and answers, opinions included - one file per about (FAQ - <about>.md; about is any note or name the owner links). Each question has a type (how-to, explainer, opinion) and sources. Lists and shows FAQs, adds, edits or deletes a question, edits about, description, related, any front-matter key or the category, deletes a FAQ, refreshes faqs.json and questions.json. "--from <url or note>" drafts up to 7 questions from one source. "--review-duplicates" proposes merges and a later "aplica" applies them. "--lookup <question or terms>" is a read-only search for anyone - the owner, eis-writer, any agent - that returns the matching entries and, with --user, the USER.md items that apply; it asks nothing and writes nothing. Use when the user says "cria um FAQ sobre X", "adiciona uma pergunta", "lista os FAQs", "o que eu penso sobre X", "procura no personal map", "revisa perguntas duplicadas", or runs pmap-faq. Does not write USER.md (use pmap-user).
---

# pmap-faq

Keep the owner's FAQs from the chat, and answer lookups from anyone. Read `../../references/faq.md` (about, the file, what may be written), `../../references/config.md` (the workspace, `faqsFolder`, `faqs.json`, `questions.json`) and, for the lookup mode, `../../references/lookup.md` first, relative to this skill's folder.

Write to the user in the language they write in.

**`--lookup` is a mode apart**: read-only, no questions, no confirmation, a fixed output shape. Go straight to "Lookup" below; none of the rules of "Always" about asking and confirming apply to it, because it writes nothing.

## Always

- **The owner writes the content**, except in **From a source** and **Duplicate review** (below). Questions, answers, sources, `about` names and descriptions are only what the owner typed in the chat. Never write, complete, reword, translate, suggest or summarize one, and never take one from a note, a message, a meeting or any other file. When something required is missing (the answer, the type, a source, the description), ask for it; with no answer, write nothing.
- **Every question written has a type and a source** (`../../references/faq.md`, "Questions"): one `Type:` line (`how-to`, `explainer` or `opinion`, written in English; name them to the owner in their language — pt: instrução, explicação, opinião) and one or more `Source:` lines, after the answer and never inside it. A question already in a file without them is shown with "no type" / "no source" and left as it is until it is edited.
- **Every text the skill drafts starts from the owner's context**: read `USER.md` before drafting and frame the text by it, never take content from it (`../../references/faq.md`, "The owner's context").
- **Every text the skill drafts uses ASD-STE100, in the map language, in the mode of its type** (`../../references/faq.md`, "The answer by type" and "The writing style"). Text the owner types is written as typed.
- **Confirm before writing.** Show the file path and the lines that will be added or changed, and write after a yes. Deleting a question or a FAQ asks once more, naming what goes (the question's text; the file and its number of questions), and needs an explicit yes.
- Write only what `../../references/faq.md` allows ("What may be written"), in its shape. Every other byte of the file stays. Read the file again right before writing; when it changed since you showed it, show it again and ask again.
- **Every FAQ has `about` and `description`.** `about` is one link to any note or name the owner gives (`"[[<note or name>]]"`), even when no note has it. A new FAQ's file is `FAQ - <about>.md` and its title `# FAQ - <about>`. They are set once, at creation: changing `about` later never renames the file or changes the title. Find a FAQ by its `about` in `faqs.json`, never by its file name.
- One FAQ per `about`: the same text without case (`../../references/faq.md`, "About"). Never make a second file for an `about` that has one.
- After every change, refresh `faqs.json` and `questions.json` (`../../references/config.md`): read each again (create it when missing), rebuild its list from the files of the FAQ folder, keep its other keys.
- To find questions, read `questions.json` and open only the blocks you need (`faq` + `heading`), never every FAQ file. When it is missing or older than a FAQ file, refresh it first.
- **Grade before showing** in the two modes that draft text: run `faq-judge` (`../../agents/faq-judge.md`) on the draft of `--from` and on the merged blocks of `--review-duplicates`, and loop as `../../references/evaluation.md` says. Show the one-line verdict with the draft.
- **Audit after writing.** After every write, run `map-auditor` (`../../agents/map-auditor.md`) on the workspace, fix what it reports (`../../references/evaluation.md`) and show its one-line verdict in the report.

## Steps

1. **Find the workspace** (`../../references/config.md`, "Finding the workspace") and read `config.json`, `faqs.json` and `questions.json`, and `USER.md` when the mode drafts text (`--from`, `--review-duplicates`). Not found: say that `pmap-setup` creates it, and stop. The FAQ folder is `faqsFolder` when it is set, else `eis-ops/personal-map/faqs/` (create it on the first write). Read every file directly in it whose name starts with `FAQ - `.
2. **Do what was asked:**
   - **Lookup** (`--lookup`, "o que eu penso sobre X", "procura no personal map"): follow "Lookup" below.
   - **List**: each FAQ with its `about`, its description, its category (its own category tag, "—" when it has none), its number of questions (and how many have no source or no type) and its related links. Say when the folder has none.
   - **Show** a FAQ: its `about`, category, description, related links, the other keys of its front-matter, then its questions numbered (`01 - question`), each with its type (in the owner's language, or "no type"), its answer and its sources (or "no source").
   - **From a source** (`--from <url or note>`, "cria um FAQ a partir de X"): follow "From a source" below.
   - **Duplicate review** (`--review-duplicates`) and **applying it** ("aplica a revisão de FAQ de <data>", "aplica 1 e 3"): follow "Duplicate review" below.
   - **Add a question**: find what it is about. `about` is `"[[<the name the owner gave>]]"`. When that `about` already has a FAQ, the question goes at the end of that file; say so. Else a new file `FAQ - <about>.md` (refused when a FAQ about something else already holds that file name: name it and its `about`) with the front-matter of `../../templates/faq-template.md` and the question; ask for the description when the owner did not give one. Ask for the type when the owner did not give one (offer the three, in their language) and for a source when there is none. Refuse a question the FAQ already has (same text, without case), an answer line that starts with `#`, and an answer whose last line starts with `Type:` or `Source:`. **Same meaning elsewhere**: look in `questions.json` for a question of **any** FAQ that asks the same thing in other words or another language; when there is one, warn in the confirmation, naming it and its FAQ ("Parecida com: … (FAQ - X.md)"). The owner decides; don't refuse.
   - **Edit a question**: show it as it is (by its number or text), then change only what the owner gives: question, answer, type or sources (add, change or remove one). Only that question's block changes. It is saved only with a type and at least one source: for a question that has none yet, ask for them.
   - **Delete a question**: show it and ask for an explicit yes; then remove only its block.
   - **Edit about, description or related**: change `about`, `description` and `related` as the owner says, in the same file. The file name and the `# FAQ - ` title stay as they are; say so in the confirmation. Refuse an `about` another FAQ has.
   - **Edit a property** ("muda o <key> do FAQ de X", "renomeia a chave …"): one key of the front-matter, one at a time, as `../../references/faq.md` ("What may be written") says. `type` stays `faq`. Refuse an empty value, `<` and `>`, and a text with a line break. Show the key's lines before and after, and write after a yes.
   - **Set or change the category**: one category tag in `tags` (a root of `categories` in `config.json`, or `<root>/<sub>`; offer the roots and the subtags in use when the owner gives none). Replace the first category tag in place, else add it at the end; every other tag stays, in order. Show `tags` before and after, and write after a yes.
   - **Delete a FAQ**: name the file and its number of questions, ask for an explicit yes, then remove the file with `python3 ../../eis-ops/eis_ops.py note-op delete "<file>"` (`../../eis-ops/rules.md`, "Renaming, moving and deleting notes"). On `"status": "wait"`, nothing was deleted: ask the owner to open Obsidian, then run it again.
   - **Refresh**: rebuild `faqs.json` and `questions.json` from the files and say what changed.
   - **Change the FAQ folder**: that is `pmap-setup` (`faqsFolder`); files in the old folder stay there.
3. **Report** in at most four lines: what changed in which file, that `faqs.json` and `questions.json` were refreshed, and the `map-auditor` verdict line.

## Lookup

`--lookup <question or terms>` is the fixed read-only door into the map, for the owner in the chat and for any other plugin or agent (eis-writer calls it by this name). The options, the steps and the exact output block are in `../../references/lookup.md`: follow that file literally.

- Read-only: it writes nothing but the refresh of `faqs.json` and `questions.json` when they are stale, and it asks the caller nothing.
- Answer only with the block of `../../references/lookup.md`. No offer to add a question, no follow-up, no advice around it.
- `--user` adds the `USER.md` items that apply, each with its section and its basis, verbatim. A USER item is a tendency, never an answer.
- Nothing found: say so with `matches: 0`. Never invent a question, an answer or a source, and never answer from what the model knows.
- When the owner reads the result in the chat, show the same block and, after it, one line offering `pmap-faq` to record an answer when `matches: 0`.

## From a source

The only mode that drafts a whole FAQ. Its rules are in `../../references/faq.md` ("From a source"); they win over "The owner writes the content" for this mode only.

1. **Read the source.** A link (`http://` or `https://`): fetch the page with the web tools the session has. When the fetch fails, or the page needs a login or JavaScript to show its text, say so and stop; never fill in from what you know. Anything else is a note. **A path to an existing markdown file** (absolute or relative) is that source, wherever it lives, inside `notesFolder` or outside it. **A bare name** is looked for in `notesFolder`, by file name, `name` or `aliases`, without case; no note: say so and stop; more than one: name them and ask which. **This chat** ("a partir desse chat", "das perguntas que respondi aqui"): the evidence is only what the owner typed in it, never your own proposals, summaries or premises they did not confirm. When a file already records those answers (a writer brief, a note), use that file as the source and its `[[name]]` in the `Source:` line, so the judge and later readers can open it; leave out what it marks as proposed by the agent. With no such file, give the judge the owner's messages verbatim and ask the owner what to write as `Source:`. Data the owner asks to include from a page read in the chat gets its own question, with that page's link as a second `Source:`. Use only the source's own text. Read all of it; when a tool cuts a long page, read the rest, or say which part the draft comes from.
2. **Propose `about` and the description**: the thing the source is about, as a name, and a description of up to 300 characters drafted from the source in the map language. Propose as `related` the other names the source points at. Say whether that `about` already has a FAQ (the questions go at its end) or gets a new file.
3. **Draft the questions**: at most 7, the ones the owner's readers would ask about this source given who the owner is (`USER.md`), each answered by its text and framed by the owner's context (`../../references/faq.md`, "The owner's context"), in the map language. Pick each question's type first (`how-to` for steps, `explainer` for what/how/why, `opinion` for a view or an argument): the type shapes the answer. Each answer is 50 to 100 words and follows `../../references/faq.md`, "The answer by type". Count the words and rewrite any answer under 50 or over 100, except when the source is too short to give 50 words: then keep what the source states and say so in the report (`../../references/faq.md`, "The questions"). Leave out questions that **any** FAQ already has (look in `questions.json`): the same text without case, and the same question in other words or another language; name the ones left out with their FAQ. Each question's source is the link, or `[[<note file name>]]` for a note.
4. **Grade and review.** Run `faq-judge` on the draft, with `USER.md` in its brief. On a host where sub-agents run in the background, save the draft to a scratch file, pass the judge its path, and end the turn saying the FAQ is being graded and nothing was written; show the draft when the verdict arrives. Then show the draft numbered: the file it goes to, `about` with its description and the related links, then each question (`1. question` / answer / type, in the owner's language), the `USER.md` item any opinion answer contradicts, and the judge's verdict line. Ask for a yes: all, some numbers ("1, 3 e 5"), or an edit to a number (question, answer or type; the 50–100 words and the shape of its type still apply to an edited answer, and a new type rewrites the answer in that type's shape), shown again after each edit. The approved answers become the owner's positions. Changing `about` shows the whole draft again. This review is the confirmation of "Always": its yes is the yes to write. Without a yes, write nothing.
5. **Write** as "Add a question" does: the approved questions in the draft's order, each with its `Type:` and `Source:` lines, into the FAQ of that `about` or a new `FAQ - <about>.md`. Re-read the file right before writing; a question that the FAQ got in the meantime is skipped and named. Then refresh `faqs.json` and `questions.json` and report: the file, how many questions went in, how many were left out.

## Duplicate review

Rules and the proposal file's shape: `../../references/faq.md` ("Duplicate review"). Questions only.

1. **Read** `questions.json` (refresh it first when missing or older than a FAQ file). With fewer than two questions, there is nothing to review.
2. **Find candidate groups** from the entries alone: questions that ask the same thing, in one FAQ or across FAQs, in other words or another language. Then open only the blocks of those questions (`faq` + `heading`) and keep a group only when the answers confirm it is the same question. Same theme is not enough.
3. **Propose each group**: the merged question; the merged answer, only from what the answers say, in the shape of its type (never a new fact; when they disagree, keep both statements and add a `Note:` line saying so); the type; the union of the sources; the FAQ it stays in and the ones it leaves. Frame the merged answer by `USER.md` as in "From a source". Run `faq-judge` in `merge` mode on the merged blocks before writing the proposal.
4. **Write the proposal** to `eis-ops/personal-map/faq-review/<today>.md`, numbered, every group `Status: proposed`, with each block as it is in the file now, byte for byte. When today's file exists, keep its applied and skipped groups and replace the others. No groups: write nothing. This file is the only thing this step writes: never a FAQ, `faqs.json` or `questions.json`.
5. **Report** in at most four lines: how many groups (each as `n. merged question — FAQs`), the proposal file's path, and how to approve ("aplica a revisão de FAQ de <date>" for all, "aplica 1 e 3" for some, or an edit to a number first). No groups: one line saying so.

**Applying** ("aplica a revisão de FAQ de <date>", "aplica 1 e 3", in this chat or any later one; without a date, the latest proposal file with groups still `proposed`):

1. Read the proposal file and the chosen groups (all `proposed` groups when no numbers are given). An edit the owner asks for changes that group in the proposal file first and is shown again.
2. For each group, read its FAQs again. When every "Now in" block is still in its file byte for byte, replace the block in the FAQ it stays in with the merged block and remove the other blocks. Otherwise skip the group, naming why (changed since, FAQ gone).
3. Set each group's `Status:` (`applied <today>` or `skipped <today>: <why>`) in the proposal file, refresh `faqs.json` and `questions.json`, and report what was applied and skipped, by number.

Asking to apply is the yes for the groups named; nothing else is written.

## Never

- Never write a question, an answer or a source the owner did not type or approve.
- Never write a private person's name, or any text that matches a line of `privacy.blocked` in `config.json`.
- Never write `USER.md`, another plugin's folder or anything outside the FAQ folder and the two indexes.
- Never answer a `--lookup` with anything but the block of `../../references/lookup.md`.
- Never write a draft that failed a blocking judge criterion.
