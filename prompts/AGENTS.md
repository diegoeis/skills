# prompts/

Prompts to paste into any AI chat. No tools, scripts or install step.

## Conventions

- One prompt per file, flat: `prompts/<name>.md`. No subfolders.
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

## Sensitive data

This repo is public. Never commit names of people or companies (public figures used as personas are fine), emails, phones, personal IDs, tokens, keys, passwords, absolute paths (`/Users/<name>/...`), project or vault addresses, or internal URLs. Use placeholders like `<company>` or `<path-to-notes>`. The pre-push guard (`maintainers/scripts/check-sensitive.sh`) blocks most of this, but it does not replace a careful read.
