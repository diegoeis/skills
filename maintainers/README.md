# maintainers

Tooling for working on this repo. Nothing here is a skill, plugin or prompt.

| Folder | What's inside |
| --- | --- |
| `hooks/` | Versioned git hooks. `pre-push` blocks sensitive data. |
| `scripts/` | `setup.sh` (one-time setup) and `check-sensitive.sh` (sensitive-data scan). |
| `tests/` | Tests for the hooks and scripts. |
| `evals/<skill>/` | End-to-end evals of a skill: cases, fictional fixtures, executor and grader instructions, checker, results. |
| `eis-writer/` | Maintenance of the `eis-writer` set: `README.md`, `rules.md` (implementation contract), `docs/PRD.md`, `tests/` (invariants judged by an agent) and `scripts/validate.sh`. |
| `eis-personal-map/` | Maintenance of the `eis-personal-map` set: `README.md` (rules), `docs/spec-v0.1.md`, `docs/decisions.md`. Its evals, with `check_map.py` (structural checker of a workspace), are in `evals/eis-personal-map/`. |
| `eis-meeting-sync/` | Maintenance of the `eis-meeting-sync` set: `README.md` (rules) and `tests/` (unit tests with fictional fixtures). |

## Setup

Run once after cloning:

```
maintainers/scripts/setup.sh
```

It points git at `maintainers/hooks/` and creates a denylist at `~/.config/eis-skills/denylist.txt` (kept outside the repo; override the path with `EIS_SKILLS_DENYLIST`). Add there, one per line, the names of people, companies or clients that you, as a contributor or fork owner, must never publish. `gitleaks` is used when installed (see https://github.com/gitleaks/gitleaks for install options); without it, secrets are checked by regex only.

## Push guard

The pre-push hook blocks a push whose commits carry private paths, secrets, emails, personal IDs (CPF/CNPJ), phones, home-folder paths or denylist terms. It prints `file:line [rule]` for each finding. `git push --no-verify` skips it; the repo is public, so don't.

```
maintainers/scripts/check-sensitive.sh                 # scan the working tree
python3 -m unittest discover -s maintainers/tests      # test the guard
```
