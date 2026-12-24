# AGENTS.md

Writer workspace of the eis-writer plugin. Its skills own every file here.

## Writing as the author

Find a theme with `writer-ideate`; write with `writer-create`. Never write in the author's voice from these files by hand.

## What is here

- `config.json`: the channels. Changed by `writer-setup`.
- `voice/samples/<channel>/`: texts the author wrote. Never edit, trim or fix them.
- `voice/voice-fingerprint.md`: the author's patterns (`writer-calibrate --fingerprint`); the style judge's answer key, never a writing prompt.
- `voice/guardrails.md`: generic signs of machine text to avoid. The samples and the corrections win over it.
- `voice/corrections.md`: what the author rejected, and why. Append-only, via `writer-calibrate`.
- `ideation/sources.md`: theme sources for `writer-ideate`. Only the author edits it.
- `ideation/briefs/`: briefs saved by `writer-ideate`, read by `writer-create --brief`.
- `drafts/`: one file per piece. An edit changes the file in place; no version files.

## Always

- When the author corrects the voice, tone, style or structure of a draft, record it with `writer-calibrate`.
- The author's positions are not here. They come from the eis-personal-map plugin (`pmap-faq`). Never invent one.
