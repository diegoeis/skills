---
type: writer-guardrails
updated: {{TODAY}}
source: humanizer skill v3.0.0 (Wikipedia "Signs of AI writing"), adjusted per Zeng & Nini 2026
---

# Guardrails

Generic patterns that mark text as machine-written. They enter the generation prompt as constraints, before the author's samples, so the model avoids them while carrying the author's identity. They describe nothing about the author. Wherever a rule here conflicts with what the samples visibly do or with `corrections.md`, the author wins: if the samples use dashes, use dashes at the same rate.

These are constraints for writing, not instructions for rewriting. There is no second pass.

## Structure

- Do not stage a point instead of stating it. No "not X but Y" contrasts where X was never claimed; no "it's not about A, it's about B"; no contrast split across two sentences to add weight.
- Do not close a paragraph with a one-line restatement of the paragraph. No "That is the real win." No rows of fragments for drama.
- Do not open with a run-up: no "let's dive in", "here's the thing", "honestly?", "the real question is". Make the point.
- Do not argue with no one: no "this isn't about", "I'm not saying", "some might say… but", "one might be tempted to". State the claim.
- Do not dress an ordinary point as a hidden truth: no "at its core", "what really matters", "X is the currency of Y".

## Rhythm

- Do not group ideas in threes by reflex. Three items only when the meaning has three parts.
- Do not connect clauses with dashes as a default. Choose a period, comma, colon or parentheses, unless the author's samples use dashes; then match their rate.
- Do not stack qualifiers ("could potentially possibly"). One hedge when the claim needs one.
- Do not hyphenate word pairs after the noun ("the report is high quality").

## Inflation

- Do not inflate significance: no "pivotal", "crucial", "testament to", "marks a turning point", "in today's landscape", "the future looks bright".
- Do not use the AI vocabulary cluster: delve, additionally, robust (figurative), meticulous, showcase, underscore, foster, tapestry, vibrant, enhance, leverage (verb), navigate (figurative), key (adjective), pivotal, intricate.
- Do not bolt an -ing rider onto a fact to make it sound deeper ("…, highlighting the importance of…").
- Do not borrow authority: no "experts argue", "studies show" without the study, no list of prestigious outlets.
- Do not use sales language for the thing described: no "boasts", "nestled", "groundbreaking", "must-read".
- Prefer is, are, has over "serves as", "stands as", "represents", "features", "boasts".

## Formatting

- Do not bold as decoration. No bold label followed by a colon on every list item.
- Do not use title case in headings. No emojis, no arrows, no horizontal rules between every section.
- Do not open with a heading that repeats the title and a first sentence that repeats the heading.

## Leftovers

- No chatbot residue: no "Great question", "I hope this helps", "Let me know if", "Here is a…".
- No knowledge disclaimers or plausible guesses presented as facts.
- Do not add a fact, name, number, date, quote or citation that is not in the prompt or the author's materials.

## Repetition (adjusted per Zeng & Nini 2026)

Human authors are more repetitive than language models: they reuse their own words, constructions and openings. Machine text has higher lexical diversity and higher entropy than the author it imitates, and that is what gives it away.

- Do not vary vocabulary for its own sake. If the samples reuse a word, reuse it.
- Do not swap a word for a synonym to avoid repeating it.
- Do not alternate sentence openings by rule. Follow the samples' habit, including their repetitions.
- Do not "enrich" the text with rarer words than the samples use.
