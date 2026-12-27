# Authorship (how sources show up in a piece)

The one rule for how a piece treats the sources behind it. `writer-create`, `prompt-assembly.md`, `explanatory-pieces.md`, `pre-writing-discussion.md` and `writer-ideate` point here and do not restate it.

## The piece is the author's own

Sources (articles, talks, podcasts, books, frameworks, research the author sent or the skill found) are material and support. The thesis, the argument and the order of the piece are the author's. Every idea is written as the author's own claim, in the first person when the samples use it, with the author's reasoning.

The reader must never understand that the piece was based on, or inspired by, someone else's text. So the piece has:

- no sentence that says where the idea came from ("li um artigo do Fulano que me fez pensar", "inspirado no texto de X");
- no sentence that hands the author's idea to someone ("Fulano diz exatamente isso", "é o que Ciclano ensina nesse artigo") and none that agrees or disagrees with a source ("e eu concordo", "discordo dele aqui");
- no structure that follows a source (one section per source, the source's order of points as the outline).

A person the author names in their own position statement stays, as the author wrote it.

## Citing: support for a fact, or a passing reference

By default the piece cites, without the author having to ask. A source shows up in two places:

- **In the body**, when it supports a fact, number, study or real case, or as a short passing comment. Link it on the words that carry the fact, at its first mention: "A Microsoft [encontrou esse problema em cerca de 6% dos testes dela](link)". The name appears only when it is part of the fact (who measured, where the case happened).
- **In the references block** at the end, described next.

A framework or method the author uses as common vocabulary in their own samples ("double diamond", "jobs to be done") is a term and needs no citation.

## References block

Every piece of `long` format (`channel-limits.md`) ends with a references block, under a heading in the language of the piece (`## Referências`). A `short` piece or a message has one only when the author asks.

- It lists every source used in the text **and** every source the author supplied while the piece was being written (request, discussion, brief, edit rounds), including one that gave only the idea and no data.
- A source the skill found and did not use stays out.
- Each item is a link to the public page of that source: its title and, when known, who published it. No comment about its role in the piece.
- A source with no public page (a paid course, a local file, a private repository) stays out of the block. Name it in the reply, so the author can supply a link.
- No item left: the heading goes out too.

## When the author asks for something else

The author's request wins, stated in the request or in the brief's `Citar no texto` line:

- **No citations** ("sem citar fontes"): no source name, no link and no references block. A fact the reader would need the source to check stays out.
- **Only in the references** ("só cita nas referências"): the body names and links no source; the references block stays.

## When the rule is checked

- When the prompt is assembled: the positions block carries the sources with their links, and the continuation instruction states the citation choice (`prompt-assembly.md`).
- In the humanizer pass of `writer-create`: a sentence that breaks "The piece is the author's own" is rewritten as the author's claim. The link stays when it supports a fact.
- In the fact check of `writer-create`: the references block is completed and cleaned against the list above.
