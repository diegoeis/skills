# Prompt assembly

How `writer-create` builds the single generation prompt. Read before assembling. The order and the budget rules are not stylistic preferences; each comes from a paper cited in the maintainers' PRD.

## Why one prompt, one generation

The draft is produced by **continuation**: the model receives the author's material and the author's opening lines, and continues. It is never asked to "write about X" and then rewritten in a second pass. Continuation preserves the author's markers (Jemama & Kumar 2025: 99.9% style agreement); rewriting a finished text into the author's style loses them (Zeng & Nini 2026: failed every forensic verifier). A humanize-then-style pipeline is two rewrites and is worse than either alone.

## Order of the prompt

Fixed blocks first, variable blocks last. The fixed part is identical for every request that uses the same sample set, so the provider's prompt caching serves it at a fraction of the cost on repeat calls.

```
[1] guardrails.md            fixed
[2] samples (budgeted)       fixed per sample set
[3] corrections.md           fixed (grows over time)
[4] positions                per request
[5] author snippet           per request
[6] continuation instruction per request
```

### [1] Guardrails

The contents of `voice/guardrails.md`, introduced as constraints the text must respect. They describe generic AI tells to avoid. They do not describe the author. Introduce them as **yielding to what the samples visibly do and to the corrections wherever they conflict**, and say this explicitly in the prompt. Without the precedence statement the model averages the two and the result is neither the author nor a generic human.

### [2] Samples

Texts from one sample set, `voice/samples/<set>/`, chosen from the channel the user named as `channel-limits.md` describes. Never mix sets (Wang et al. 2025: the same model scores 96% on email and 20% on blog; voices differ by channel). Never chosen by topic similarity to the request (Wang et al.: topic-matched exemplars reduced attribution).

**Every sample of the set enters, with an equal share of a fixed 1000-word budget.** The budget is a constant, not a config value. With N samples in the set, each gets ⌊1000 / N⌋ words (5 samples → 200 each). Filling the budget with two long texts and dropping the rest cuts the effective number of exemplars, and Wang et al.'s plateau assumes the exemplars are present.

How to fill each sample's share:

- **Whole paragraphs only.** Never cut inside a paragraph. A paragraph that would push the sample over its share is skipped.
- **Opening first, then closing.** Take paragraphs from the start of the text until about half the share is used, then paragraphs from the end until the share is full. Middle paragraphs enter only if the opening and closing together leave room. Openings and closings carry the author's structure (how they start, how they land), which is why they are preferred over middle slices.
- **A sample shorter than its share enters whole.** Leftover words are not redistributed to other samples; predictability of cost matters more than squeezing the budget.
- **Order by date, oldest first**, unless the sample frontmatter says otherwise. Stable order helps caching.

Introduce them as "opening and closing passages from texts written by the author", one block per sample separated by a marker, and nothing more. Do not summarize them, do not describe their style, do not point out what they have in common. Description is what the paper shows the model does badly; the raw text is what it uses well.

### [3] Corrections

The full contents of `voice/corrections.md`, verbatim, in the order they were recorded. Each entry is a pair: a passage the model once produced that the author rejected, and the author-confirmed explanation of what was wrong and how to fix it. Introduce them as "earlier drafts the author rejected, with what was wrong". Never summarize or dedupe this file; Cho et al. 2025 attribute ~75% of TICL's gain to the explanations, and they work as accumulated context.

### [4] Positions

Two sources, both introduced as "the author's positions on this topic, with the reasoning and references the author uses":

- **The request.** Whatever the author said in the request about what they think and why, as they said it.
- **The personal map.** The entries and the USER items that `pmap-faq --lookup <topic> --type opinion --user` returns for the topic. See `personal-map.md` for the call, what comes back and how the three parts are ordered in the block.

The draft defends these positions with this reasoning. References the author gave are material for the argument; how the draft cites them follows `authorship.md`. Where the request and an entry disagree, the request wins (it is the more recent statement).

Entries are input for thinking, never prose to paste. Reciting an entry almost verbatim is a rejection that repeats: restate the idea inside the piece's own argument; two or three entries braided together beat one entry restated.

With a brief (`writer-create --brief`), its `Author's position` stands for the request and is the whole position: an entry adds nothing the brief does not say (no example, list of roles or company case taken from the entry's older text, even when the brief names that entry; an entry rewritten on the day of the discussion can still carry sentences from before it). The lookup only confirms the brief and flags a divergence in the report. The block also carries the brief's `Thesis`, its `Sources` (the only material the draft may draw on, cited as its `Citar no texto` line says) and its `Objections` with the author's answers. The brief's `Outline` goes into [6] as the order of the piece, with the points of `Open gaps` named as left out.

Neither source has anything on the topic — including when eis-personal-map is not installed or finds nothing: generation continues, and the block says so explicitly ("the author has not stated a position on this topic; do not take one"). The draft then describes, reports or asks, and never argues a stance. The plugin never fills the gap with a plausible position.

### [5] Author snippet

The opening sentences the author wrote for this piece, if they gave any. Wang et al. 2025 found seeding the generation with the author's own first ~50 words was the single largest gain in the text being judged human. When absent, continue without it.

### [6] Continuation instruction

One short instruction: continue the text in the same voice as the samples, defend the positions given as the author's own claims, respect the guardrails, and produce a complete piece for the channel named. Add the authorship line from `authorship.md`: by default, "write every idea as the author's own; link a source on the words that carry its fact; never say the text came from a source, attribute the author's idea to one or agree with one", plus, only when the piece takes a references block, "end with the references block" and the list of sources and links that go in it. When the author asked for another citation choice, state that one instead. Add the facts line from `facts-and-examples.md`: "state as real only the facts, numbers and cases given above; announce any invented example as hypothetical in the sentence that introduces it". Add the opening line: "open with the subject itself; a question to the reader, a short scene or an exercise is an exception, used only when this piece needs it". Add, as the user wrote them, the `User rules` (`data-root.md`) that apply to the text of this piece. When the channel has a character limit (`channel-limits.md`), state it as a hard cap in characters with spaces, aiming at 85–95% of it. Nothing else: no persona, no "you are a skilled writer", no restatement of the style.

## What never enters the prompt

- A description of the author's style, generated or hand-written. That includes `voice/voice-fingerprint.md`: it is the style judge's answer key (`eval-report.md`), not material for the generation.
- Samples from more than one set.
- Samples picked because they are about the same topic.
- A summary of `corrections.md`.
- A position the author has not stated, in the request or in the personal map.
