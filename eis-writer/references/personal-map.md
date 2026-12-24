# The author's positions: eis-personal-map

Where this plugin gets what the author thinks. It keeps no opinion map and no FAQ of its own: positions, their reasoning and their references live in the **eis-personal-map** plugin, which the author feeds directly (`pmap-faq`, `pmap-user`). This plugin only reads from it, through one fixed entry point.

## The lookup

```
pmap-faq --lookup <question or terms> [--type opinion|explainer|how-to] [--about X] [--user]
```

- Read-only. It asks nothing, writes nothing, and never invents an entry.
- `--type opinion` restricts the result to positions. `writer-create`, `writer-ideate` (one lookup per option, without `--user`, to say whether the author is for or against each source's claim) and the pre-writing discussion always use it; a fact (`explainer`, `how-to`) is not a position and never goes in the positions block.
- `--user` asks it to also return the items of the author's `USER.md` (who they are, principles, beliefs, how they reason, what they reject) that apply to the question.
- Terms: the topic of the piece as the author phrased it, plus the words a reader would use to ask about it. Matching is by meaning, so one lookup per piece is enough; run a second one only for a clearly separate second theme.

What it returns, per entry: the question, the answer, the type, the sources, the `about`, and where it lives (`file#heading`). USER items come back as the text of the item and its heading.

Call it as a skill of the installed eis-personal-map plugin, the way the host exposes skills — not as a shell command, and never by reading the author's personal-map files directly: the folder layout belongs to that plugin and this one must not depend on it.

## When it gives nothing

Three cases are the same case: the plugin is not installed, the skill is unavailable on this host, or it answers that it has nothing on the topic.

In all three, this plugin behaves exactly as it does when the author stated no position in the request: the text takes no stance, and the run says so in one line, pointing the author to `pmap-faq` to record the position. Never fill the gap with a plausible position, never fall back to reading files from a previous version of this plugin's workspace, and never block the generation.

## What goes in the positions block

In this order, as one block introduced as "the author's positions on this topic, with the reasoning and references the author uses":

1. **The request.** What the author said in the request about what they think and why, verbatim.
2. **The lookup entries** (`--type opinion`), each with its answer, sources and `file#heading`.
3. **The USER items** that apply, as returned by the lookup.

Where the request and an entry disagree, the request wins: it is the more recent statement. Where an entry and a USER item disagree, say so in the block and take neither side; the draft avoids the point.

## Judging

`opinion-judge` never runs the lookup itself (it is read-only and spawns nothing). The caller writes the block it used into a file and passes that path, so the judge checks the draft against exactly what the generation received.
