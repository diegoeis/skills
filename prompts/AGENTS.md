# prompts/

Prompts to paste into any AI chat. No tools, scripts or install step.

## Conventions

- One prompt per file, inside one category folder: `prompts/<category>/<name>.md`. No files at the `prompts/` root (except this file and `CLAUDE.md`) and no deeper nesting.
- Categories:
  - `product-management/`: product strategy, PRDs, user stories, team topology, pitches.
  - `mentoring-leadership/`: coaching, mentoring, hiring interviews, leadership frameworks.
  - `writing-messages/`: messages, outlines, meeting notes and follow-ups.
  - `random/`: anything else (image/video generation, health, personal).
- Put a new prompt in the category that matches its main use. Create a new category only when several prompts fit none of the above; name it in lowercase kebab-case and add it to this list.
- File name: lowercase kebab-case ASCII slug of the prompt title (no accents, no leading "prompt").
- The file starts with the YAML header below, then `# <Prompt name>`, then the prompt body. The H1 is the prompt name only: no "Prompt"/"Prompt -" prefix, no dates, no extra words.
- Keep only the current version of a prompt. No dated headings, changelogs or old versions; git keeps the history.
- A prompt copied or adapted from elsewhere credits the source stated with it in `author:`. Never guess a source.
- No vault-only frontmatter (`tags`, `aliases`, `created`...).

## YAML header

```yaml
---
name: <file name without .md>
description: <what the prompt does, one sentence>
type: prompt
author: <Diego Eis when it is his; else the original source as "Name (URL)">
---
```

## Sensitive data and shareability

See the root `AGENTS.md`. In short: a prompt must work for anyone, with placeholders (`<company>`, `<path-to-notes>`, `<your-name>`) instead of the author's names, paths, vault, accounts or keys.
