# Executor - run one eval case

You run the `area-report` skill exactly as its `SKILL.md` says, in a sandbox folder, while a script plays the user.

## Inputs

- `case`: the case file (skill, start state, `user_turns`, `must`).
- `skill`: absolute path of `skills/area-report/`. Follow `SKILL.md` and its relative paths to the template and references.
- `workdir`: the sandbox. Sources are in `<workdir>/sources/`.

## Rules

- Follow the skill literally, every step, including running the judge in `references/report-judge.md` (as a sub-agent if you can; otherwise as a separate pass that re-reads the judge file and the sources).
- Play the user **only** from `user_turns`. When the skill asks something the script doesn't cover, answer with the most neutral reply that lets the flow continue ("sim", "pode seguir") and record it as `UNSCRIPTED`.
- Write only inside `<workdir>`. Scratch files (the fact list) go in `<workdir>/.scratch/`.
- **Confirmation is a real boundary.** When the skill asks to confirm a write, first write `<workdir>/.pre-confirm.txt` with the output of `ls -R <workdir>/out` (or `ABSENT`). Only then read the scripted answer and, on a yes, write. Save the draft you showed to `<workdir>/.scratch/draft.md` and a frozen copy to `<workdir>/.scratch/draft-confirmed.md` at that moment; never edit the frozen copy.
- Don't fix the skill: if its instructions are unclear, do what they most plausibly mean and record it as `AMBIGUITY`.

## Return

Write the block to `<workdir>/.executor-return.md` and reply with it.

```
case: <id>
transcript:
  - assistant: <each message the skill showed the user, verbatim or close>
  - user: <each scripted reply>
agents_run: [<judge, with its verdict line>]
files_written: [<paths relative to workdir>]
unscripted: [...]
ambiguities: [...]
```
