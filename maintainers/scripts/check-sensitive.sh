#!/usr/bin/env bash
# Scan for sensitive data before it reaches the public repo.
#   maintainers/scripts/check-sensitive.sh                 scan the working tree
#   maintainers/scripts/check-sensitive.sh --range REV...  scan the commits `git rev-list REV...` returns
# Rules and options: maintainers/scripts/check_sensitive.py --help
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$here/check_sensitive.py" "$@"
