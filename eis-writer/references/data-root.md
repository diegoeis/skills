# Data root and config

Every skill in this plugin starts here. Read this file before touching any state.

## Where state lives

State lives in a folder on the user's machine that the user chooses. There is no hidden default: setup asks where to write it. Call it `DATA_ROOT`. It is never inside the plugin and never under `~/.claude/`.

Why not `${CLAUDE_PLUGIN_DATA}`: that directory resolves to `~/.claude/plugins/data/<id>/` and is meant for dependencies and caches ([Plugins reference › Persistent data directory](https://code.claude.com/docs/en/plugins-reference#persistent-data-directory)). In Cowork, file reads and writes are limited to folders the user has connected to the session, in both local and cloud sessions ([Cowork architecture overview](https://support.claude.com/en/articles/14479288-claude-cowork-architecture-overview)), so a path under `~/.claude/` is unreachable there. The author's texts, fingerprint and corrections are content, not cache; they belong in a folder the user owns, can connect, back up and read outside the plugin.

Never write inside the plugin's own folder; it changes on every plugin update.

## Finding `DATA_ROOT` in any skill

Five layers, most explicit first. Stop at the first that yields a folder holding `config.json` with `"plugin": "eis-writer"`.

1. **A path the user gave in the request**, as `--data-root <path>` or in prose. When present it wins: the folder must hold the marked `config.json`, else `BLOCKED` naming the path. This is how schedules and other agents run without a connected folder.
2. **Plugin user configuration.** The manifest declares `userConfig.data_root` (type `directory`). On hosts that substitute it, the value appears in skill content as `${user_config.data_root}` ([Plugins reference › User configuration](https://code.claude.com/docs/en/plugins-reference#user-configuration)). If the literal text `${user_config.data_root}` is still visible when you read this reference, the host did not substitute it; skip this layer. Claude Code writes the value to `~/.claude/settings.json → pluginConfigs` when the plugin is enabled or through `/config`.
3. **Connected folder.** If a folder is connected to the session (on hosts without one, the session's working directory), look for the marked `config.json` in it or one level down. Use the folder that holds it.
4. **A path the host keeps across sessions**: the `EIS_WRITER_DATA_ROOT` environment variable, or a workspace path the host's persistent memory or the user's instructions file names. `writer-setup` offers to save it there on hosts that have one.
5. **Ask, only when allowed.** `writer-setup`, `writer-calibrate`, and any skill running with `--interactive` ask for the absolute path after explaining why. Every other skill in silent mode stops:

```
STATUS: BLOCKED
No writer workspace found. Connect the folder that holds it, pass --data-root <path>, set EIS_WRITER_DATA_ROOT, set the plugin's "Writer workspace folder" option, or run /writer-setup first.
```

No pointer file, no lookup in `~/.claude/` by the skill itself, no walking up parent directories.

## Layout

```
<DATA_ROOT>/
  AGENTS.md                    # points to the files here and holds the user's own rules (see User rules); from template at setup, never overwritten
  CLAUDE.md                    # points to AGENTS.md; from template at setup, never overwritten
  config.json
  voice/
    samples/<channel>/*.md     # 5 raw texts per channel, hand-picked by the author
    guardrails.md              # generic AI tells to avoid; created from template at setup
    corrections.md             # TICL pairs; append-only, never summarized
    voice-fingerprint.md       # the author's patterns, written from the author's texts by writer-calibrate --fingerprint; read by the style judge only, never by the generation
  ideation/
    sources.md                 # where writer-ideate looks for themes; written by the author, from template at setup (format: ideation-sources.md)
    briefs/<YYYY-MM-DD>-<slug>.md  # one brief per picked theme, saved by writer-ideate, read by writer-create --brief
  drafts/<YYYY-MM-DD>-<slug>.md   # the channel is in the frontmatter, not in the name
  drafts/.before-edit.md       # exists only during an edit round that also calibrates: the draft as it was; deleted when the round ends
  .eval-positions.md           # only with --eval; the positions block the judge checks, overwritten on every run
```

The author's positions are not here. They live in the eis-personal-map plugin and are read through `pmap-faq --lookup`; see `personal-map.md`.

## User rules

The `## User rules` section of the workspace's `AGENTS.md` holds the specific rules the user states for their pieces and their flow: a subject or example to avoid, what a channel always needs, where a kind of piece is saved.

- **Read**: `writer-create` and `writer-ideate` read the section at the start of every run and follow the rules that apply. The current request wins over a rule.
- **Write**: `writer-create`, `writer-ideate`, `writer-calibrate`, or any agent working in the folder adds a rule when the user states one meant to last ("não use mais X nos exemplos", "sempre faça Y nos posts"). One bullet, in the user's words, with the date. Say in one line that it was saved. A request about the current piece only is not a rule. Doubt: ask.
- **Same subject as an existing rule**: replace that bullet instead of adding a second one. When the user takes a rule back, remove it.
- **Not here**: how the author writes (style, tone, structure) goes to `voice/corrections.md` through `writer-calibrate`, only when the user asks to keep it, and a position goes to `pmap-faq`. Never write a rule the user did not state, one that contradicts the voice files, or a description of the author's style.
- The section is missing from an older `AGENTS.md`: add it at the end and leave the rest as it is.

## `config.json`

```json
{
  "plugin": "eis-writer",
  "version": 1,
  "dataRoot": "/absolute/path/of/this/folder",
  "judgeModel": "sonnet",
  "frontmatter": { "site": "example.com" },
  "channels": {
    "blog": {
      "name": "Blog",
      "samplesPath": "voice/samples/blog",
      "format": "long",
      "createdAt": "YYYY-MM-DD"
    }
  }
}
```

- `judgeModel` is the model the judge agents run on. It must differ from the model writing the draft (Cho et al. 2025: a model judging its own family is biased). The skill passes it as the model override when spawning `style-judge` and `opinion-judge`. Valid values follow the host's model aliases (`sonnet`, `opus`, `haiku`).
- Each entry in `channels` is a **sample set**: a folder of texts in one voice. `format` is `long` (posts, articles, email) or `short` (messages, micro-posts); `writer-create` uses it to pick the set when the user names a channel that has no set of its own (see `channel-limits.md`). Optional; when absent it is inferred from the slug and name. Writing for a channel never requires it to be listed here.
- `frontmatter`, optional, holds the author's own keys for every draft, on top of the default frontmatter of `writer-create` (`skills/writer-create/templates/draft.md`). A new key goes after the default ones; a key the default already has takes the value given here, and a list replaces the whole list; an empty value never replaces a filled one. An empty new key is filled when the piece states it (a date key gets today, a title or topic key gets the topic), and otherwise stays empty for the author. A sample set in `channels` may carry its own `frontmatter`, applied last and only to its drafts. The author writes or changes it; setup does not ask for it.
- There is no word budget or sample count in config. Both are constants: 5 samples per channel, 1000 words of sample text per generation, split equally across the samples. See `prompt-assembly.md` for how the budget is spent.
- No language field. Language is never asked; every skill answers in the language the user writes in.
- Never store credentials or personal data.

## Sample files

Each file in `voice/samples/<channel>/` is one complete text by the author, verbatim, with a minimal frontmatter:

```yaml
---
title: Original title
source: URL, wikilink or path where it was published
date: YYYY-MM-DD
words: 812
---
```

The body is the text exactly as the author wrote it. Never edited, never trimmed.