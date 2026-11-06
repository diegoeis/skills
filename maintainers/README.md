# maintainers

Tooling for working on this repo. Nothing here is a skill, plugin or prompt.

| Folder | What's inside |
| --- | --- |
| `hooks/` | Versioned git hooks. `pre-push` blocks sensitive data. |
| `scripts/` | `setup.sh` (one-time setup) and `check-sensitive.sh` (sensitive-data scan). |
| `tests/` | Tests for the hooks and scripts. |
| `evals/<skill>/` | End-to-end evals of a skill: cases, fictional fixtures, executor and grader instructions, checker, results. |

## Setup

Run once after cloning:

```
maintainers/scripts/setup.sh
```

It points git at `maintainers/hooks/` and creates the denylist at `~/.config/eis-skills/denylist.txt` (kept outside the repo; one name of a person or company per line). `gitleaks` is used when installed (`brew install gitleaks`).

## Push guard

The pre-push hook blocks a push whose commits carry private paths, secrets, emails, personal IDs (CPF/CNPJ), phones, home-folder paths or denylist terms. It prints `file:line [rule]` for each finding. `git push --no-verify` skips it; the repo is public, so don't.

```
maintainers/scripts/check-sensitive.sh                 # scan the working tree
python3 -m unittest discover -s maintainers/tests      # test the guard
```
