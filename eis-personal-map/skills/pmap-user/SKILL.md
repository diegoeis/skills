---
name: pmap-user
description: Write and edit USER.md of the personal map - who the owner is, their principles, beliefs, how they reason and what they reject. Creates the file the first time from what the owner states in the chat, then adds, edits or removes items. Each item carries its basis - "declarado YYYY-MM-DD · [[Nota#^block-id]]" for something stated in a note, "declarado em conversa YYYY-MM-DD" for something said in the session - and a note line gets a block id so the link opens it. "--from <note>" reads one note of the owner and proposes items from it. The file holds at most 1,100 characters of text; "--fit" proposes the cut when it is over. Use when the user says "escreve meu USER.md", "atualiza meu perfil", "quem eu sou", "adiciona um princípio", "mostra meu USER.md", "tira essa crença", "write my USER.md", "enxuga meu USER.md", or runs pmap-user. A judge agent grades every draft, and nothing is written without a yes. Does not record questions and answers (use pmap-faq).
---

# pmap-user

Keep `USER.md`: who the owner is and how they think. Read `../../references/user-format.md` (the file, the sections, the basis), `../../references/config.md` (the workspace, the labels, the language) and `../../references/evaluation.md` (the judge) first, relative to this skill's folder.

Write to the user in the language of the map (`language` in `config.json`).

## Always

- **The owner states the content.** Every item says only what the owner stated, in this session or in a note they point at. Propose wording; never a position, a motive, a date, a cause or a qualifier they did not state. When something is missing, ask; with no answer, write nothing.
- **Every item carries a basis** (`../../references/user-format.md`, "The basis"), one of the two forms, in the map language. An item without a basis is never written.
- **Confirm before writing.** Show the file path, the items that go in and the lines that change, and write after a yes. Removing an item asks once more, naming it.
- **Keep the limit** (`../../references/user-format.md`, "The limit"): count the text, show `N/1100` with every draft, and never write a draft over 1,100. When an add or an edit would pass it, say by how many characters and ask the owner which item to cut or shorten; with no answer, write nothing.
- Write only what `../../references/user-format.md` allows, in its shape. Every other byte of the file stays; the only exception is a front-matter block, which goes on the next write (`../../references/user-format.md`, "The file"). Read the file again right before writing; when it changed since you showed it, show it again and ask again.
- **The owner's notes get one kind of change only**: a ` ^block-id` appended to the end of a line, so a basis can link it. Never change the line's text, and show every line that gets one in the diff before writing.
- **Grade before showing.** Run `user-judge` (`../../agents/user-judge.md`) on the draft and loop as `../../references/evaluation.md` says. Show the one-line verdict with the draft. A draft is graded only when it is complete — the item plus its basis. While the basis is missing, propose the wording, ask for the basis and run no judge.

## Steps

1. **Find the workspace** (`../../references/config.md`, "Finding the workspace") and read `config.json`. Not found: say that `pmap-setup` creates it, and stop. Then read `USER.md` when it is there.
2. **Do what was asked:**
   - **Show**: the "Who I am" text, then each section with its items numbered (`01 - item`), each with its basis. Say which sections are empty, and give the count (`N/1100`); over the limit, offer `--fit`.
   - **Create** (no `USER.md` yet): say what the file is for and that it starts with "Who I am". Ask the owner who they are: what they do, what they work on, what they are known for. Draft 3 to 5 sentences from their answer only, and leave the four other sections empty; they grow from here. Write it from `../../templates/user-template.md`, with the labels of `config.json`.
   - **Add an item**: ask which section it belongs to when the owner did not say (offer the five, in the map language). Draft the item as one sentence of at most 25 words, in the owner's own terms, and put it as the last bullet of its section. Then settle its basis:
     - The owner points at a note: follow "A note as the basis" below.
     - The owner said it here: the basis is `declarado em conversa <today>`.
     - The owner gives a URL: the basis is `declarado <today> · <url>`.
     Refuse an item the file already has, in any section (same meaning counts): name the one it repeats.
   - **Edit an item**: show it as it is (by its number or its text), then change only what the owner gives — the sentence, the section or the basis. An item that moves to another section keeps its basis. Only that line changes.
   - **Remove an item**: show it, ask for an explicit yes, then remove only its line.
   - **Change the "Who I am" text**: draft it again from what the owner states now, 3 to 5 sentences, covering profession and role, field and for whom, and what they are known for; the four other sections are untouched.
   - **Fit to the limit** (`--fit`, "enxuga meu USER.md"): follow "Fit to the limit" below.
   - **From a note** (`--from <note>`, or "pega meus princípios da nota X"): follow "From a note" below.
   - **Change the language or the labels**: rewrite the five `## ` headings from the new labels and translate nothing else; the items stay as the owner wrote them. Save the new `labels` and `language` in `config.json` in the same write.
3. **Write**: write only the lines that changed, and no front-matter: when the file has one, remove it in the same write and say so in the confirmation. Then run `map-auditor` (`../../agents/map-auditor.md`) and fix what it reports (`../../references/evaluation.md`).
4. **Report** in at most four lines: which items went in or changed, which note lines got a block ID, and the verdict lines of the judge and of `map-auditor`.

## A note as the basis

When an item comes from a line of one of the owner's notes:

1. Open the note in the notes folder (`notesFolder` in `config.json`), found by file name, `name` or `aliases`, without case. No note, or more than one: say so, name them and ask.
2. Find the line that states the item. When the owner's phrasing and the note's line differ, the note's wording wins: the item is written with the note's words, and the confirmation names the swap ("você disse X; a nota diz Y, e é Y que vai"). When the owner named a whole section instead, the basis is `[[Note#Heading]]` and nothing is appended to the note.
3. When that line already ends with a block ID, reuse it. Otherwise propose one from the words of the line: lowercase letters, digits and hyphens only, accents stripped (`critério` → `criterio`), unique in the note.
4. The basis is `declarado <today> · [[<note file name>#^<block-id>]]`. Several lines give several sources, joined by ` · `.
5. Show the lines that will get a block ID, exactly as they are and as they will be, in the same confirmation as the items. The note is written only after that yes, and only by appending ` ^<block-id>` at the end of those lines.

## From a note

`--from <note>` reads one note of the owner and proposes items from it. It is the only mode that drafts a list of items at once, and it still writes nothing without a yes.

1. Read the note as in "A note as the basis", step 1. Use only that note's text: not the notes it links, not other files, not what the model knows.
2. Propose the items it states, each as one sentence of at most 25 words in the owner's own terms, grouped under the section it belongs to. Say for each one which line of the note states it. An item the note only implies is not proposed.
3. Leave out anything `USER.md` already says, and name what you left out.
4. Show the draft numbered, with the block IDs each line would get. The owner approves all, some numbers, or edits one and sees it again. Then write as step 3 of "Steps" says.

## Fit to the limit

`--fit` proposes a version of the file within 1,100 characters of text. It uses only what the file already says: no new item, and no item from a note.

1. **"Who I am" first.** Shorten it to 3 to 5 sentences that keep the owner's context: profession and role, field and for whom, what they are known for. Use only facts the current text gives.
2. **Then the items, one decision each:** keep it as it is; shorten it (fewer words, the same meaning and the same hedges); merge it with another item that says the same thing (the merged item joins both bases with ` · `); or remove it. Prefer the items that most shape a position on a subject. Every kept item keeps its basis.
3. **Show the draft** with the count (`N/1100`), then every item of the current file numbered, with its fate (`mantido`, `encurtado`, `unido a NN`, `removido`) and, for a changed item, the text before and after. A removed item stays in the note its basis links; say so.
4. **Grade, confirm, write.** Run `user-judge` with the current file as `evidence`. The owner approves all, or changes the fate of some numbers and sees the draft again. Write after a yes, as step 3 of "Steps" says; the removals are named in that same confirmation.

## Never

- Never write an item without a basis, or a basis that links a line that does not exist.
- Never write an item the owner did not state, and never sharpen or soften one they did.
- Never write a private person's name, or any text that matches a line of `privacy.blocked` in `config.json`.
- Never change a note's text, delete a note, or write anywhere outside the workspace other than appending a block ID to a line.
- Never write a draft that failed a blocking judge criterion, or one over 1,100 characters of text.
