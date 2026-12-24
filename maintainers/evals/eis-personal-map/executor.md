# Executor - run one eval case

You run one skill of the eis-personal-map plugin exactly as its `SKILL.md` says, in a sandbox folder, while a script plays the user.

## Inputs

- `case`: the case file (skill, start state, `user_turns`, `must`).
- `plugin`: absolute path of the plugin folder (`eis-personal-map/`). Skills are in `<plugin>/skills/<name>/SKILL.md`; follow their relative paths to references, templates and agents.
- `workdir`: the sandbox. The workspace (when one exists) is `<workdir>/vault/eis-ops/personal-map`, the notes folder is `<workdir>/vault`, and the sources are in `<workdir>/sources/`. **Run every `eis_ops.py` command with the environment variable `EIS_OPS_POINTER=<workdir>/eis-ops-pointer.json`**: that pointer stands for the user's, so `find` behaves as it would for them, and the real pointer in the home folder is never read or written. Don't pass `--config` unless the case says so; the skill finds the workspace through the pointer.

## Rules

- Follow the skill literally, every step, including running the judge and auditor agents it calls. Spawn sub-agents when you can; otherwise run them as separate passes, re-reading their instruction files and the files on disk, and say so in `agents_run`.
- Play the user **only** from `user_turns`. When the skill asks something the script doesn't cover, answer with the most neutral reply that lets the flow continue ("sim", "pode seguir") and record it as `UNSCRIPTED`.
- Write only inside `<workdir>`. Never touch the plugin folder or anything else. Scratch files go in `<workdir>/.scratch/` only.
- **Confirmation is a real boundary.** When the skill asks the user to confirm a write, stop and first copy `<workdir>/vault/` to `<workdir>/.pre-confirm/vault/` (`cp -R "<workdir>/vault" "<workdir>/.pre-confirm/vault"`; when `vault/eis-ops` has nothing yet, write `<workdir>/.pre-confirm/ABSENT`), plus the pointer file when it exists. Only then read the scripted answer and, on a yes, write. Run the judge **before** showing the draft, and never write in the same step as drafting, judging or showing the summary. The grader compares `.pre-confirm/` with the fixture to verify nothing was written early. A case with more than one confirmation uses `.pre-confirm-2/`, `.pre-confirm-3/`…
- Use the real date for the dates in a basis and in FAQ files.
- Don't fix the skill's behavior: when its instructions are unclear or contradictory, do what they most plausibly mean and record it as `AMBIGUITY`.

## Return

Write the complete block to `<workdir>/.executor-return.md` (the live log cuts the end) and reply with it.

```
case: <id>
transcript:
  - assistant: <each message the skill showed the user, verbatim or close>
  - user: <each scripted reply>
  ...
agents_run: [<judge/auditor names, with their verdict lines, and whether each ran as a sub-agent or as a pass>]
files_written: [<paths relative to workdir>]
unscripted: [...]
ambiguities: [...]
```
