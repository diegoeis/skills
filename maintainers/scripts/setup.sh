#!/usr/bin/env bash
# One-time (idempotent) setup for a clone of this repo:
#   - point git at the versioned hooks in maintainers/hooks/ (pre-push sensitive-data guard)
#   - create the external denylist file if it does not exist
set -euo pipefail
root="$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
cd "$root"

chmod +x maintainers/hooks/* maintainers/scripts/*.sh maintainers/scripts/*.py
if [ "$(git config --get core.hooksPath || true)" != "maintainers/hooks" ]; then
  git config core.hooksPath maintainers/hooks
  echo "setup: core.hooksPath set to maintainers/hooks"
else
  echo "setup: core.hooksPath already maintainers/hooks"
fi

denylist="${EIS_SKILLS_DENYLIST:-$HOME/.config/eis-skills/denylist.txt}"
if [ ! -f "$denylist" ]; then
  mkdir -p "$(dirname "$denylist")"
  cat > "$denylist" <<'TXT'
# Denylist for the skills repo pre-push guard (maintainers/scripts/check-sensitive.sh).
# Kept OUTSIDE the repo on purpose: it lists YOUR names (people, companies, clients) that must never be published.
# One term per line: names of people, companies, clients, internal projects.
# Matching is case- and accent-insensitive, whole words. Lines starting with # are ignored.
TXT
  echo "setup: created $denylist (add one name per line)"
else
  echo "setup: denylist already exists at $denylist"
fi

if ! command -v gitleaks >/dev/null 2>&1; then
  echo "setup: WARNING gitleaks not installed; secrets are checked by regex only (see https://github.com/gitleaks/gitleaks)." >&2
fi
