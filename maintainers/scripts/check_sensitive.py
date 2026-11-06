#!/usr/bin/env python3
"""Find sensitive data before it reaches the public repo.

Two modes:
  working tree (default)  scan every tracked or untracked, not-ignored file
  --range REV...          scan the lines added by the commits `git rev-list REV...`
                          returns (what a push sends)

Rules: private/ paths, secrets (gitleaks when installed, plus a regex
fallback), emails, CPF/CNPJ, phone numbers, /Users/ home paths and the terms
in the denylist kept outside the repo.

Exit code 0 = clean, 1 = findings, 2 = usage or git error.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from dataclasses import dataclass
from pathlib import Path

DEFAULT_DENYLIST = Path.home() / ".config" / "eis-skills" / "denylist.txt"

# Lines that may carry the author's name: the YAML `author:` field and the
# JSON author field. In plugin manifests the owner/author object also has a
# `"name": "First Last"` line, allowed there only.
ALLOWED_LINES = [
    re.compile(r"^\s*author:\s*[^:@/]+$"),
    re.compile(r'^\s*"author":\s*"[^"@/]+",?\s*$'),
    re.compile(r'^\s*"author":\s*\{\s*"name":\s*"[^"@/]+"\s*\},?\s*$'),
]
MANIFEST_NAME_LINE = re.compile(r'^\s*"name":\s*"[^"@/]+ [^"@/]+",?\s*$')
MANIFESTS = ("marketplace.json", "plugin.json")

# Placeholder values that must not be reported as secrets.
PLACEHOLDER = re.compile(
    r"^(<.*>|\$\{?.*|\{\{.*|%\(.*|x{3,}.*|\*{3,}.*|.*example.*|.*placeholder.*|.*changeme.*|"
    r"your[_-].*|os\.environ.*|getenv.*|env\[.*|process\.env.*|true|false|none|null)$",
    re.IGNORECASE,
)

SECRET_PATTERNS = [
    ("private-key", re.compile(r"-{5}BEGIN [A-Z ]*PRIVATE KEY( BLOCK)?-{5}")),
    ("aws-access-key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("slack-token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("slack-webhook", re.compile(r"hooks\.slack\.com/services/[A-Za-z0-9/]{20,}")),
    ("api-key-sk", re.compile(r"\bsk-(ant-|proj-|live-|test-)?[A-Za-z0-9_-]{20,}")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("url-credentials", re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]{3,}@[^\s]+")),
]

ASSIGNMENT = re.compile(
    r"(?i)\b(password|passwd|pwd|senha|secret|client[_-]?secret|token|access[_-]?token|"
    r"auth[_-]?token|api[_-]?key|apikey|access[_-]?key|private[_-]?key)\b[\"']?\s*[:=]\s*([\"']?)([^\s\"',;]+)"
)
SECRET_VALUE = re.compile(r"^[A-Za-z0-9_\-+/=.!#%^&*~]{8,}$")

EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")
EMAIL_ALLOWED = re.compile(
    r"(@example\.(com|org|net)$|@users\.noreply\.github\.com$|^git@github\.com$|^noreply@|^x+@x+(\.x+)+$)",
    re.IGNORECASE,
)

CPF_FMT = re.compile(r"(?<![\d.])\d{3}\.\d{3}\.\d{3}-\d{2}(?![\d-])")
CNPJ_FMT = re.compile(r"(?<![\d.])\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}(?![\d-])")
DIGITS_11_14 = re.compile(r"(?<![\w.])(\d{11}|\d{14})(?![\w.])")
PHONE_PATTERNS = [
    re.compile(r"\+\d{1,3}[\s.-]?\(?\d{1,4}\)?[\s.-]?\d{3,5}[\s.-]?\d{4}\b"),
    re.compile(r"\(\d{2}\)\s?9?\d{4}[\s-]?\d{4}\b"),
    re.compile(r"(?<![\d/.-])\d{2}\s9\d{4}-\d{4}\b"),
]
HOME_PATH = re.compile(r"(/Users/|/home/|[A-Za-z]:\\Users\\)(?![<{$*])[A-Za-z0-9._-]+")


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str
    detail: str
    commit: str = ""

    def format(self) -> str:
        where = f"{self.path}:{self.line}" if self.line else self.path
        commit = f" (commit {self.commit[:8]})" if self.commit else ""
        return f"  {where}: [{self.rule}] {self.detail}{commit}"


# ---------------------------------------------------------------- helpers

def git(*args: str, cwd: Path) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def mask(value: str) -> str:
    value = value.strip()
    if len(value) <= 6:
        return "*" * len(value)
    return value[:3] + "*" * min(len(value) - 3, 8)


def fold(text: str) -> str:
    """Lowercase and strip accents, for accent-insensitive denylist matching."""
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c)).lower()


def cpf_valid(digits: str) -> bool:
    if len(digits) != 11 or len(set(digits)) == 1:
        return False
    for size in (9, 10):
        total = sum(int(d) * w for d, w in zip(digits[:size], range(size + 1, 1, -1)))
        check = (total * 10) % 11 % 10
        if check != int(digits[size]):
            return False
    return True


def cnpj_valid(digits: str) -> bool:
    if len(digits) != 14 or len(set(digits)) == 1:
        return False
    weights = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    for size in (12, 13):
        w = weights if size == 12 else [6] + weights
        total = sum(int(d) * k for d, k in zip(digits[:size], w))
        rest = total % 11
        check = 0 if rest < 2 else 11 - rest
        if check != int(digits[size]):
            return False
    return True


def load_denylist(path: Path) -> list[tuple[str, re.Pattern]]:
    if not path.is_file():
        print(
            f"warning: denylist not found at {path}; people/company names are NOT being checked.",
            file=sys.stderr,
        )
        return []
    terms = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        term = raw.strip()
        if not term or term.startswith("#"):
            continue
        terms.append((term, re.compile(r"(?<!\w)" + re.escape(fold(term)) + r"(?!\w)")))
    return terms


# ---------------------------------------------------------------- line rules

def scan_line(text: str, denylist, path: str = "") -> list[tuple[str, str]]:
    """Return (rule, detail) pairs for one line of text."""
    if any(p.match(text) for p in ALLOWED_LINES):
        return []
    if path.endswith(MANIFESTS) and MANIFEST_NAME_LINE.match(text):
        return []
    hits: list[tuple[str, str]] = []

    for rule, pattern in SECRET_PATTERNS:
        for m in pattern.finditer(text):
            hits.append((f"secret:{rule}", mask(m.group(0))))
    for m in ASSIGNMENT.finditer(text):
        quoted, value = m.group(2), m.group(3).strip("\"'`")
        if not SECRET_VALUE.match(value) or PLACEHOLDER.match(value):
            continue
        # Unquoted values in prose ("token: something") need a digit to count.
        if quoted or re.search(r"\d", value):
            hits.append(("secret:assignment", f"{m.group(1)}={mask(value)}"))

    for m in EMAIL.finditer(text):
        if not EMAIL_ALLOWED.search(m.group(0)):
            hits.append(("email", mask(m.group(0))))

    for m in CPF_FMT.finditer(text):
        hits.append(("cpf", mask(m.group(0))))
    for m in CNPJ_FMT.finditer(text):
        hits.append(("cnpj", mask(m.group(0))))
    for m in DIGITS_11_14.finditer(text):
        digits = m.group(1)
        if len(digits) == 11 and cpf_valid(digits):
            hits.append(("cpf", mask(digits)))
        elif len(digits) == 14 and cnpj_valid(digits):
            hits.append(("cnpj", mask(digits)))

    seen_phone = False
    for pattern in PHONE_PATTERNS:
        for m in pattern.finditer(text):
            if not seen_phone:
                hits.append(("phone", mask(m.group(0))))
                seen_phone = True

    for m in HOME_PATH.finditer(text):
        hits.append(("home-path", m.group(1) + "…"))

    if denylist:
        folded = fold(text)
        for term, pattern in denylist:
            if pattern.search(folded):
                hits.append(("denylist", f"term '{mask(term)}'"))
    return hits


def is_private_path(path: str) -> bool:
    return path == "private" or path.startswith("private/")


# ---------------------------------------------------------------- working tree

def working_tree_files(root: Path) -> list[str]:
    out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=root)
    return sorted({p for p in out.split("\0") if p})


def read_text(path: Path) -> str | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def scan_working_tree(root: Path, denylist) -> list[Finding]:
    findings: list[Finding] = []
    for rel in working_tree_files(root):
        if is_private_path(rel):
            findings.append(Finding(rel, 0, "private-path", "files under private/ never go to the public repo"))
            continue
        full = root / rel
        if full.is_symlink() or not full.is_file():
            continue
        text = read_text(full)
        if text is None:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            for rule, detail in scan_line(line, denylist, rel):
                findings.append(Finding(rel, number, rule, detail))
    return findings


# ---------------------------------------------------------------- commit range

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def scan_commits(root: Path, rev_args: list[str], denylist) -> tuple[list[Finding], list[str]]:
    commits = [c for c in git("rev-list", *rev_args, cwd=root).split() if c]
    findings: list[Finding] = []
    for sha in commits:
        names = git("diff-tree", "--root", "-r", "-m", "--no-commit-id", "--name-only", "--no-renames", sha, cwd=root)
        for name in sorted(set(names.split("\n"))):
            if name and is_private_path(name):
                findings.append(Finding(name, 0, "private-path", "files under private/ never go to the public repo", sha))
        diff = git(
            "diff-tree", "--root", "-r", "-m", "-p", "--no-commit-id", "--no-color",
            "--no-renames", "--unified=0", "--no-ext-diff", sha, cwd=root,
        )
        path, line_no = "", 0
        for raw in diff.split("\n"):
            if raw.startswith("+++ "):
                target = raw[4:]
                path = "" if target == "/dev/null" else target[2:] if target.startswith("b/") else target
                continue
            if raw.startswith("diff --git") or raw.startswith("--- "):
                continue
            hunk = HUNK.match(raw)
            if hunk:
                line_no = int(hunk.group(1))
                continue
            if raw.startswith("+") and path:
                if not is_private_path(path):
                    for rule, detail in scan_line(raw[1:], denylist, path):
                        findings.append(Finding(path, line_no, rule, detail, sha))
                line_no += 1
    return findings, commits


# ---------------------------------------------------------------- gitleaks

def gitleaks_findings(root: Path, rev_args: list[str] | None, files: set[str] | None) -> list[Finding] | None:
    """Run gitleaks; None when it is not installed or disabled."""
    if os.environ.get("EIS_SKILLS_NO_GITLEAKS") == "1" or not shutil.which("gitleaks"):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.json"
        cmd = ["gitleaks"]
        if rev_args is not None:
            cmd += ["git", str(root), "--log-opts", " ".join(rev_args)]
        else:
            cmd += ["dir", str(root)]
        cmd += ["--no-banner", "--redact", "--exit-code", "0", "--log-level", "error",
                "--report-format", "json", "--report-path", str(report)]
        result = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        if result.returncode != 0 or not report.exists():
            print(f"warning: gitleaks failed ({result.stderr.strip()[:200]}); using regex rules only.", file=sys.stderr)
            return None
        try:
            data = json.loads(report.read_text() or "[]")
        except json.JSONDecodeError:
            return None
    findings = []
    for item in data or []:
        rel = item.get("File", "")
        if rel.startswith(str(root)):
            rel = os.path.relpath(rel, root)
        if files is not None and rel not in files:
            continue
        findings.append(Finding(rel, int(item.get("StartLine") or 0),
                                f"secret:gitleaks:{item.get('RuleID', '?')}",
                                item.get("Description", "secret"), item.get("Commit", "")))
    return findings


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--range", nargs=argparse.REMAINDER, metavar="REV",
                        help="scan commits from `git rev-list REV...` instead of the working tree")
    parser.add_argument("--repo", default=".", help="repository root (default: current directory)")
    parser.add_argument("--denylist", default=os.environ.get("EIS_SKILLS_DENYLIST", str(DEFAULT_DENYLIST)))
    args = parser.parse_args(argv)

    try:
        root = Path(git("rev-parse", "--show-toplevel", cwd=Path(args.repo)).strip())
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 2

    denylist = load_denylist(Path(args.denylist).expanduser())
    try:
        if args.range is not None:
            if not args.range:
                parser.error("--range needs at least one revision")
            findings, commits = scan_commits(root, args.range, denylist)
            scope = f"{len(commits)} commit(s)"
            leaks = gitleaks_findings(root, args.range, None) if commits else []
        else:
            findings = scan_working_tree(root, denylist)
            files = set(working_tree_files(root))
            scope = f"{len(files)} file(s) in the working tree"
            leaks = gitleaks_findings(root, None, files)
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 2

    if leaks is None:
        print("note: gitleaks not available; secrets checked by the regex fallback only.", file=sys.stderr)
    else:
        findings += leaks

    unique = sorted(set(findings), key=lambda f: (f.path, f.line, f.rule, f.commit))
    if not unique:
        print(f"check-sensitive: clean ({scope}).")
        return 0
    print(f"check-sensitive: {len(unique)} finding(s) in {scope}:", file=sys.stderr)
    for finding in unique:
        print(finding.format(), file=sys.stderr)
    print("Remove the data (rewrite the commit if it is already committed) and try again.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
