# skills

Diego Eis's AI skills, plugins and prompts — the ones he uses every day for product, design and team management work.

| Folder | What's inside |
| --- | --- |
| [`skills/`](skills/) | Standalone skills. One folder per skill, each with a `SKILL.md`. |
| [`plugins/`](plugins/) | Plugins: skills, scripts and pages that work together. |
| [`prompts/`](prompts/) | Prompts to paste into any AI chat. |

They are built for one person's workflow. Read them, take only what helps, and adapt it to yours.

## Working on this repo

Run `scripts/setup.sh` once after cloning. It turns on the pre-push guard in `.githooks/`, which blocks a push carrying private paths, secrets, emails, personal IDs, home-folder paths or names from a denylist kept outside the repo (`~/.config/eis-skills/denylist.txt`). Run `scripts/check-sensitive.sh` to check the working tree by hand, and `python3 -m unittest discover -s tests` to test the guard. `gitleaks` is used when installed.
