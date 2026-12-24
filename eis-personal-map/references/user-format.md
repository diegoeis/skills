# USER.md

`USER.md` tells any agent who the owner is and how they think: who they are, their principles, their beliefs, the way they reason and what they reject. It has two uses. It is the **context every FAQ answer is drafted from** (`faq.md`, "The owner's context"): knowing the owner's profession and field tells how to frame a subject. And agents use it to understand the owner's tendencies when no FAQ answers the question, **never** to fabricate a position. One file, in the workspace: `eis-ops/personal-map/USER.md` (`config.md`).

## The file

```markdown
# USER

## Quem sou
3-5 sentences: what the owner does, what they work on and what they are known for.

## Princípios
- Principle in one sentence. — declarado 2026-11-02 · [[Meus princípios e valores#^integridade]]
- Principle the owner said in the conversation. — declarado em conversa 2026-12-09

## Crenças
- ...

## Como raciocino
- What evidence the owner trusts, how they decide, the frameworks they use. — basis

## O que rejeito
- Positions or practices the owner rejects. — basis
```

- **No front-matter.** The file starts with its title line, so the owner can copy it as it is into any tool (an agent's user profile, a system prompt, a chat). Its path says what it is. A file that has a front-matter block gets it removed on the next write, shown in that write's confirmation.
- **The title** is one `# ` heading: `# USER`, or `# USER — <name>`. It is written once, at creation, and never rewritten.
- **The sections** are the five `labels.user_*` of `config.json`, in that order, each a `## ` heading. No other `## ` heading is added, and none is removed, even when empty.
- **"Who I am"** (the first section) is prose, 3 to 5 sentences, written only from what the owner confirmed: what the owner does (profession and role), the field they work in and for whom, and what they are known for. It is the only section that is not a bullet list.
- **The other four sections** are bullet lists. One sentence per bullet, at most 25 words before the basis. No duplicates across sections.

## The limit

The file holds **at most 1,100 characters of text**. The count is the "Who I am" text plus the sentence of every bullet, before its ` — ` basis, spaces included. The headings, the bullet marks and the bases don't count: the bases keep every item traceable, and the limit keeps the file small enough for every skill and agent to read in full as context. So `USER.md` holds the owner's context and the items that most shape their positions; the detail stays in the notes the bases link.

Count with the rule above and show the count as `N/1100` with every draft. A file already over the limit is read and shown as it is, with its count; while it is over, a write that adds text is refused, an edit or a removal that makes it shorter is allowed, and `pmap-user --fit` proposes the cut.

## The basis

Every bullet ends with ` — ` and its **basis**. A bullet without a basis is never written. Two forms, in the map language:

- **Declared, with its source**: `declarado YYYY-MM-DD · <source>` (`declared` in English, `declarado` in Spanish) when the owner stated it somewhere that can be opened again. The date is the day the item entered `USER.md`. The source is a link to the exact line of a note of the notes folder, `[[Note#^block-id]]` (or `[[Note#Heading]]` when the statement is a whole section), or a URL when it is not a note: a URL is a `<source>` of this form, not a third form. Several sources are separated by ` · `. Pasted text or an attachment with no lasting link is not a source.
- **Declared in conversation**: `declarado em conversa YYYY-MM-DD` (`declared in conversation`, `declarado en conversación`) when the owner said it in the session and there is nothing to link.

**Block IDs in the owner's notes.** To link one line of a note, append ` ^block-id` to the end of that line (letters, digits and hyphens, lowercase, unique in the note; reuse the line's block ID when it already has one). This is the only change the plugin ever makes outside the workspace. Never change the line's text, and show every line that gets a block ID in the diff before writing.

Links outside the map are not checked against map files: a note or a URL is written as the owner gave it.

## Rules

- Every item is the owner's own statement. The skill proposes wording, never a new position, a motive, a date or a qualifier the owner did not state.
- No private people's names, and nothing that matches a line of `privacy.blocked` in `config.json` (`config.md`).
- An agent that uses `USER.md` to anticipate a position says it is a tendency read from `USER.md`, not a recorded answer (`lookup.md`).
- An existing `USER.md` is read as it is (over the limit included, "The limit"): a file with a different title or extra text is listed and shown, never rewritten to fit this page. Only the lines the owner asked to change are written, plus the removal of a front-matter block ("The file").
