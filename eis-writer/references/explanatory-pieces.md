# Explanatory pieces (teaching a concept, standard or practice)

Extra rules for a piece whose job is to teach, on top of `writer-create`. They come from rejected drafts; positions still come only from the author.

## Framing and structure

- Frame around the concept and the problem it solves, not around one vendor's tool. Tool-specific details (file names, paths, flags) appear only as parallel examples across several tools: a piece that keeps repeating one product's name reads as that product's manual.
- When the author asks to restructure, send the outline first (headings with a bullet of what each covers, a word estimate) and wait for approval before writing. After a rewrite, paste the full body in the chat when the author asks to read it.
- Teach with concrete examples: vague-versus-verifiable instruction pairs, a minimal template in a code block, a directory tree, a before/after that shows the root-cause fix. Mixed or negative evidence gets its own section, so the piece does not sell the practice as magic.
- Start code-block templates at heading level 2 or lower: a line beginning with `# ` inside a block can be read by Markdown tools as a second title.

## Sources

- Research before writing: official documentation plus independent sources (papers, surveys, real repositories). Say plainly what was and was not checked.
- Facts of a tutorial come from official documentation read now; the author's stance comes from the brief or the request. Flag in the reply any position that is not in the author's own words, for the author to confirm.
- Research the author pastes (a chat-assistant summary, say) is a lead, not a source: open each primary link, keep only the numbers and claims the page states, and drop (and report) the rest. A rule quoted from a repository must exist in the current file; otherwise paraphrase what the file does say.
- The research backs the facts; the piece names or links it only as `authorship.md` says. When the author asked to cite, link every cited source inline at its first mention and keep the references list at the end; a list at the end alone is not enough.
