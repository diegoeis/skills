# Ideation sources

Where `writer-ideate` looks for themes. One `##` heading per source; the heading is its name. Fields: `type` (feed, page, search, folder, file), `where` (URL, query or path), `read` (what to look for and what to skip, in your words), `use` (always, on-request, published). Full format: the eis-writer plugin's `references/ideation-sources.md`.

A source with `use: on-request` is read only when you name it ("usa as mentorias", `--with {name}`). A file, PDF, URL or folder you give in the request is read too, with no entry here.

%% Example: copy it below this comment and fill it in.
## My favorite newsletter
- type: feed
- where: https://example.com/feed/
- read: posts about the subjects you write on; skip announcements
- use: always
%%
