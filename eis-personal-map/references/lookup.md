# The lookup contract

`pmap-faq --lookup` is the one door into the personal map for anyone who needs the owner's answers: the owner in the chat, another plugin (eis-writer), or any other agent. It is **read-only**: it writes nothing, asks nothing, and never starts a conversation. Consumers depend on the name and on the output shape below; both are stable.

## Calling it

```
pmap-faq --lookup "<question or terms>" [--type how-to|explainer|opinion] [--about <name>] [--user] [--limit <n>] [--config <path>]
```

- `--lookup "<question or terms>"` (required): a whole question, or a few words. The query is matched **by meaning**, not by substring: a question that asks the same thing in other words or in another language matches.
- `--type` (optional): keep only questions of that type. Repeatable.
- `--about` (optional): keep only FAQs whose `about` matches that name (same text without case). Repeatable.
- `--user` (optional): also return the `USER.md` items that apply to the query.
- `--limit` (optional, default 5, max 20): how many matches to return, best first.
- `--config` (optional): the workspace path, when the caller already knows it (`config.md`, "Finding the workspace").

Any of these may arrive as prose ("procura no personal map o que eu penso sobre reuniões, só opinião"). Read them the same way.

## What it does

1. Find the workspace (`config.md`). Not found: return the "nothing" block below with `status: no-workspace`.
2. Read `questions.json` (refresh it from the FAQ files first when it is missing or older than a FAQ file; that refresh is the one write this mode may do, and only to the derived indexes).
3. Apply `--type` and `--about`, then rank what is left by how well each question answers the query, by meaning.
4. Open only the blocks of the matches (`faq` + `heading` in `<FAQ folder>/<faq>`), and read the answer, its `Type:` and its `Source:` lines **verbatim**.
5. With `--user`, read `USER.md` and keep the items whose subject the query is about, at most 5, each with its section and its basis, verbatim.
6. Return the block below. Nothing else: no offer to add a question, no follow-up question, no advice.

## What it returns

```
lookup: <the query as received>
filters: type=<...>; about=<...>        (only the filters that were given; omitted when there are none)
status: ok
matches: 2

1. question: Quando uma reunião vale a pena?
   answer: |
     Uma reunião vale a pena quando a decisão precisa de várias cabeças ao mesmo tempo.
     Status e repasse de informação cabem em texto assíncrono.
   type: opinion
   about: Reuniões
   sources:
     - https://example.com/reunioes
     - [[Meus princípios e valores]]
   file: FAQ - Reuniões.md#Quando uma reunião vale a pena?

2. question: ...
```

- `answer` is the answer's text as the file holds it, line for line, indented under `answer: |`. It is never summarized, reworded, translated or shortened.
- `type` is the file's value, or `""` when the question has none. `sources` is the list of `Source:` lines, each verbatim; an empty list when the question has none.
- `about` is the FAQ's `about`. `file` is `<FAQ file name>#<heading>`, so the caller can open the exact block.
- The matches are ordered best first, at most `--limit`.

With `--user`, the block ends with:

```
user: 3
- section: Princípios
  item: Sou dono do meu tempo e não permito que outras pessoas o usem, como em reuniões sem sentido.
  basis: declarado 2026-11-02 · [[Meus princípios e valores#^dono-do-tempo]]
- section: Crenças
  item: ...
```

`user: 0` with no item under it when nothing in `USER.md` applies, and the `user:` part is left out entirely when `--user` was not asked for.

## When nothing is found

```
lookup: <the query as received>
status: ok
matches: 0

The personal map has no answer to this.
```

`status` is `no-workspace` instead of `ok` when there is no workspace, with the same `matches: 0` and the line "There is no personal map yet; pmap-setup creates one." Never invent a question, an answer or a source, never answer from what the model knows, and never fill a gap with a `USER.md` item presented as an answer.

## How a consumer uses it

- **A match is the owner's recorded position.** Quote it or write from it as the owner's own words.
- **A `USER.md` item is a tendency, not an answer.** A text built on one says so, or takes no position at all.
- **`matches: 0` means the owner has no position on record.** Then the caller takes no position in the owner's name. It may offer the owner to record one with `pmap-faq`.
- Reading the files directly (`questions.json`, the FAQ files, `USER.md`) is allowed and gives the same data. Writing any of them from another plugin is not.
