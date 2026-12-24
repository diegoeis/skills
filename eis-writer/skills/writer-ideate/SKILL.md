---
name: writer-ideate
description: Research and pick what to write about, then prepare the brief before writing. Use when the user says "sobre o que eu escrevo", "me ajuda a achar um tema", "pesquisa conteúdo pra um artigo", "vamos discutir antes de escrever", "parte desse PDF/link/nota", or runs /writer-ideate. Reads the sources the author listed in ideation/sources.md (feeds, pages, searches, local folders and files, each with what to read) and any one-off source in the request (PDF, Markdown, URL, folder, pasted text). No topic and no one-off source - 3 to 5 candidate themes, each with its sources and whether the author is for or against them. A topic or a one-off source - angles on it. After the pick, runs the pre-writing discussion and saves a brief in ideation/briefs/ for writer-create. "--source PATH|URL" adds a one-off source; "--with NAME" uses an on-request source; "--data-root PATH" names the workspace. Never writes the piece.
allowed-tools: Read Write Edit Glob Grep WebFetch WebSearch Bash(date *) Bash(ls *) Bash(test *) Bash(mkdir *) Bash(pdftotext *) Agent
---

# writer-ideate

Finds what the author could write about, helps pick one theme and closes a brief before any text is written. The piece itself is always written later by `writer-create`, from the brief.

Paths in this skill are relative to this skill's folder.

## Step 0 — Find the workspace

Follow `../../references/data-root.md`. Not found: stop with the `BLOCKED` message of that reference. Then read `ideation/sources.md` under `DATA_ROOT`. When it is missing, say so in one line, point to `/writer-setup` (it creates the file) and go on with only the one-off sources and the topic of the request; with neither, stop there.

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

A source that fails (dead link, missing folder, unreadable file) gets one line in the output and the run goes on. Never sign in anywhere, and never guess what a source with no public access says (LinkedIn has no public feed).

## Step 3 — Build the options

**Explore**: 3 to 5 candidate themes. **Seeded**: 3 to 5 angles on the seed's theme. Fewer when the sources give fewer; never pad. (Decision of the author, no paper: enough to compare, few enough to read in one screen.)

Rank them:

1. A theme that shows up in more than one source.
2. Then the engagement numbers read in a source (points, comments, reactions). State a number only when it was read in the source; never estimate one.
3. Then the most recent.

Drop any option whose angle the author already published (`use: published`). A close but different angle stays, with one line saying which published piece it is near.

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

Then stop and wait for the author's pick. Nothing is written to disk in this step.

## Step 4 — Close the brief

When the author picks an option, or says what to change in it, follow `../../references/pre-writing-discussion.md` for the picked theme, with the sources already read as its source material. It ends with the author confirming the outline or closing the gaps.

Then write the brief from `templates/brief.md` to `ideation/briefs/<today>-<slug>.md` (create `ideation/briefs/` if missing). Never overwrite a brief: when the name is taken, add `-2`, `-3`…

- `Author's position` holds only what the author said in the discussion, in their words, plus the personal-map entries the author accepted as part of it, each with its `file#heading`. Nothing the model inferred.
- `Sources` lists every source the brief relies on: link or path, what it says that the piece uses, and, for a number, what it measures and its period.
- `Open gaps` lists what the author left unanswered. The piece leaves those points out.
- No bare `<` or `>` in the brief outside code spans: Markdown renderers read them as an HTML tag and stop rendering the rest of the file. Write a placeholder or a comparison in braces (`{objectID}`, `{maior que}`).

Print the path of the brief and one line: `Próximo passo: /writer-create --brief <path>`. Do not generate the piece.

## Privacy

Local sources can hold other people's data (mentoring notes, meeting notes, messages). From them, take only the theme or the question. Options and briefs never carry the name of a private person, a client or company name, or any other data that identifies someone; write a neutral case instead ("um PM de um time de pagamentos"). A public author quoted from a public source keeps their name.

## What this skill never does

- Read an `use: on-request` source the request did not name.
- Write the piece, or start `writer-create` on its own.
- State an engagement number it did not read in a source, or describe a source it could not open.
- Put a position in the brief that the author did not state or accept.
- Write anything to disk before the author picks an option, or overwrite a brief.
- Edit `sources.md`. The author edits it; this skill only reads it.
