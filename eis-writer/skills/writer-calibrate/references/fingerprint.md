# Fingerprint mode

How `writer-calibrate --fingerprint` creates or updates `voice/voice-fingerprint.md`.

The fingerprint answers one question: what makes a reader say "this author wrote this"? It is the answer key of the style judge (`../../../references/eval-report.md`). It is a description written by a model, and the research behind the plugin found such descriptions unreliable (Jemama & Kumar 2025; Kim & Jurgens 2026). Two things keep this one honest: it never enters the generation prompt, and every pattern carries a passage quoted from the author's texts. Writing it automatically is the author's decision, not a result from the papers.

## Evidence

- The texts are the samples and the extra sources (next section), nothing else. Read every sample of every set in `voice/samples/` in full, on every run. Do not read drafts, `corrections.md`, or `guardrails.md` as a source of patterns.
- A pattern counts when it shows in more than half the texts of a set. Below that it is one text's habit, not the author's.
- Every pattern carries one passage copied from one of the texts, character for character. No passage, no pattern.
- The rule is checked set by set. A pattern that passes in every set carries no label; one that passes in only some carries those sets in parentheses at the end of its line, e.g. `(blog)`.
- `Never does` is the one section built from absence. Take its candidates only from the tells listed in `voice/guardrails.md`, and keep one only when no text of any set does it. These lines carry no passage. No candidate passes, or there is no `guardrails.md`: the section says so in one line.

## Extra sources

The author may give more of their own writing in the request: files, folders, wikilinks, URLs. They widen the evidence; they never become samples, and nothing is copied into `voice/samples/`.

- Read each one in full. A folder means every text file directly in it. From a URL, keep the body of the piece only: no menus, comments or related links.
- They count in the set the author names for them ("posts do meu blog" counts in `blog`). With no set named, they form a set of their own, `extra`.
- A source that cannot be read, or whose text is not the author's own writing as far as the page shows (an interview, a page of quotes), is left out and named in the summary. Never fill in from memory what a source says.
- The list of sources used goes in the `sources` field of the file's frontmatter, one entry per source with `source` (the path or URL as given) and `set` (the set it counts in). A run with no source in the request reads the ones listed there again, so a later run does not drop them without the author saying so. The author removes one by saying so; a request with sources adds to the list.

## What a pattern is

Something a reader could check in a new text: where the first sentence starts, who the text speaks to, how long a sentence runs before a short one, a word the author reaches for. Not a quality ("clear", "direct", "engaging") and not a topic.

One line per pattern, in the imperative, in the language of the samples. Under it, the passage as a blockquote, and under the passage one line naming the text it was copied from: `Fonte: <path>` for a sample (relative to the workspace root) or the path or URL as given for an extra source. The reference is a record for the author to go back to; nobody has to open it.

## The file

Read `../../writer-setup/templates/voice-fingerprint.md` and keep its frontmatter (with `sources`), its intro and its five headings, in that order. Replace the comment under each heading with the patterns. At most five patterns per section; when more pass, keep the ones that show in the most samples. A section with no pattern that passes the evidence rule keeps its heading and one line saying so. Set `updated` to today.

The file is replaced whole on every run: it is derived from the texts, so it is never patched. Keep it shorter than the 1000 words of samples a generation reads.

## What this mode never does

- Ask the author anything.
- Edit, trim or fix a sample, or copy an extra source into `voice/samples/`.
- Write any file other than `voice/voice-fingerprint.md`.
- Put the fingerprint into a draft or a generation prompt.

## Summary

```
STATUS: OK | WARN
Fingerprint: <path> · <n> padrões · <n> amostras (<sets>) · <n> fontes extras
```

`WARN`, with one line of reason each, when a set has fewer than three texts, a section got no pattern, or a source was left out (name it). Nothing else: no commentary on the author's style.
