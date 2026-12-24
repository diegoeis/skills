# Workspace and config

Everything the plugin keeps for the owner lives in `eis-ops/personal-map/`, in the folder the owner chose (shared rules: `../eis-ops/rules.md`). The owner's notes live in their **notes folder** (for example an Obsidian vault), never in eis-ops.

```
<folder the owner chose>/eis-ops/personal-map/
├── config.json     settings: the notes folder, the language, the section labels, the FAQ folder, the categories
├── USER.md         who the owner is, their principles, beliefs, reasoning and rejections (user-format.md)
├── faqs/           the FAQ files, FAQ - <about>.md (the default FAQ folder: faq.md)
├── faqs.json       the list of FAQs, read by other plugins and agents
├── questions.json  the list of questions, one entry each, read by other plugins and agents
└── faq-review/     the duplicate review proposals, <YYYY-MM-DD>.md (faq.md, "Duplicate review")
```

`USER.md`, the FAQ files and `config.json` are the source. `faqs.json` and `questions.json` are derived indexes: they are rebuilt from the files after every change and are never the place to fix something.

Never store the workspace, a copy of it or a pointer to it (other than the shared eis-ops pointer) anywhere else.

## Finding the workspace

Every skill looks for it in this order and stops at the first hit:

1. A path given in the request (`--config <path>` or in prose): the chosen folder, its `eis-ops/`, `eis-ops/personal-map/` or the `config.json` itself.
2. The eis-ops pointer: `python3 ../../eis-ops/eis_ops.py find` (from a skill's folder). On `found`, the workspace is `<path>/personal-map/`.
3. `eis-ops/personal-map/config.json` at the root of a folder connected to the session, or one level below it. Without folder connection, the session's working directory counts as the connected folder.

Nothing else: no searching parent folders or home directories.

## config.json

```json
{
  "schemaVersion": 1,
  "notesFolder": "/absolute/path/of/the/notes/folder",
  "vault": true,
  "language": "pt-BR",
  "labels": {
    "user_who": "Quem sou",
    "user_principles": "Princípios",
    "user_beliefs": "Crenças",
    "user_reasoning": "Como raciocino",
    "user_rejects": "O que rejeito"
  },
  "faqsFolder": "",
  "categories": ["work", "personal"],
  "privacy": { "blocked": [] },
  "judges": { "maxRounds": 2 }
}
```

- `notesFolder` (required): absolute path of the folder with the owner's notes. It is where `--from <note>` looks for a note, where a `[[link]]` in `about`, `related` or a USER basis resolves, and the only folder outside the workspace a skill may write to (one block ID at the end of a line, `user-format.md`). It must exist; the plugin never creates it.
- `vault` (default `true`): the notes folder is the root of an Obsidian vault.
- `language` (required): the language of the map (`pt-BR`, `en`, `es`…), set at setup from the language the owner writes in. Every text the plugin drafts is written in it.
- `labels` (required): the five `USER.md` section headings, in the map language (`user-format.md`). The order of the keys above is the order of the sections.
- `faqsFolder` (optional, `""`): the absolute path of the folder for the FAQ files. Empty means `eis-ops/personal-map/faqs/`. Changing it moves no file: the FAQs in the old folder stay there.
- `categories` (optional): the root tags of the FAQ categories, one word each (letters, digits, `-`, `_`; no `/`). Without it, `["work", "personal"]`. A tag equal to a root, or starting with `<root>/`, is a category. The categories live here: the personal map reads no other plugin's config.
- `privacy.blocked` (optional, `[]`): lines the plugin never writes. A plain text matches without case; a line between slashes (`/.../`) is a regular expression.
- `judges.maxRounds` (optional, `2`, range 0–5): how many fix rounds a judge gets (`evaluation.md`).
- Keys the owner added by hand are kept.

## faqs.json

The list of FAQs, for other plugins and agents. Two-space indentation. The FAQ files are the source (`faq.md`); `faqs.json` is a copy, rebuilt by `pmap-faq` after every change.

```json
{
  "schemaVersion": 1,
  "faqsFolder": "",
  "faqs": [
    {
      "path": "FAQ - Reuniões.md",
      "about": "Reuniões",
      "description": "Como o dono trata reuniões de time.",
      "related": ["Trabalho remoto"],
      "questions": 2,
      "category": "work"
    }
  ]
}
```

- `faqsFolder`: the value of `faqsFolder` in `config.json`, or `""` for the default folder. The FAQ file is `<FAQ folder>/<path>`.
- `about`: the text inside the FAQ's `about` link (`faq.md`, "About"). Never empty. It may differ from the file name: the file keeps the name given at creation when `about` changes.
- `description`: the file's `description`, or `""`.
- `related`: the texts of the `related` links, in file order.
- `questions`: how many questions the file holds.
- `category`: the FAQ's own category tag (`faq.md`), `""` when it has none.
- One entry per file, sorted by `about`. No other keys per FAQ.

## questions.json

The list of questions of every FAQ, one entry per question, so an agent finds a question without opening the files. Same folder as `faqs.json`, two-space indentation, rebuilt with it.

```json
{
  "schemaVersion": 1,
  "faqsFolder": "",
  "questions": [
    {
      "faq": "FAQ - Reuniões.md",
      "about": "Reuniões",
      "question": "Quando uma reunião vale a pena?",
      "type": "opinion",
      "heading": "Quando uma reunião vale a pena?",
      "sources": 2
    }
  ]
}
```

- `faq`: the FAQ file's name (the `path` of its entry in `faqs.json`); `about`: its `about`.
- `question`: the question's text; `heading`: the exact text after `## ` on its line, to find the block.
- `type`: `how-to`, `explainer`, `opinion`, the value written in the file when it is another, or `""` when the question has none.
- `sources`: how many `Source:` lines the question has. The sources themselves are only in the file.
- FAQs sorted by `about`, questions in file order. No other keys per question.

**How an agent reads it**: filter `questions` by `type` and `about` (or by the words of `question`), then open only the matching blocks: in `<FAQ folder>/<faq>`, the block runs from the line `## <heading>` to the next `## ` line. Read the answer, its `Type:` and its `Source:` lines there. Never read every FAQ file to answer one question. The ready-made way to do this is `pmap-faq --lookup` (`lookup.md`).

**Refreshing both** (after every change to a FAQ file): read each file directly in the FAQ folder whose name starts with `FAQ - `, rebuild the two lists from them, keep every other key each JSON file had, and write them with two-space indentation. When one is missing, create it.

## Reading the map from another plugin

- Questions and answers, and the USER.md items that apply: `pmap-faq --lookup` (`lookup.md`). That is the one door; it is read-only and asks nothing.
- Direct reads are fine too: `faqs.json`, `questions.json`, the FAQ files and `USER.md`.
- Never write any of them from another plugin.
