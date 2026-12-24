# Ideation sources

The format of `<DATA_ROOT>/ideation/sources.md` and how `writer-ideate` reads each source. The author writes and edits the file; no skill changes it after `writer-setup` creates it from the template, except when the author asks in the request to add a source (see "Adding a source on request").

## Format

One `##` heading per source. The heading is the source's name: the author uses it to call an on-request source (`--with <name>`). Under it, four fields as a list:

```markdown
## SVPG
- type: feed
- where: https://www.svpg.com/feed/
- read: posts on discovery and product leadership; skip course announcements
- use: always
```

- `type`: one of the types below.
- `where`: a URL, a search query, or an absolute path (`~` allowed).
- `read`: in the author's words, what to look for in this source and what to skip. It is the filter applied to the source; when empty, read everything the type returns.
- `use`:
  - `always`: read on every run.
  - `on-request`: read only when the request names the source.
  - `published`: the author's own published texts. Read only for titles and dates, so the options never repeat an angle already published.
  - missing or any other value: treated as `on-request`, with one line in the output.

Field values never use `<` or `>`: Markdown renderers (Obsidian) read them as an HTML tag and the rest of the file stops rendering as a list. Write a placeholder or a comparison in braces (`id={objectID}`, `{maior que}`).

A heading without `type` or `where` is skipped with one line in the output. Text outside the field lists, and anything inside an Obsidian comment (`%% ... %%`), is a note for the author and is ignored.

## Types

| type | `where` | how to read it |
| --- | --- | --- |
| `feed` | RSS or Atom URL | newest items first: title, date, link; open an item only when its title matches the `read` filter or the seed |
| `page` | URL of a page or a JSON API | fetch it and take the items it lists (title, link, and any points or comments it shows) |
| `search` | a web search query | run it with the host's web search; take the results that fit `read` |
| `folder` | local folder | list the files (Markdown, PDF, text), newest first by name date or modification time; open the ones that fit `read` |
| `file` | local file (Markdown, PDF, text) | read it whole |

PDF: read with the host's file reader; when it returns no text, try `pdftotext <file> -`. A PDF with no text layer is reported as unreadable.

How many items to look at per source is left to `read` ("só os últimos 30 dias", "os 10 mais recentes"). With nothing said there, look at the newest 10 (decision of the author, no paper: enough to see what is current without reading the whole source).

## One-off sources

A source given in the request (`--source`, an attached file, a URL, a wikilink, pasted text) needs no entry in `sources.md`. Its type is inferred from what it is: URL → `page`, folder → `folder`, file → `file`, pasted text → read as given. It is always read in full, and it is never added to `sources.md`.

## Adding a source on request

When the author asks to add a source ("add this as a source for writer-ideate"), edit `sources.md` directly: the rule that only the author edits it stops skills from changing it on their own. Follow the format above and bump `updated` in the frontmatter.

- A reference corpus with no publish dates or engagement (course material, a framework base) cannot be used to find a new theme. Register it as `type: folder` with a `read` that limits it to seeded runs (a topic or a one-off source) and says how to navigate its folders, plus where it comes from.
- When `where` sits in a volatile folder (downloads, a temporary folder), say once that cleaning that folder breaks the source, and offer to move it somewhere stable.
