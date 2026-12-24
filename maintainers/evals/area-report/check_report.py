#!/usr/bin/env python3
"""Structural check of an area-report file.

Usage: check_report.py REPORT --lang pt-BR [--teams "A,B"] [--blank]
Reads area-report/references/headings.md, checks the numbered headings in order,
the team subsections under 4.1, that no section is empty and, unless --blank,
that every footnote reference resolves. Prints OK or the problems; exit 1 on problems.
"""
import argparse, re, sys
from pathlib import Path

HEADINGS = Path(__file__).resolve().parents[3] / "area-report/references/headings.md"
ORDER = [("##", "1.", "summary"), ("###", "1.1", "cycle-objectives"), ("###", "1.2", "wins"),
         ("###", "1.3", "risks"), ("###", "1.4", "next-priorities"), ("##", "2.", "numbers"),
         ("###", "2.1", "indicators"), ("###", "2.2", "team-performance"), ("##", "3.", "how-we-worked"),
         ("###", "3.1", "initiatives"), ("###", "3.2", "ways-of-working"), ("##", "4.", "deliveries"),
         ("###", "4.1", "by-team"), ("###", "4.2", "external-clients"), ("###", "4.3", "internal-clients"),
         ("##", "5.", "sources")]

def table(lang):
    rows = {}
    lines = HEADINGS.read_text(encoding="utf-8").splitlines()
    head = [c.strip() for c in lines[[i for i, l in enumerate(lines) if l.startswith("| Key")][0]].strip("|").split("|")]
    col = head.index(lang)
    for l in lines:
        if l.startswith("| ") and not l.startswith("| Key") and not l.startswith("| ---"):
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            rows[cells[0]] = cells[col]
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("report"); ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--teams", default=""); ap.add_argument("--blank", action="store_true")
    a = ap.parse_args()
    t = table(a.lang)
    text = Path(a.report).read_text(encoding="utf-8")
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    lines = body.splitlines()
    probs = []
    heads = [(i, l) for i, l in enumerate(lines) if re.match(r"^#{1,4} ", l)]
    if not heads or not heads[0][1].startswith("# "):
        probs.append("first heading is not the # title")
    numbered = [(i, l) for i, l in heads if re.match(r"^#{2,3} ", l)]
    expected = [f"{lvl} {num} {t[key]}" for lvl, num, key in ORDER]
    got = [l.strip() for _, l in numbered]
    if got != expected:
        for k, e in enumerate(expected):
            g = got[k] if k < len(got) else "(missing)"
            if g != e:
                probs.append(f"heading {k+1}: expected '{e}', got '{g}'")
                break
        if len(got) != len(expected):
            probs.append(f"{len(got)} numbered headings, expected {len(expected)}")
    # team subsections under 4.1
    try:
        s = next(i for i, l in heads if l.strip() == f"### 4.1 {t['by-team']}")
        e = next(i for i, l in heads if l.strip() == f"### 4.2 {t['external-clients']}")
        teams = [l[5:].strip() for i, l in heads if s < i < e and l.startswith("#### ")]
        if a.teams and teams != [x.strip() for x in a.teams.split(",")]:
            probs.append(f"teams under 4.1: {teams}, expected {a.teams}")
        if not teams:
            probs.append("no #### team subsection under 4.1")
    except StopIteration:
        pass
    if not a.blank:
        idx = [i for i, _ in heads] + [len(lines)]
        for k, (i, l) in enumerate(heads):
            if l.startswith("## ") and k + 1 < len(heads) and heads[k + 1][1].startswith("### "):
                continue
            chunk = "\n".join(lines[i + 1: idx[k + 1]]).strip()
            if l.startswith("### 4.1") or l.startswith("# "):
                continue
            if not chunk:
                probs.append(f"empty section: {l.strip()}")
        refs = set(re.findall(r"\[\^([^\]]+)\](?!:)", body))
        defs = set(re.findall(r"^\[\^([^\]]+)\]:", body, flags=re.M))
        if refs - defs:
            probs.append(f"footnotes without definition: {sorted(refs - defs)}")
        if not refs:
            probs.append("no footnotes: numbers and deliveries must be cited")
    if probs:
        print("PROBLEMS"); [print(" -", p) for p in probs]; sys.exit(1)
    print("OK")

if __name__ == "__main__":
    main()
