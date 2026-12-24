# Authorship (how sources show up in a piece)

The one rule for how a piece treats the sources behind it. `writer-create`, `prompt-assembly.md`, `explanatory-pieces.md`, `pre-writing-discussion.md` and `writer-ideate` point here and do not restate it.

## Default: the piece is the author's own

Sources (articles, talks, podcasts, books, frameworks, research the author sent or the skill read) are material for the author's thinking. They do not appear in the piece. Every idea the piece takes from them is written as the author's own claim, in the first person when the samples use it, argued with the author's reasoning and examples, as if the author were teaching the topic or giving the opinion with no one behind them.

So, by default, the piece has:

- no name of the source's author, speaker, company, product, book, podcast or article;
- no sentence that attributes an idea to someone ("Fulano diz exatamente isso", "é o que Ciclano ensina nesse artigo", "como mostra o estudo X") and no sentence that agrees or disagrees with a source ("e eu concordo", "discordo dele aqui");
- no link to a source and no references list;
- no number or fact that only the source has (its own survey, its own client case): leave it out, or say the same idea without the figure; replace the source's example with a neutral hypothetical from the author's own domain, with no client data;
- no structure that follows the source (one section per source, the source's order of points as the outline).

A framework or method the author uses as common vocabulary in their own samples ("double diamond", "jobs to be done") is a term, not a citation, and stays.

## Citing on request

The piece names or links a source only when the author asks for it: in the request ("cita a fonte", "com referências", "linka o artigo"), in a brief whose `Sources` section says `Citar no texto: sim`, or by naming the person in their own position statement (that mention stays, as the author wrote it). Then:

- link the source inline on the words that carry the fact or number, at its first mention;
- still write the idea as the author's claim: the source backs the claim, it does not speak in the piece (no "X diz", no "eu concordo");
- a piece that teaches a concept (`explanatory-pieces.md`) also keeps a references list at the end;
- only the sources the author asked to cite are named; the others follow the default.

## When the rule is checked

- When the prompt is assembled: the positions block carries the sources as material and the continuation instruction states the default or the citation the author asked for (`prompt-assembly.md`).
- In the humanizer pass of `writer-create`: a sentence that breaks the default is rewritten as the author's claim, with the attribution, the name and the link removed. It is the one edit of that pass that may drop a name or a link.
