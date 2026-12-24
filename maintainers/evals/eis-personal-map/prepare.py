#!/usr/bin/env python3
"""Builds one sandbox workdir for an eval case.

Usage: python3 maintainers/evals/eis-personal-map/prepare.py <workdir> [--empty]

Default: copies fixtures/map-basic into <workdir>/vault/eis-ops, fixtures/vault
into <workdir>/vault (the notes folder), fixtures/sources into <workdir>/sources,
points config.json's notesFolder at <workdir>/vault, and writes the sandbox
pointer <workdir>/eis-ops-pointer.json plus the eis-ops AGENTS.md row, by running
the plugin's own eis_ops.py with EIS_OPS_POINTER set to that file.

--empty: only <workdir>/vault (notes folder with its notes) and <workdir>/sources,
no eis-ops and no pointer file, for the setup cases.

The user's real pointer (~/.config/eis-ops/eis-ops-pointer.json) is never read or
written: every eis_ops.py call here passes EIS_OPS_POINTER.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "fixtures"
EIS_OPS = ROOT.parents[2] / "eis-personal-map" / "eis-ops" / "eis_ops.py"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    empty = "--empty" in sys.argv[1:]
    if not args:
        print(__doc__.strip())
        return 2
    workdir = Path(args[0]).expanduser().resolve()
    if workdir.exists():
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True)

    vault = workdir / "vault"
    shutil.copytree(FIXTURES / "vault", vault)
    shutil.copytree(FIXTURES / "sources", workdir / "sources")
    pointer = workdir / "eis-ops-pointer.json"

    if not empty:
        shutil.copytree(FIXTURES / "map-basic" / "eis-ops", vault / "eis-ops")
        config = vault / "eis-ops" / "personal-map" / "config.json"
        data = json.loads(config.read_text(encoding="utf-8"))
        data["notesFolder"] = str(vault)
        config.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        env = dict(os.environ, EIS_OPS_POINTER=str(pointer))
        for argv in (
            ["init", str(vault)],
            ["register", "--plugin", "eis-personal-map", "--desc", "test",
             "--eis-ops", str(vault / "eis-ops")],
        ):
            out = subprocess.run([sys.executable, str(EIS_OPS)] + argv,
                                 env=env, capture_output=True, text=True)
            if out.returncode != 0:
                print(f"eis_ops.py {argv[0]} failed: {out.stderr.strip()}")
                return 1

    print(json.dumps({
        "workdir": str(workdir),
        "vault": str(vault),
        "workspace": str(vault / "eis-ops" / "personal-map") if not empty else "",
        "sources": str(workdir / "sources"),
        "pointer": str(pointer),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
