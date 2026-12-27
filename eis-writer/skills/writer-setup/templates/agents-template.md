# AGENTS.md

Writer workspace of the eis-writer plugin. Its skills own every file here. This file points to the files below and holds the user's own rules.

## Writing as the author

Find a theme with `writer-ideate`; write with `writer-create`. Never write in the author's voice from these files by hand.

How the author writes (style, tone, structure) is defined only by:

1. `voice/corrections.md`: what the author rejected, and why. Append-only, via `writer-calibrate`.
2. `voice/samples/<channel>/`: texts the author wrote. Never edit them.
3. `voice/guardrails.md`: signs of machine text to avoid. The two above win over it.

## Other files

- `config.json`: channels and their settings (`writer-setup`).
- `voice/voice-fingerprint.md`: the style judge's answer key, never a writing prompt.
- `ideation/sources.md`: theme sources. Only the author edits it.
- `ideation/briefs/`: briefs for `writer-create --brief`.
- `drafts/`: one file per piece, edited in place.
- The author's positions come from eis-personal-map (`pmap-faq`). Never invent one.

## User rules

Any agent adds a rule here when the user states one that lasts beyond the current piece: one bullet, in the user's words. Corrections of style, tone or structure go through `writer-calibrate`, only when the user asks to keep them.
