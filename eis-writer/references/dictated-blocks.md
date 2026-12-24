# Dictated blocks into an existing document

For when the author dictates by voice, block by block, and wants the speech turned into organized text inside a document they are already writing (process docs, onboarding guides, internal handbooks). This is not the generation pipeline: no sample set, no draft file in `drafts/`, no judges, no prompt assembly. Say in the reply that the humanizer pass and the judges did not run.

## Procedure

1. Read the whole target document before the first block, so the new text matches the tone, heading levels and vocabulary already there. Keep any opening the author already wrote in the block and continue from it.
2. Confirm readiness in a few lines and wait. The author dictates in pieces; a first message with one sentence is the start, not the whole block.
3. Write each dictated piece straight into the file, under the heading the author named. Pasting the text in the chat is not a substitute.
4. Later pieces usually refine the same block. Rewrite the block as a whole so it reads as one text; do not append a sentence per audio fragment (that repeats ideas).
5. Reply in one to three short sentences: what went in, and what the author must decide. Do not read the text back.
6. The author may edit the same file while dictating. Read the block again right before any rewrite larger than one line: an edit built from an earlier read can silently overwrite the sentence the author just changed. When the diff shows a line of theirs was replaced, say so and offer to restore it.

## Edits to blocks already written

- A block that names one role but applies to the whole area: rename the heading to the wider audience, add one line saying it holds for every role, and drop the role as the subject of each sentence rather than swapping in another label. Then point out neighbouring headings that still carry the narrow wording and ask before touching them.
- "Bring me the outline": list the headings, show them as a nested list with the blocks the author named in bold, and report structural problems found on the way (a block under an unrelated parent, skipped heading levels, a tool explained after its first mention).
- "Where would you put X": give one recommended place with the reasons, one alternative with its cost, and ask before moving anything.
- When the author names the parent block and its children, move the existing text unchanged under the new heading and say which position you chose. The author may then move it, so read the headings again before the next outline.
- An instruction about a companion deck does not change the document, and a change the author postpones stays out of the file.

## Shape of the text

- Short opening line, one framing paragraph, then a bullet list with a bold label per item when the author enumerates things to understand or do; one closing line.
- Unambiguous over elegant: name the subject in every bullet and give the concrete time frame the author said instead of "now".
- Long-lived documents carry no dates, no people's names and no references that age.
- Light humor only where the author asked for it, one touch per block. A joke you add is your content, not theirs: say so and offer to remove it.

## Garbled speech-to-text

- Transcripts arrive with wrong words. Reconstruct from the surrounding meaning when the intended word is clear.
- When a sentence stays ambiguous, leave it out of the file and ask for that sentence only. A guess written into the document puts words in the author's mouth.
- A fragment with no content ("and not", "in parallel") changes nothing: say it was cut off and ask the author to repeat it. Do not infer an instruction from it.

## Building a block from the author's existing notes

- "Look in my notes" about a topic: search by file name first, then by content. A published article of the author on the topic is the source to use; meeting transcripts and third-party notes are not.
- Adapt the article from first-person essay to the document's voice: keep the author's structure and lines, cut the essay framing, book references and images unless asked.
- Compare the article with the blocks already in the document and report any contradiction. Ask which holds; do not pick one silently.
- A personal essay can carry labels that read badly in an official company document (classifying colleagues, who is liked or disliked). Leave those out and say so, so the author decides.
- Close the reply with the list of what was left out of the source, so the author can ask for any of it back.

## The author's own writing rules in a document that is not their voice

When the author asks for their writing rules to be followed in an internal document (a process doc, a brief), apply only `voice/guardrails.md`, `voice/corrections.md` and the paragraph and sentence length of the samples, as a correction pass: only on text that is not the author's, only sentences that break a rule, no fact changed, nothing added, and the document must not come out longer. The document keeps its own voice (no first person singular if it speaks as a team, no message slang, no new rhetorical questions).
