# Pre-writing discussion

Followed by `writer-ideate` (Step 4) once the author picks a theme, and so also when the author asks to discuss a piece before it is written ("vamos discutir antes de escrever", "let's talk it through first"). The goal is a closed brief: the thesis, the author's own case, the objections answered and the sources verified. The piece is generated only after that, by `writer-create` from the brief. Its "Revision rounds" section also governs `writer-create` edits after delivery.

## Procedure

1. **Read the source** with any tool the session has for it. A video page gives only its description: get the transcript with whatever the session offers, and say when you could not. Summarize in short bullets: the numbers, who did what, the contested part. Flag measurement caveats (announced vs executed, figures that cannot be summed, "% of announcements" vs "% of people"). Read the passage on the thesis with the text around it: a source often bundles the thesis with a second claim the author may reject, and that split can become the author's angle. Ask the author about it explicitly, with the possible answers spelled out.
2. **Look up the author's recorded positions** on the theme with `pmap-faq --lookup <theme> --type opinion --user` (see `personal-map.md`). Say plainly when nothing comes back, including when eis-personal-map is not installed. Offer matching entries as *possible* links, never as the spine; when the author calls a link weak, drop it without arguing. Positions come from three places, shown in the first turn: the lookup block printed as returned (rank by meaning and also search the answer bodies, since titles alone miss matches); the author's earlier drafts in `drafts/`; and the author's own notes on the theme, which are their statements but are not in the map. Name the last two as outside the map and read them without waiting to be asked. Point out when a new statement contradicts an earlier draft or a map entry, and ask which one holds; the newer one is usually the better example.
3. **Bring local data when the source is global.** Look for figures from the author's own market (official statistics, industry bodies, press reports of named cases) without waiting to be asked. Keep confirmed facts apart from community rumor and say which is which. Take every source URL from a search result or from the page itself, never from a remembered identifier: a guessed DOI or ID opens an unrelated paper. A figure seen only in a search snippet is a lead: open the page before it enters the piece. A source you found whose primary page was not opened stays out and is named in the report. One the author supplied still goes in the references block (`authorship.md`), but no fact is taken from it until its page is opened.
4. **Every number you bring to the discussion carries its source inline** (how the piece shows it is in `authorship.md`): outlet, link, what exactly it measures, and its period or cutoff.
5. **Pull a named author's positions only on request.** Read a few of their pieces, then report each position with a short quote and the link, and point out where it supports or contradicts the author's thesis.
6. **Challenge the thesis** with objections the author must answer. Phrase each one as a concrete question with the reason it matters, in plain terms (an abstract label alone is not a question).
7. **Propose an outline** built only from the author's stated points, and list the open gaps. Whatever the author leaves unanswered stays out of the text.
   After each round, list what is closed, propose the outline (each section tagged with the statement of the author it comes from) and the open gaps, with a safe default for those that do not block writing.
8. **Close** once the author confirms the outline or the gaps are closed: `writer-ideate` saves the brief. The positions given in the discussion go in its `Author's position`; `writer-create` takes them as the author's position from the request.

## How the author answers

- Answers often arrive dictated by voice, with transcription errors. Restate what you understood as a numbered list, say it was corrected from dictation, and ask the author to repeat any sentence that stays unclear instead of guessing.
- When the author answers a different question from the one asked, restate the question in one concrete sentence with examples of an answer. An abstract label ("accept the intensity", "real cost") is what could not be answered.
- "Say nothing about the company" is total: no company name, no "where I work", and no fact about the company taken from an earlier draft or note, even one the author wrote. Keep only the general opinion behind the fact.
- Do not ask whether the piece cites its sources: it does, as `authorship.md` says, always subordinate to the author's argument. The source that seeded the idea goes only in the references block, never in a sentence about where the idea came from. When the author asks for something else, it goes in the brief's `Sources` as `Citar no texto`.

## Revision rounds

- The author replies quoting the draft, with bullets per section or literal instructions ("remove this sentence", "put this in the last line: …"). Apply exactly that: integrate the author's wording nearly verbatim in the named place, touch nothing else, and show only the changed passage.
- Expect cuts of secondary material (third-party positions, extra data sections). Keep outside voices and supporting data short and subordinate to the thesis, so cuts are cheap.
- When a cut changes meaning (removing an attribution turns a quoted claim into the author's own claim, or leaves a phrase repeated), point it out in one line and ask. Do not fix it silently. The same goes for what a replaced or removed paragraph orphaned (its heading, the next paragraph's connective, a bold question that was its conclusion): ask before changing it.
- A content addition the author dictates can contradict sentences elsewhere. Apply it verbatim (dictation cleaned up), leave the rest untouched, and list each contradicted passage as a numbered question; the answers are the next round's content.
- "Change this, what I defend is..." gives the position, not the final text: build the replacement from the author's sentences in their order (typos fixed, grammar habits kept) and paste that passage in the reply, since it is the only part the author has not read.
- List separately every change the round forced that the author did not ask for (a paragraph cut because it now argues against the thesis, a closing line of yours replaced by theirs).
- When two sets of items are open at once (style corrections awaiting confirmation, content points just answered) and the author says "apply these corrections", apply both and say that this is how you read it.
- A round that changes what the text says records no voice correction. Check each new statement against the personal map: name the entry it contradicts as a numbered question, and list the new positions that exist only in the draft.
- An opening or closing line you invented is the first thing to contradict the thesis once the author sharpens it: state the thesis back in one sentence before writing those lines.

## Examples from the author's own work

Examples the author gives from their own company or work are explicit input and may go in the text. Ask how much detail is fine before using internal specifics. Never add client names or sensitive internal data.
