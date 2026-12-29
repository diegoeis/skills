---
name: writer-ideate
description: Research and pick what to write about, then prepare the brief before writing. Use when the user says "sobre o que eu escrevo", "me ajuda a achar um tema", "pesquisa conteúdo pra um artigo", "vamos discutir antes de escrever", "parte desse PDF/link/nota", or runs /writer-ideate. Reads the sources the author listed in ideation/sources.md (feeds, pages, searches, local folders and files, each with what to read) and any one-off source in the request (PDF, Markdown, URL, folder, pasted text). No topic and no one-off source - 3 to 5 candidate themes, each with its sources and whether the author is for or against them. A topic or a one-off source - angles on it. After the pick, runs the pre-writing discussion and saves a brief in ideation/briefs/ for writer-create. "--source PATH|URL" adds a one-off source; "--with NAME" uses an on-request source; "--data-root PATH" names the workspace. Never writes the piece.
allowed-tools: Read Write Edit Glob Grep WebFetch WebSearch Bash(date *) Bash(ls *) Bash(test *) Bash(mkdir *) Bash(pdftotext *) Agent
---

# writer-ideate

Finds what the author could write about, helps pick one theme and closes a brief before any text is written. The piece itself is always written later by `writer-create`, from the brief.

Paths in this skill are relative to this skill's folder.

## Step 0 — Find the workspace

Follow `../../references/data-root.md`. Not found: stop with the `BLOCKED` message of that reference. Then read `## User rules` in the workspace's `AGENTS.md`, follow the ones that apply, and save there a lasting rule the author states ("User rules" in `data-root.md`). Then read `ideation/sources.md` under `DATA_ROOT`. When it is missing, say so in one line, point to `/writer-setup` (it creates the file) and go on with only the one-off sources and the topic of the request; with neither, stop there.

## Step 1 — Read the request

Take from the request:

- **Topic**: a theme the author already has in mind, if any.
- **One-off sources**: every file, folder, URL or pasted text the author gives for this run (`--source`, an attached PDF, "parte desse link", a wikilink to a note). They are read in full and always used, whatever `sources.md` says.
- **On-request sources by name**: a source of `sources.md` with `use: on-request` enters this run only when the request names it (`--with <name>`, "usa as mentorias"). Match by the source's heading, case-insensitive.
- **Channel**: where the piece will go, if said. It goes in the brief (empty when not said; `writer-create` then takes the channel from its own request); it changes nothing in the research.

Mode:

- **Explore**: no topic and no one-off source.
- **Seeded**: a topic, one or more one-off sources, or both.

## Step 2 — Read the sources

Read `../../references/ideation-sources.md` for the format of `sources.md` and how to read each `type`.

- **Explore**: read every `use: always` source, plus the on-request sources the request names, applying each source's `read` filter.
- **Seeded**: read the one-off sources first and in full; they are the seed. Then read the `use: always` sources (and the named on-request ones) only for material on the seed's theme. A source with nothing on it is skipped silently.
- `use: published` sources are read only to know what the author already wrote: titles and dates, never the body.

A local folder of meetings or mentoring sessions: list its items by date, newest first, across both the summary notes and the raw transcripts, and read the newest ones before older ones. The latest session often has only a transcript, and a search limited to summary notes misses exactly the most recent material. Say in the limits of the reading which dates were read in full, which only searched, and which not at all.

An outside author's piece the author adds mid-discussion ("coloca como referência") goes in `Sources` with one bullet per claim, each tagged with the outline section it supports or contradicts. Every claim that contradicts the author's stated position becomes a numbered objection in `Open gaps` until the author answers it. The outside author's name stays in `Sources` only. Write each objection as a bare claim ("automatizar o trabalho chato dá fadiga de decisão"), and write the author's answer as the author's own claim. Never use headings such as "Resposta a X" or "embate com X" in `Author's position`, `Objections` or `Outline`, and never propose a sentence for the piece that names, answers or contrasts with the outside author: `writer-create` reads the brief's framing as structure, and the piece turns into a commentary on someone else's text, which the author rejects (`../../references/authorship.md`). A term the author defines differently from the source is written only as the author's definition. A figure the outside author only cited (a survey named on stage, a chart with no source opened) is marked to verify before it enters the piece. When the author sends a second, fuller version of the same source (a longer talk, a better transcript), make it the main entry and keep the first only for what the second lacks.

A source that fails (dead link, missing folder, unreadable file) gets one line in the output and the run goes on. Never sign in anywhere, and never guess what a source with no public access says (LinkedIn has no public feed).

## Step 3 — Build the options

**Explore**: 3 to 5 candidate themes. **Seeded**: 3 to 5 angles on the seed's theme. Fewer when the sources give fewer; never pad. (Decision of the author, no paper: enough to compare, few enough to read in one screen.)

Rank them:

1. A theme that shows up in more than one source.
2. Then the engagement numbers read in a source (points, comments, reactions). State a number only when it was read in the source; never estimate one.
3. Then the most recent.

Drop any option whose angle the author already published (`use: published`), or already has as a draft in `drafts/` or a brief in `ideation/briefs/`. A close but different angle stays, with one line saying which piece it is near. When the author wants a piece that teaches rather than argues, offer angles from the author's own seeds first: unfinished drafts and briefs, ideas parked in their notes, a technique they described recently, a published part one with no sequel.

For each option, run the positions lookup of `../../references/personal-map.md` (`pmap-faq --lookup <option> --type opinion`), one per option, and compare each entry's answer with the claim each source makes. The verdict is one of:

- `a favor`: the entry's answer says the same as the source's claim.
- `contra`: the entry's answer says the opposite.
- `em parte`: the entry agrees with one part of the claim and disagrees with another; say which part is which.
- `não cobre`: an entry exists on the theme, but its answer says nothing about this claim.
- `sem posição sua`: the lookup returned no entry.

The verdict comes only from what the entry's answer says. When the answer does not settle the claim, the verdict is `não cobre`, never a guess.

Show the options as a numbered list. Each one carries:

- the theme in one line;
- why now, in one line, with the numbers read and where;
- the sources, each with its link or path and, in a few words, the claim it makes;
- `Sua posição`: the verdict on the sources' claim, the entry's question, and a short quote of the answer (at most ~25 words) that backs the verdict. When the sources of one option take different sides, one verdict per source.

Link each item by its own page, never by the feed or the source's home: a local copy of a post or podcast usually carries it in the frontmatter (`post_url`, `url`), and the link ends up in the piece's references. Open the items behind each option before showing it, and say per option which part was read (only the title, the public part of a paid post) and when a source gave no engagement number. After the options, a short "limits of the reading" list: paid posts read in part, sources not opened, themes dropped because the author already published the angle.

"Look for other themes" asks for a fresh set from items of the same sources not used yet (older ones included). Repeat none of the earlier options, open the new items first, and say when a set leans on one source or on older posts.

Then stop and wait for the author's pick. Nothing is written to disk in this step.

**The author hands over the pick** ("escolhe o tema pra mim", "estou sem ideias, decide"): do not send the full list back, because choosing is the work they delegated. Pick the top-ranked option, preferring one where the author already has recorded positions (the discussion then starts from their own words), say in one or two lines why, and go straight to the first turn of Step 4 in the same reply. Keep the other options as one-line reserves with their link, so a swap costs one word.

## Step 4 — Close the brief

When the author picks an option, or says what to change in it, follow `../../references/pre-writing-discussion.md` for the picked theme, with the sources already read as its source material. It ends with the author confirming the outline or closing the gaps. In the turn right after the pick, bring: the source in bullets; the data found (global and local, each with what it measures and its caveat; figures seen only in a search snippet marked as not verified); the author's recorded positions with `file#heading`; and numbered objections as concrete questions. A recorded position that seems to contradict the source is objection 1: ask whether the author keeps, changes or limits it. After the answers, show the thesis assembled from the author's own sentences for confirmation, the outline, and the numbered open points. The usual ones: the author's definition of a term differs from the source's (a reader can call it a strawman), an example that does not connect to the thesis yet, the closing and what the reader should do, whether the company may be named, the channel.

Then write the brief from `templates/brief.md` to `ideation/briefs/<today>-<slug>.md`, with `today` read from the system date at this moment (a long session can cross midnight) (create `ideation/briefs/` if missing). Never overwrite a brief: when the name is taken, add `-2`, `-3`…

- `Thesis` says the piece is the author's own argument (`../../references/authorship.md`): ideas taken from the sources are written as the author's claims. The author had to ask for this when the discussion was built around the source article.
- `Author's position` holds only what the author said in the discussion, in their words (dictation typos fixed), plus the personal-map entries the author accepted as part of it, each with its `file#heading`. Nothing the model inferred.
- An answer or premise you proposed and the author did not comment on is not accepted: it goes in `Open gaps`, never in `Objections` or `Outline`, because `writer-create` turns those into the author's own claims. Ask for a yes or no on it when you print the brief.
- `Sources` opens with `Citar no texto: sim` (the default) or `não` when the author asked for a piece with no citations (`../../references/authorship.md`). When the author asked for something in between ("só nas referências", "usa os dados da pesquisa X"), write the exception in that same line: what goes in the body, what goes only in the final list. Then it lists every source the brief relies on and every source the author supplied, even one that gave only the idea: link or path, what it says that the piece uses, and, for a number, what it measures and its period.
- The author's own published pieces that back a position go in `Sources` with the exact passages the piece may reuse and the public URL from the note's frontmatter (`g_published_url`, `url`). Check each quote in the file before it enters the brief: the passage the author remembers is often worded differently. An empty URL stays empty with a note that `writer-create` takes it from the site's sitemap.
- A newer answer that changes an earlier position (a number, a claim, a definition) replaces the old wording in every section that carries it (`Author's position`, `Objections`, `Outline`) and is marked as the updated position. A brief that keeps both versions gives `writer-create` a contradiction to write.
- When the author answers by pasting a text written elsewhere (another chat, a document) with labels such as "Eu"/"Você", say which speaker you read as the author and which as the outside source before recording it: the labels often refer to a different conversation, and a claim of the outside author can land in `Author's position`.
- `Open gaps` lists what the author left unanswered. The piece leaves those points out.
- No bare `<` or `>` in the brief outside code spans: Markdown renderers read them as an HTML tag and stop rendering the rest of the file. Write a placeholder or a comparison in braces (`{objectID}`, `{maior que}`).

Print the absolute path of the brief, that it is the only source of content for `writer-create --brief` (the piece also draws on the personal-map entries for the topic; the voice files and samples set only the style, never the argument), what stayed out of it, that material the author wants used (their own articles, an outside reference) must enter the brief's `Sources` first, and one line: `Próximo passo: /writer-create --brief <path>`. Do not generate the piece.

## Privacy

Local sources can hold other people's data (mentoring notes, meeting notes, messages). From them, take only the theme or the question. Options and briefs never carry the name of a private person, a client or company name, or any other data that identifies someone; write a neutral case instead ("um PM de um time de pagamentos"). A public author quoted from a public source keeps their name.

## What this skill never does

- Read an `use: on-request` source the request did not name.
- Write the piece, or start `writer-create` on its own.
- State an engagement number it did not read in a source, or describe a source it could not open.
- Put a position in the brief that the author did not state or accept.
- Write anything to disk before the author picks an option, or overwrite a brief.
- Edit `sources.md` on its own. The author edits it; this skill only reads it, and changes it only when the author asks in the request to add a source (`../../references/ideation-sources.md`).
