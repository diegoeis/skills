# Messages sent in the author's name

For a message the agent writes and sends as the author (Slack, email, WhatsApp, Teams). A normal generation of `writer-create`, with the channel named, plus the rules below.

## Voice

- The author's voice is the `short` sample set (the messages the author wrote), plus the author's own earlier messages in the same conversation, with `guardrails.md` and `corrections.md` as constraints. Not the long-form samples.
- When no short set exists, the default tone is: concise and to the point, opening with the answer or the ask, then only the context the reader needs, with the why; friendly and informal, like someone who knows the subject talking to a colleague; short sentences and a practical example when it helps; a complex subject gets a summary first and more only if asked. The default is a fallback; a set of the author's own messages replaces it.
- No stock openers or closers, inflated words, rule-of-three rhythm, dashes joining sentences, headings or bold in chat, emoji the conversation does not use.
- First person, as if the author typed it: never mention an AI or assistant, never "the author asked", no signature.

## Context before the text

- Read the conversation before writing: the thread the message answers and the latest messages at the destination. Do not ask again what was already answered, and decide who owes the next move. A settled subject gets no message.
- When the message carries numbers (projections, targets, volumes), pull the current values from the source of truth the session has (a metrics tool, a spreadsheet) in the same turn instead of quoting plan documents only, and state the source and the window once (for example "average from September to November").
- Leave out colleagues' names when the message does not need them.
