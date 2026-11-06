# Evals

End-to-end tests of the `area-report` skill (`skills/area-report/`), run by an executor agent and graded by a different agent. **Run all cases after any change in `skills/area-report/`; a change is done only when every case passes.**

```
evals/
├── README.md          how to run (paths below are relative to this folder)
├── executor.md        instructions for the agent that runs one case
├── grader.md          instructions for the agent that grades one case
├── check_report.py    structural checker (stdlib Python)
├── cases/NN-*.md      skill, start state, scripted user turns, "must" expectations
├── fixtures/sources/  fictional area "Operações Exemplo": OKRs, monthly indicators, tracker export, retro notes
└── results/           one report per run, YYYY-MM-DD-HHMM.md
```

All fixture data is fictional.

## Running

For each case, in parallel when the host can:

1. Create a fresh `<workdir>` (temp dir). Copy into `<workdir>/sources/` the fixtures the case's `start:` names (all of `fixtures/sources/` unless it says otherwise).
2. **Execute**: spawn an executor agent with `executor.md`, the case file, the absolute path of `skills/area-report/` and `<workdir>`. It returns a transcript.
3. **Check** (when a report was written): `python3 maintainers/evals/area-report/check_report.py <report> --lang pt-BR --teams "Atendimento,Logística"` (add `--blank` for case 01).
4. **Grade**: spawn a **different** grader agent with `grader.md`, the case file, the transcript, the check output and `<workdir>`.
5. Write all verdicts to `results/<date>.md`: case → verdict → lowest score, then each failing case's blocking items and fixes.
