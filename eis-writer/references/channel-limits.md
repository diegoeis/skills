# Channel limits

How `writer-create` turns the channel the user names in prose ("um post no LinkedIn", "uma thread no X", "uma mensagem no Slack") into a length limit and a sample set. The channel is free text; it does not have to exist in `config.json`.

## Length limit

The limit is in **characters, spaces included**, the way the platform counts it. A limit the user states in the request ("até 1500 caracteres", "curtinho") wins over the table.

| Channel named | Limit | Format |
|---|---|---|
| LinkedIn post | 3,000 | long |
| LinkedIn article | none (write at natural length) | long |
| X / Twitter post | 280 | short |
| X / Twitter thread | 280 per post | short |
| Threads | 500 | short |
| Bluesky | 300 | short |
| Instagram caption | 2,200 | long |
| Facebook post | none | long |
| YouTube description | 5,000 | long |
| Slack, WhatsApp, Telegram, Teams, chat message | none | short |
| Email | none | long |
| Blog post, article, newsletter, essay | none | long |

A channel not in the table and not stated with a limit: no limit, format `long` unless the user describes it as a message or a quick reply.

"None" means no platform cap: write at the length the topic needs, no padding to fill space.

## Respecting the limit

- The limit goes into the continuation instruction ([6] in `prompt-assembly.md`) as a hard cap, with a target of about 85–95% of it so the piece lands under without rewriting.
- After generating, count the characters of the piece (body only, no frontmatter). Over the cap: cut whole sentences or paragraphs, weakest first, until it fits. Do not reword what stays; cutting is the only edit allowed for length.
- A thread splits into posts at sentence boundaries, each under the per-post cap, numbered only if the author's samples number them.

## Sample set

The samples come from the folders under `voice/samples/`, one per entry in `config.channels`. Pick one set, in this order:

1. A set whose slug or name matches the channel named (`linkedin` for "post no LinkedIn"). Use it.
2. Otherwise, the set whose `format` matches the format from the table above: `short` for messages and micro-posts, `long` for posts, articles and email. A set with no `format` field is `short` when its slug or name says message, chat, Slack, WhatsApp, Telegram or similar, `long` otherwise.
3. No set of that format: use the set that exists. Several of the same format: the one with the most samples.

Never mix sets in one prompt and never pick samples by topic (see `prompt-assembly.md`).
