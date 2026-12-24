#!/usr/bin/env python3
"""eis-meeting-setup: runs `eis_meeting_sync.py setup` from the sibling eis-meeting-sync skill.

Usage: python3 scripts/setup.py --notes-folder <folder> [--source granola|anarlog] [...]
       python3 scripts/setup.py --show
All flags: python3 scripts/setup.py --help. Prints JSON.
"""
import json
import os
import sys

# realpath: the skill folder may be a symlink (skills hub); the sibling lives next to the real folder
SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
CORE = os.path.join(SKILLS, "eis-meeting-sync", "scripts", "eis_meeting_sync.py")

if not os.path.exists(CORE):
    print(json.dumps({"ok": False, "problems": [
        f"eis-meeting-sync skill not found next to eis-meeting-setup ({CORE}): install both skills together"]}))
    sys.exit(1)
os.execv(sys.executable, [sys.executable, CORE, "setup"] + sys.argv[1:])
