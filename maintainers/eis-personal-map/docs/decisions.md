# Decisions

The decisions of the version itself are in `spec-v0.1.md`, the source of truth. This file holds what was decided while building it, and what is still open.

## v0.3.1 — 2026-12-24

### Deleting a FAQ goes through note-op

- `pmap-faq` deletes a FAQ file with `eis_ops.py note-op delete` (eis-ops rules 6, "Renaming, moving and deleting notes"). In an Obsidian vault with the Obsidian CLI installed, Obsidian deletes it to its trash; without the CLI, the file system deletes it. With Obsidian closed nothing is deleted and the skill asks the owner to open it. The eval suite was not rerun for this one-line change.

## v0.3.0 — 2026-12-10

### USER.md is short, and it is the context of every drafted answer

- **USER.md holds at most 1,100 characters of text** ("Who I am" plus each item's sentence; headings and bases don't count). The file is meant to be read in full as context by every skill and agent; the bases stay out of the count so the limit never costs traceability, and the detail stays in the linked notes. A file already over the limit is read as it is; adds are refused until `pmap-user --fit` cuts it with the owner's yes. The checker warns, never fails, on an over-limit file: the plugin reads that shape but never writes it.
- **Reference limits for a user-profile file** (checked 2026-12-10, official docs only):
  - Hermes: `USER.md` 1,375 characters (~500 tokens), `MEMORY.md` 2,200, configurable (`memory.user_char_limit`); a write over the limit is refused. https://hermes-agent.nousresearch.com/docs/user-guide/features/memory
  - OpenClaw: `USER.md` fixed cap of 4,000 characters (`bootstrapMaxChars`, default 20,000 for other bootstrap files, can only lower it). https://docs.openclaw.ai/gateway/config-agents/workspace-and-bootstrap
  - ChatGPT custom instructions: 1,500 characters (Free, Go), 5,000 (Plus, Pro, Business, Enterprise, Edu). https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions
  - Claude Code: no character limit for `CLAUDE.md`; the docs target under 200 lines per file, and auto memory loads the first 200 lines or 25KB of `MEMORY.md`. https://code.claude.com/docs/en/memory
  - Claude.ai personal preferences: no limit published by Anthropic.
  1,100 fits all of them with the bases removed, and fits Hermes even with a short title and headings.
- **`--fit` uses only what the file says**: keep, shorten (same meaning, same hedges), merge (bases joined) or remove. Removed items stay in the notes their bases link.
- **"Who I am" names profession or role, field and for whom.** That is what lets an answer be framed for the owner.
- **Drafted FAQ text is framed by USER.md, never sourced from it** (`references/faq.md`, "The owner's context"). It sets point of view, field, vocabulary and which of the source's examples fit; every claim still comes from the source. An opinion that contradicts a USER item is flagged in the review, not changed. `faq-judge` gets `USER.md` in its brief and scores "owner context" (not blocking).
- Text the owner types is unaffected: the frame applies only to what the plugin drafts.
- **USER.md has no front-matter.** The owner copies it as it is into any tool (an agent's user profile, a system prompt). `type`, `name`, `created` and `updated` went: the path says what the file is, and nothing reads the dates. A file with a front-matter block is read as it is and loses the block on the next write, shown in that confirmation; the checker warns on it.

## v0.2.0 — 2026-12-10

### SOUL.md becomes USER.md

The file describes the owner, the person the agents work for, not the agent's own persona. Hosts such as Hermes already use `SOUL.md` for the agent and `USER.md` for the user, so the old name said the wrong thing and collided with an instruction file the host protects. Every name moved together:

- `SOUL.md` → `USER.md`, front-matter `type: soul` → `type: user`, title `# SOUL` → `# USER`.
- Skill `pmap-soul` → `pmap-user`; agent `soul-judge` → `user-judge`; `references/soul-format.md` → `user-format.md`; `templates/soul-template.md` → `user-template.md`.
- `config.json` keys `labels.soul_*` → `labels.user_*`; `--lookup` flag `--soul` → `--user`, and its output part `soul:` → `user:`.
- No legacy read of `SOUL.md`: the plugin has one user, whose workspace was migrated in the same change. Entries above keep the names they had.

## v0.1.1 — 2026-12-09

### Decided after the graded eval run

The ten agent-run cases ran with independent executors and graders, and all ten passed (`maintainers/evals/eis-personal-map/results/2026-12-09-v0.1.0-graded.md`). Every score below 5 was a rule the spec left implicit, so this version only clarifies instructions: no file format, key, file name or `--lookup` output changed.

- **A source given as a path is that file, wherever it lives.** `pmap-faq --from` looks in `notesFolder` only for a bare name. The old wording made the skill stop on a path outside the notes folder.
- **Fidelity beats the 50-word floor.** When a source is too short to yield 50 words (a brief note, or what the privacy rules leave), the answer says only what the source says and the report names it. The rule lives in `references/faq.md`; `pmap-faq` and `faq-judge` point at it instead of restating the floor as absolute.
- **The step numbers of a how-to don't count toward the 50–100 words**, as the `Type:` and `Source:` lines already didn't.
- **`map-auditor` is named in the skills that write**, not only in `references/evaluation.md`: a requirement only the reference states is a requirement the executor doesn't follow. The verdict line itself says when a judge or auditor ran as a pass of the same session.
- **A SOUL draft is graded only when it is complete** (item plus basis). With the basis missing the skill proposes wording, asks, and runs no judge: there is nothing writable to grade.
- **`resolve` is read-only** and runs before the yes; `init` and `register` are the writes. Saying so removes the only place where `pmap-setup`'s "create nothing yet" looked contradictory.
- **The owner's text is kept, with one exception**: a `## ` question heading may get its first letter capitalized. Nothing else changes.
- **An eval mode with no confirmation boundary makes no `.pre-confirm/` copy** (`--review-duplicates`): its pre-run state is verified by diff against the fixture. Written in `grader.md`, so no grader has to decide it again.

## v0.1.0 — 2026-12-09

### Decided while building

- **`config.json` holds everything the map needs**, including `categories`, `language`, the five `labels.soul_*` and `privacy.blocked`. The personal map reads no other plugin's config, so a category list lives here and nowhere else.
- **`notesFolder` is required.** It is what makes `[[links]]` resolvable, what `--from <note>` searches and the only folder outside the workspace a skill writes to (one block ID at the end of a line).
- **`faqs.json` and `questions.json` are schemaVersion 1**, not the ontology graph's 2. They are new files of a new plugin: the `aboutEntity`, `categoryInferred` and `subject` keys of the graph's versions have no meaning here and are not carried over.
- **`description` is required on every FAQ.** In the ontology graph it was optional for a FAQ about an entity, because the entity's note held one. There are no entities here, so the FAQ says what it covers.
- **The `--lookup` block is written in English**, including the "no answer" line, because its first consumers are agents. The skill adds the owner-facing line in the owner's language after the block.
- **`--lookup` may refresh the derived indexes** when they are older than a FAQ file. That is the only write of a read-only mode, and it touches no content.
- **The SOUL format accepts the owner's current file unchanged.** Any front-matter key the file already has is kept, the title is `# SOUL` or `# SOUL — <name>`, and a basis may hold several sources joined by ` · `. Verified with `check_map.py` against the real file: 0 problems, 0 warnings.
- **`graham-analysis.md` did not come along** from the opinion map. The spec does not name it, so `SOUL.md` links no profile file; a `profile` key an owner's file already has is kept as any other key.
- **Two judges plus one auditor**: `soul-judge`, `faq-judge` (drafts from a source and merged blocks) and the structural `map-auditor`. The opinion map's `answer-judge` has no counterpart, because `--lookup` returns what the files hold and drafts nothing.
- (Historical) the Claude zip build (`pack.sh`, `dist/`) was dropped; the plugin ships as the folder `eis-personal-map/`.
- **`maintainers/evals/eis-personal-map/prepare.py` exists** (the opinion map built its sandboxes by hand in the README). One script means every case starts from the same state and no run can reach the owner's real pointer.

### Pending

- The migration of `spec-v0.1.md`: restore `SOUL.md` from the backup, move the 6 FAQs, and import `opinions/map.md` and `faq-map.md` as questions. None of it is done.
- The decoupling the spec names in the other plugins (ontology graph loses the FAQ, eis-writer calls `--lookup`) belongs to those repos.
- Mass extraction from several files, and the web page, are out of v0.1 by decision.
