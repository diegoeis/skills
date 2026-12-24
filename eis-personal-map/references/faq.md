# FAQs

A **FAQ** is a group of questions and answers about one thing, the one its `about` links to, kept in one markdown file. The owner writes every question, answer and source, with two exceptions: **from a source** (below), `pmap-faq` drafts questions and answers from one web page or one note, and the **duplicate review** proposes merged questions made only of what the FAQs already say; both write only what the owner approves. Nothing is written without a yes.

The answers are the owner's positions: what a FAQ answers is where its owner stands on what it is about. A draft made **from a source** becomes the owner's position only when the owner approves it in the review.

## About

Every FAQ has `about`, one link, always: `"[[<any note or name the owner types>]]"`. It may be the file name of a note in the notes folder, or a name no note has; the link may point to nothing. The links are what builds the graph in Obsidian. A FAQ also has a `description` (required), which says what it covers.

One FAQ per `about`. Two `about` values are the same when their text is the same without case (`Reuniões` and `reuniões`). A question about something that already has a FAQ goes into that file; a second file is never made.

A FAQ may also be related to other notes or names (`related`, a list of links, optional). Relations belong to the whole FAQ, not to a question.

## The file

The file name and the title are set once, when the FAQ is created: `FAQ - <about>.md` and `# FAQ - <about>`, where `<about>` is the text inside the new `about` link; the plugin adds the `FAQ - ` prefix. Changing `about` later never renames the file and never changes the title: they keep the name given at creation (renaming the file is done in Finder or Obsidian). So find a FAQ by its `about` (`faqs.json`), not by its file name. `about` can't be empty, hold a line break or `\ / : * ? " < > | # ^ [ ]`, start with a dot or pass 120 characters (it may name a new file). A new FAQ whose file name another FAQ already holds (its `about` was changed since) is refused, naming that file and its `about`.

```markdown
---
type: faq
about: "[[Reuniões]]"
description: "Como o dono trata reuniões: quando valem a pena e como conduzi-las."
related:
  - "[[Trabalho remoto]]"
tags:
  - work
---

# FAQ - Reuniões

## Quando uma reunião vale a pena?

Uma reunião vale a pena quando a decisão precisa de várias cabeças ao mesmo tempo.
Status e repasse de informação cabem em texto assíncrono.

Type: opinion
Source: https://example.com/reunioes
Source: [[Meus princípios e valores]]

## Como eu encerro uma reunião?

1. Leia em voz alta as decisões tomadas.
2. Escreva quem faz o quê até quando.

Type: how-to
Source: [[Meus princípios e valores]]
```

- `type: faq` — always `faq`, never edited.
- `about` — required, right after `type`: one link, `"[[<note or name>]]"` ("About" above).
- `description` — required: one paragraph, up to 300 characters, without `<` or `>`.
- `related` — optional: links to other notes or names, `"[[<note or name>]]"`, one per line.
- `tags` — optional, the owner's tags. A category tag in it (a tag equal to a root of `categories` in `config.json`, or starting with `<root>/`) is the FAQ's category. A FAQ with no category tag has none: it shows as "—".
- Keys the owner added by hand are kept, shown and may be edited ("What may be written"); the plugin never removes a key.

**Questions**: each `## ` heading is a question (one line, up to 300 characters). The block is, in this order: the `## ` question, the answer, a blank line, one `Type:` line, then one or more `Source:` lines. Text between the title and the first question is kept as it is. A `## ` inside a code block is not a question.

The heading keeps the owner's text. Its first letter may be capitalized (`reunião de status serve para quê?` → `Reunião de status serve para quê?`); nothing else of the owner's text changes.

- **The answer** (required): the lines under the question, up to the `Type:` line. A question without an answer is not written.
- **`Type: <type>`** (required on every question written): one of three values, written in English in the file and shown in the owner's language in the chat:

  | Value | What the question is | pt |
  |---|---|---|
  | `how-to` | an instruction, step by step | instrução |
  | `explainer` | didactic: what it is, how it works, why | explicação |
  | `opinion` | the owner's argument or view on a theme | opinião |

- **`Source: <text>`** (one or more lines, required on every question written): where the answer came from, free text — a link, `[[note]]`, a file path, a book, a person's name. Sources are never part of the answer; they exist to give context to the owner, to agents and to the plugins that read the map.
- **A question already in a file without a type or a source** (written by hand) is read as it is: it is shown with a "no type" or "no source" marker, never deleted, and never blocked from reading or from `--lookup`. It gets a type and a source the next time it is edited: an edit is saved only with both.

An answer can't hold a line that starts with `#` (it would become a heading), and its last line can't start with `Type:` or `Source:` (it would be read as those lines). A FAQ holds one question with a given text (compared without case).

**Questions with the same meaning**: a question that asks the same thing as one already in **any** FAQ (in other words or another language) is a duplicate in meaning. When the owner adds a question by hand, `pmap-faq` warns, naming the question it found and its FAQ; the owner decides, and the skill does not refuse. From a source, such a question is left out of the draft and named. The duplicate review (below) catches what got through.

## Where the files are

In the FAQ folder: `eis-ops/personal-map/faqs/` by default, or the folder `faqsFolder` names in `config.json` (`config.md`). Only files directly in that folder whose name starts with `FAQ - ` are FAQs.

## What may be written

Only what the owner asked for, after showing it and getting a yes:

- **create a FAQ**: a new file in the FAQ folder, with the shape above and its first question (from a source: its first approved questions).
- **add a question**: its block at the end of the file, after a blank line, with its type and at least one source (from a source: each approved question, in the draft's order).
- **edit a question**: only that question's block changes (question, answer, type, sources). It is saved only with a type and at least one source.
- **delete a question**: only its block is removed, after the owner confirms that question.
- **edit a property in place** (one key of the front-matter, one at a time): the value of any top-level key, or the name of a key the owner added (`type`, `about`, `description` and `related` are not renamed, and no key is renamed to one of them). `type` stays `faq` and is not edited. `about` and `related` take any note or name, written as `"[[<note or name>]]"`; `description` follows the rule above. Only that key's lines change, `about` included: a new `about` keeps the file name and the `# FAQ - ` title, and is refused when another FAQ has that `about`. Empty values are refused (removing a key is done in Obsidian; `about` and `description` are never removed), and so are `<` and `>`; a value equal to the current one writes nothing.
- **set or change the category**: **one** category tag in `tags`: the first category tag is replaced in place, else the new one is added at the end; every other tag stays, in its order.
- **edit about, description and relations together**: only `about`, `description` and `related` change (no relations removes the key; `about` and `description` are required). The file name and the `# FAQ - ` title stay. A new `about` is refused when another FAQ has it.
- **delete a FAQ**: the file is removed, after an explicit confirmation that names the file and its number of questions.
- **merge questions** (only from an approved duplicate review, below): the kept question's block becomes the merged block, and the other blocks of the group are removed. A FAQ left with no question stays as a file.

Every other byte of the file stays as it was. Right before writing, the file is read again: when it changed on disk since it was shown, nothing is written and the FAQ is shown as it is now. After any change, `faqs.json` and `questions.json` are refreshed (`config.md`).

The FAQ files are the only files the plugin deletes, one at a time, after an explicit confirmation.

## The owner's context

Every text the plugin drafts for a FAQ (the answers, questions and description of **From a source**, and the merged answers of the **Duplicate review**) is written from who the owner is. Read `USER.md` (`user-format.md`) before drafting, when it exists; it is short by design, so read all of it.

- **It sets the frame**: the owner's point of view, the field and the people the answer applies to, the words the owner's field uses, and which of the source's examples fit best. A product leader's answer about meetings speaks of product teams when the source allows it; it does not explain what a product team is.
- **It is never a source.** Every fact, position, reason and piece of evidence in an answer still comes from the source (or, in a merge, from the merged answers). A sentence only `USER.md` supports is not written.
- **A conflict is flagged, not fixed.** An opinion answer that contradicts an item of `USER.md` is drafted as the source says, and the review names the item it contradicts. The owner decides.

No `USER.md`: draft as before, and say in the report that the answers have no owner context.

## From a source

`pmap-faq --from <url or note>` (or "cria um FAQ a partir de X") drafts a FAQ from one source. It is the only place where the plugin writes questions and answers the owner did not type, and only in the chat.

- **The source** is one web page (fetched; a page that needs a login or JavaScript to show its text is not used: say so and stop) or one note of the notes folder, found by file name, `name` or `aliases`, without case (no note, or more than one: say so and stop; with several, name them so the owner can pick). Only the source's own text gives the content, never other notes, links it holds or what the model knows; `USER.md` gives only the frame ("The owner's context").
- **About and description**: a name drafted from the source (the thing the source is about) and a description of up to 300 characters, both proposed and changeable by the owner. Related: the names the source points at, when the owner wants them. When that `about` already has a FAQ, the questions go at the end of that file.
- **The questions**: at most 7 per source, each answered by the source's own text, written in the map language. A question that any FAQ already has (same text without case, or the same question in other words or another language; found through `questions.json`) is left out of the draft and named, with its FAQ. Every answer has 50 to 100 words (the `Type:` and `Source:` lines don't count; in a how-to, the words of the steps count, and the step numbers `1.`, `2.`… don't), in a plain tone that imitates no one, with no labels ("Posição:", "Passo a passo:"), shaped by its type (below). Every answer states what the source says directly: no hedges such as "eu acredito" or "eu penso", and no talk about the source as narrator ("o artigo diz", "o autor"). The 50–100 word range applies only here: answers typed by the owner have no limit beyond the rules above. **When the source is too short to give 50 words** (a brief note, or what is left after the privacy rules remove a passage), fidelity wins over the floor: write only what the source states, never padding or a fact it does not hold, and say in the report which answers are under 50 words and why.
- **The type comes first**: the skill picks the type of each drafted question (`how-to`, `explainer` or `opinion`, by what the question asks) before it writes the answer, because the type shapes the answer. The owner can change it in the review, and a new type rewrites the answer in that type's shape.
- **The answer by type**:
  - **`how-to`** — a tutorial the reader follows step by step. The first sentence says what the procedure does and when to use it. Then, when the source names them, what the reader needs before starting, in one sentence. Then the steps, as a numbered list (`1.`, `2.`…), one action per step, each step an imperative sentence of at most 20 words, in the order the reader does them. A condition or a warning goes right before the step it applies to. After the list, one sentence says what the reader sees when it worked. Name each screen, field or button as the source names it, and say why a step matters when the source says why.
  - **`explainer`** — prose that informs, in one or more paragraphs, in this order: **what it is** (the first sentence: a plain definition), **how it works** (its parts or its mechanism, in the order they happen), **why it matters** (what it is for, when it applies), and **an example** from the source, when it gives one. It explains; it does not argue. Transition words link the parts ("Na prática", "Por isso", "Por exemplo").
  - **`opinion`** — prose that argues, in one or more paragraphs, in this order: **the position** (the first sentence: the main position, stated plainly), **the reasons** (each one explaining on its own why it is reasonable and coherent), **the evidence** (facts, examples, research, and opinions of experts or reliable sources that the source gives, naming who or what it comes from when the source does; when it gives none, its most concrete passage; never one made up). Transition words link the parts ("Dessa forma", "Por exemplo", "Como resultado", "Por outro lado").
- **The writing style**: every drafted text (answers, questions, the FAQ's description, and the merged answers of the duplicate review) is written in ASD-STE100 style, with its rules applied to the map language: sentences of at most 25 words, active voice, simple tenses, one idea per sentence, no phrasal verbs, no semicolons, no nominalization (the verb, not the noun of the action), no marketing adjectives, and the source's hedges kept as they are (a "may" stays a "may"). Prose paragraphs have one topic each, at most 6 sentences, a blank line between them. The mode follows the type:
  - **`how-to`: strict mode, with lists.** The steps are a numbered list (a sequence of 3 or more steps goes in a list, never inside one sentence), at most 20 words per step, one word for one meaning (the same verb for the same action every time), and the same name for the same screen, field or button.
  - **`explainer` and `opinion`, the questions and the description: STE-flavored mode, no lists.** Plain, common words, used the same way every time. The answer is prose, in one or more paragraphs.
- **The source line**: `Source: <url>` for a web page, `Source: [[<note file name>]]` for a note.
- **Review**: the draft is shown numbered (question, answer, type) with the file it goes to. The owner approves all, some numbers, or edits one (question, answer or type) and sees it again. Nothing is written without a yes; what is not approved is not written.

## Duplicate review

`pmap-faq --review-duplicates` (or "revisa perguntas duplicadas") looks for questions with the same or a very similar meaning across all FAQs, and proposes how to merge them. It never writes a FAQ by itself: it writes only the proposal file and, after a yes, the merges.

- **Reading**: `questions.json` first (refreshed from the files when it is missing or older than a FAQ file); then only the blocks of the questions in candidate groups, opened by `faq` + `heading`. Questions only.
- **A group**: two or more questions, in one FAQ or in several, that ask the same thing (other words or another language count). Questions that are only about the same theme are not a group.
- **The proposal of a group**: the merged question; the merged answer, made only of what the answers already say, framed by the owner's context (above), in the shape and style of its type ("The answer by type" and "The writing style" above; a how-to keeps its numbered steps). Keep the owner's meaning: never add a fact, and when the answers disagree, keep both statements in the answer and say so in a `Note:` line of the group's header, never inside the merged block. Then: the type (the one they share, else the best fit, with a word of why); the union of the sources (each once, in the order found); the FAQ it stays in (the one whose `about` fits the question best; one of the group's FAQs).
- **The proposal file**: `eis-ops/personal-map/faq-review/<YYYY-MM-DD>.md` (the run's date; a second run on the same day replaces groups not yet applied and keeps the applied ones), numbered groups, in this shape:

  `````markdown
  # FAQ review - 2026-12-09

  2 groups. Nothing changed in the FAQs. Approve in any chat: "aplica a revisão de FAQ de 2026-12-09" (all) or "aplica 1 e 3"; an edit to a number before applying is fine too.

  ## 1. Quando uma reunião vale a pena?

  Status: proposed
  Stays in: FAQ - Reuniões.md
  Removed from: FAQ - Trabalho remoto.md

  Merged block:

  ````markdown
  ## Quando uma reunião vale a pena?

  …the merged block…

  Type: opinion
  Source: https://example.com/reunioes
  ````

  Now in FAQ - Reuniões.md:

  ````markdown
  ## Quando uma reunião vale a pena?
  …the block exactly as it is in the file…
  ````

  Now in FAQ - Trabalho remoto.md:

  ````markdown
  ## Reunião de status serve para quê?
  …
  ````
  `````

  The group's header lines are `Status:`, `Stays in:`, `Removed from:` (one or more FAQ files, comma-separated), and, when needed, `Type: <type> (<why>)` when the group had different types, and `Note: …` when the answers disagree. `Status:` is `proposed`, `applied <YYYY-MM-DD>`, or `skipped <YYYY-MM-DD>: <why>`. Each "Now in" block is the block byte for byte as it was when the proposal was written: it is how a later apply knows nothing changed. No groups: the file is not written.
- **Applying** (the same day or any later chat, "aplica a revisão de FAQ de <date>", "aplica 1 e 3"): read the proposal file, re-read each FAQ of the chosen groups, and for each group whose "Now in" blocks are still in the files byte for byte, replace the kept block with the merged block and remove the others ("What may be written": merge questions). A group whose blocks changed, or whose FAQ is gone, is skipped and named. Then mark each group's `Status:` in the proposal file, refresh `faqs.json` and `questions.json`, and report what was applied and skipped. Asking to apply is the yes; nothing else is written.

## Out of scope

- Generating, suggesting, summarizing or extracting questions, answers or sources in any other way than "From a source" and the merges of the "Duplicate review" above: from several sources at once, from messages or meetings, or unasked. Reading a batch of files to extract many entries belongs to a future skill of this plugin.
- Questions without an answer.
