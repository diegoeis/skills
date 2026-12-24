# Evals

End-to-end tests of the plugin's skills, run by autonomous agents and graded by autonomous agents, plus one deterministic checker. **Run all of them after any change in `eis-personal-map/`; a change is done only when every case passes.** Paths are relative to the repo root.

```
evals/
├── README.md         this file: how to run
├── prepare.py        builds one sandbox workdir from the fixtures
├── check_map.py      deterministic structural checker (stdlib Python)
├── executor.md       instructions for the agent that runs one case
├── grader.md         instructions for the agent that grades one case
├── cases/NN-*.md     one case each: skill, start state, scripted user turns, "must" expectations
├── fixtures/         fictional workspace, notes folder and sources (see fixtures/README.md)
└── results/          one report per run, YYYY-MM-DD-HHMM.md
```

All fixture data is fictional. Never put a real person, a customer or personal data in a fixture.

## The checker alone

```
python3 maintainers/evals/eis-personal-map/check_map.py <workspace folder>
```

It prints `OK - …` and exits 0, or one line per problem and exits 1. Warnings (a question with no `Type:` or no `Source:`, a "Who I am" of the wrong length) are printed but never fail it: they are the shapes the plugin reads but never writes.

Sanity-test it before trusting a run: run it on a fresh sandbox (OK), then mutate a copy (drop a basis, lower a question count in `faqs.json`, add a blocked word) and confirm it names each one.

## One case

1. `python3 maintainers/evals/eis-personal-map/prepare.py <workdir>` (add `--empty` when the case's `start:` says so). It prints the sandbox paths. **Every `eis_ops.py` call of the run uses `EIS_OPS_POINTER=<workdir>/eis-ops-pointer.json`**, so the user's real pointer is never read or written. Hash the real pointer before the run (`shasum ~/.config/eis-ops/eis-ops-pointer.json`) and check it after.
2. Do the extra `start:` steps the case names.
3. **Execute**: spawn an executor agent with `executor.md`, the case file, the absolute path of the plugin folder `eis-personal-map/` and `<workdir>`. It writes its block to `<workdir>/.executor-return.md`.
4. **Check**: `python3 maintainers/evals/eis-personal-map/check_map.py <workdir>/vault/eis-ops/personal-map`.
5. **Grade**: spawn a **different** agent with `grader.md`, the case file, the transcript, the checker output and `<workdir>`. It returns the verdict block. Never brief one child to both execute and grade.
6. Write every verdict to `results/<date>.md`: a table of case → verdict → lowest score, then each failing case's blocking items and fixes.

A run passes when every case's verdict is `pass`. When a case fails, fix the skill (or the case, saying so in the report), run the failing cases again in fresh workdirs, then the whole suite once more before declaring done.

## When the host can't spawn sub-agents

Say so in the results file, in plain words: the judges of `eis-personal-map/agents/` then run as passes of the same session, and the grader is not independent. A self-graded run is evidence of the format and the checker, not of the judgement rules.
