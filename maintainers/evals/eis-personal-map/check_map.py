#!/usr/bin/env python3
"""Structural checker for an eis-personal-map workspace.

Usage: python3 maintainers/evals/eis-personal-map/check_map.py <workspace folder> [--notes-folder PATH]

Checks config.json, USER.md (no front-matter, the title first, the five sections in the order of the
labels, the basis of every item, the word limit, the 1,100-character limit), the FAQ files (front-matter,
title, question blocks, Type and Source lines, duplicates), the two derived
indexes against the files, and the privacy.blocked lines. Prints one line per
problem and exits 1 when any is found. Warnings do not fail the run.

Stdlib only.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

USER_LABELS = ["user_who", "user_principles", "user_beliefs", "user_reasoning", "user_rejects"]
TYPES = {"how-to", "explainer", "opinion"}
DATE = r"\d{4}-\d{2}-\d{2}"
IN_CONVERSATION = r"(?:declared in conversation|declarado em conversa|declarado en conversaci[oó]n)"
DECLARED = r"(?:declared|declarado)"
BASIS_CONVERSATION = re.compile(rf"^{IN_CONVERSATION} {DATE}$", re.I)
BASIS_SOURCE = re.compile(rf"^{DECLARED} {DATE} · .+$", re.I)
FORBIDDEN_IN_ABOUT = set('\\/:*?"<>|#^[]')
MAX_WORDS = 25
MAX_USER_CHARS = 1100
MAX_DESCRIPTION = 300
MAX_QUESTION = 300

problems = []
warnings = []


def err(where, msg):
    problems.append(f"{where}: {msg}")


def warn(where, msg):
    warnings.append(f"{where}: {msg}")


def fold(text):
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).casefold().strip()


def split_frontmatter(text):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return None, text
    return text[4:end], text[end + 5:]


def parse_yaml(block):
    """Minimal YAML: scalars and block lists of scalars. Enough for this format."""
    data, key = {}, None
    for line in (block or "").splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            data[key] = [] if val == "" else val.strip('"')
        elif line.lstrip().startswith("- ") and key is not None:
            if not isinstance(data.get(key), list):
                data[key] = []
            data[key].append(line.lstrip()[2:].strip().strip('"'))
    return data


def link_text(value):
    m = re.match(r"^\[\[([^\]|#]+)", (value or "").strip())
    return m.group(1).strip() if m else ""


def load_json(path, where):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(where, "file not found")
    except json.JSONDecodeError as exc:
        err(where, f"invalid JSON ({exc})")
    return None


# --------------------------------------------------------------------------- config
def check_config(folder):
    cfg = load_json(folder / "config.json", "config.json")
    if cfg is None:
        return {}
    if not isinstance(cfg, dict):
        err("config.json", "not a JSON object")
        return {}
    if cfg.get("schemaVersion") != 1:
        err("config.json", f"schemaVersion must be 1, found {cfg.get('schemaVersion')!r}")
    if not cfg.get("notesFolder"):
        err("config.json", "notesFolder is empty")
    if not cfg.get("language"):
        err("config.json", "language is empty")
    labels = cfg.get("labels")
    if not isinstance(labels, dict):
        err("config.json", "labels is missing")
    else:
        for key in USER_LABELS:
            if not labels.get(key):
                err("config.json", f"labels.{key} is empty")
    for root in cfg.get("categories", []) or []:
        if not re.match(r"^[A-Za-z0-9_-]+$", str(root)):
            err("config.json", f"category root {root!r} must be one word (letters, digits, - and _)")
    rounds = cfg.get("judges", {}).get("maxRounds", 2) if isinstance(cfg.get("judges"), dict) else 2
    if not isinstance(rounds, int) or not 0 <= rounds <= 5:
        err("config.json", f"judges.maxRounds must be an integer 0-5, found {rounds!r}")
    for line in (cfg.get("privacy", {}) or {}).get("blocked", []) or []:
        if line.startswith("/") and line.endswith("/") and len(line) > 2:
            try:
                re.compile(line[1:-1])
            except re.error as exc:
                err("config.json", f"privacy.blocked {line!r} is not a valid regular expression ({exc})")
    return cfg


def blocked_patterns(cfg):
    out = []
    for line in (cfg.get("privacy", {}) or {}).get("blocked", []) or []:
        if line.startswith("/") and line.endswith("/") and len(line) > 2:
            try:
                out.append(re.compile(line[1:-1], re.I))
            except re.error:
                pass
        elif line.strip():
            out.append(re.compile(re.escape(line.strip()), re.I))
    return out


def check_blocked(where, text, patterns):
    for pat in patterns:
        if pat.search(text):
            err(where, f"holds blocked text matching {pat.pattern!r}")


# ----------------------------------------------------------------------------- user
def check_user(folder, cfg, patterns):
    path = folder / "USER.md"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    where = "USER.md"
    check_blocked(where, text, patterns)
    fm_block, body = split_frontmatter(text)
    if fm_block is not None:
        warn(where, "has a front-matter block; pmap-user removes it on the next write")
    if not body.lstrip("\n").startswith("# "):
        err(where, "the first line must be the '# ' title")

    titles = [l for l in body.splitlines() if l.startswith("# ")]
    if len(titles) != 1:
        err(where, f"expected exactly one '# ' title, found {len(titles)}")

    labels = cfg.get("labels", {}) if isinstance(cfg.get("labels"), dict) else {}
    expected = [labels.get(k, "") for k in USER_LABELS]
    headings = [l[3:].strip() for l in body.splitlines() if l.startswith("## ")]
    if all(expected) and headings != expected:
        err(where, f"sections must be {expected}, found {headings}")

    sections, current = {}, None
    for line in body.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)

    seen = {}
    who = expected[0] if expected else (headings[0] if headings else None)
    chars = 0
    for name, lines in sections.items():
        bullets = [l for l in lines if l.startswith("- ")]
        prose = "\n".join(l for l in lines if l.strip() and not l.startswith("- ")).strip()
        if name == who:
            if bullets:
                err(where, f"section {name!r} must be prose, found {len(bullets)} bullets")
            chars += len(" ".join(prose.split()))
            count = len([s for s in re.split(r"(?<=[.!?])\s+", prose) if s.strip()])
            if prose and not 3 <= count <= 6:
                warn(where, f"section {name!r} has about {count} sentences (3 to 5 expected)")
            continue
        if prose:
            err(where, f"section {name!r} must hold only bullets, found other text: {prose.splitlines()[0][:60]!r}")
        for bullet in bullets:
            item = bullet[2:].strip()
            if " — " not in item:
                err(where, f"item without a basis: {item[:60]!r}")
                continue
            statement, basis = item.rsplit(" — ", 1)
            statement, basis = statement.strip(), basis.strip()
            if not (BASIS_CONVERSATION.match(basis) or BASIS_SOURCE.match(basis)):
                err(where, f"basis not in one of the two forms: {basis[:80]!r}")
            elif BASIS_SOURCE.match(basis):
                sources = basis.split(" · ")[1:]
                if not sources or any(not s.strip() for s in sources):
                    err(where, f"basis with an empty source: {basis[:80]!r}")
            chars += len(statement)
            words = len(statement.split())
            if words > MAX_WORDS:
                err(where, f"item of {words} words (max {MAX_WORDS}): {statement[:60]!r}")
            key = fold(statement)
            if key in seen:
                err(where, f"item repeated in {seen[key]!r} and {name!r}: {statement[:60]!r}")
            else:
                seen[key] = name
    if chars > MAX_USER_CHARS:
        warn(where, f"{chars} characters of text (max {MAX_USER_CHARS}); pmap-user --fit proposes the cut")


# ------------------------------------------------------------------------------ faq
def parse_faq(path):
    """Returns (front-matter dict, list of question dicts, list of problems)."""
    text = path.read_text(encoding="utf-8")
    name = path.name
    fm_block, body = split_frontmatter(text)
    if fm_block is None:
        err(name, "no front-matter")
        return {}, [], text
    fm = parse_yaml(fm_block)
    lines = body.splitlines()
    questions, current, in_code = [], None, False
    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
        if line.startswith("## ") and not in_code:
            current = {"heading": line[3:].rstrip().rstrip("#").strip(), "answer": [], "type": "", "sources": []}
            questions.append(current)
            continue
        if current is None:
            continue
        if line.startswith("Type:"):
            current["type"] = line[5:].strip()
        elif line.startswith("Source:"):
            current["sources"].append(line[7:].strip())
        elif not current["type"] and not current["sources"]:
            current["answer"].append(line)
    return fm, questions, text


def check_faqs(faq_folder, cfg, patterns):
    """Returns {file name: (front-matter, questions)} for the index check."""
    found = {}
    if not faq_folder.exists():
        return found
    abouts = {}
    for path in sorted(faq_folder.glob("FAQ - *.md")):
        name = path.name
        fm, questions, text = parse_faq(path)
        if not fm:
            continue
        check_blocked(name, text, patterns)
        found[name] = (fm, questions)

        if fm.get("type") != "faq":
            err(name, f"type must be faq, found {fm.get('type')!r}")
        about = link_text(fm.get("about", ""))
        if not about:
            err(name, "about is missing or is not a [[link]]")
        else:
            if FORBIDDEN_IN_ABOUT & set(about) or about.startswith(".") or len(about) > 120:
                err(name, f"about {about!r} is not usable as a file name")
            key = fold(about)
            if key in abouts:
                err(name, f"about {about!r} is already the about of {abouts[key]}")
            else:
                abouts[key] = name
        description = fm.get("description", "")
        if isinstance(description, list) or not str(description).strip():
            err(name, "description is empty")
        elif len(str(description)) > MAX_DESCRIPTION:
            err(name, f"description of {len(str(description))} characters (max {MAX_DESCRIPTION})")
        elif "<" in str(description) or ">" in str(description):
            err(name, "description holds < or >")

        titles = [l for l in text.splitlines() if l.startswith("# ")]
        if len(titles) != 1:
            err(name, f"expected exactly one '# ' title, found {len(titles)}")
        elif not titles[0].startswith("# FAQ - "):
            err(name, f"title must start with '# FAQ - ', found {titles[0][:40]!r}")

        seen = {}
        for q in questions:
            heading = q["heading"]
            if not heading:
                err(name, "a question has an empty heading")
                continue
            if len(heading) > MAX_QUESTION:
                err(name, f"question of {len(heading)} characters (max {MAX_QUESTION}): {heading[:40]!r}")
            key = fold(heading)
            if key in seen:
                err(name, f"question repeated: {heading[:60]!r}")
            seen[key] = True
            answer = "\n".join(q["answer"]).strip()
            if not answer:
                err(name, f"question without an answer: {heading[:60]!r}")
            for line in answer.splitlines():
                if line.startswith("#"):
                    err(name, f"answer line starts with '#' in {heading[:40]!r}: {line[:40]!r}")
            if not q["type"]:
                warn(name, f"question without a Type: line: {heading[:60]!r}")
            elif q["type"] not in TYPES:
                err(name, f"Type {q['type']!r} is not one of {sorted(TYPES)}: {heading[:40]!r}")
            if not q["sources"]:
                warn(name, f"question without a Source: line: {heading[:60]!r}")
            elif any(not s for s in q["sources"]):
                err(name, f"empty Source: line in {heading[:40]!r}")
    return found


# -------------------------------------------------------------------------- indexes
def category_of(fm, cfg):
    roots = cfg.get("categories") or ["work", "personal"]
    tags = fm.get("tags", [])
    if isinstance(tags, str):
        tags = [tags]
    for tag in tags:
        tag = str(tag).strip()
        for root in roots:
            if tag == root or tag.startswith(f"{root}/"):
                return tag
    return ""


def check_indexes(folder, cfg, found):
    expected_folder = cfg.get("faqsFolder", "") or ""
    faqs = load_json(folder / "faqs.json", "faqs.json")
    questions = load_json(folder / "questions.json", "questions.json")

    if isinstance(faqs, dict):
        if faqs.get("schemaVersion") != 1:
            err("faqs.json", f"schemaVersion must be 1, found {faqs.get('schemaVersion')!r}")
        if faqs.get("faqsFolder", "") != expected_folder:
            err("faqs.json", f"faqsFolder {faqs.get('faqsFolder')!r} differs from config.json {expected_folder!r}")
        listed = {e.get("path"): e for e in faqs.get("faqs", []) if isinstance(e, dict)}
        for name in found:
            if name not in listed:
                err("faqs.json", f"{name} is not listed")
        for name in listed:
            if name not in found:
                err("faqs.json", f"{name} is listed but there is no such FAQ file")
        order = [e.get("about", "") for e in faqs.get("faqs", []) if isinstance(e, dict)]
        if order != sorted(order, key=fold):
            err("faqs.json", "entries are not sorted by about")
        for name, entry in listed.items():
            if name not in found:
                continue
            fm, qs = found[name]
            about = link_text(fm.get("about", ""))
            if entry.get("about") != about:
                err("faqs.json", f"{name}: about {entry.get('about')!r} differs from the file's {about!r}")
            if (entry.get("description") or "") != (fm.get("description") or ""):
                err("faqs.json", f"{name}: description differs from the file's")
            related = fm.get("related", [])
            if isinstance(related, str):
                related = [related]
            if [link_text(r) for r in related] != (entry.get("related") or []):
                err("faqs.json", f"{name}: related differs from the file's")
            if entry.get("questions") != len(qs):
                err("faqs.json", f"{name}: questions {entry.get('questions')!r}, file has {len(qs)}")
            if (entry.get("category") or "") != category_of(fm, cfg):
                err("faqs.json", f"{name}: category {entry.get('category')!r}, file gives {category_of(fm, cfg)!r}")
            extra = set(entry) - {"path", "about", "description", "related", "questions", "category"}
            if extra:
                err("faqs.json", f"{name}: unexpected keys {sorted(extra)}")

    if isinstance(questions, dict):
        if questions.get("schemaVersion") != 1:
            err("questions.json", f"schemaVersion must be 1, found {questions.get('schemaVersion')!r}")
        if questions.get("faqsFolder", "") != expected_folder:
            err("questions.json", f"faqsFolder {questions.get('faqsFolder')!r} differs from config.json {expected_folder!r}")
        expected = []
        for name in sorted(found, key=lambda n: fold(link_text(found[n][0].get("about", "")))):
            fm, qs = found[name]
            for q in qs:
                expected.append({
                    "faq": name,
                    "about": link_text(fm.get("about", "")),
                    "question": q["heading"],
                    "type": q["type"],
                    "heading": q["heading"],
                    "sources": len(q["sources"]),
                })
        listed = [e for e in questions.get("questions", []) if isinstance(e, dict)]
        if len(listed) != len(expected):
            err("questions.json", f"{len(listed)} entries, the files hold {len(expected)}")
        for got, want in zip(listed, expected):
            for key in ("faq", "about", "question", "type", "heading", "sources"):
                if got.get(key) != want[key]:
                    err("questions.json", f"{want['faq']} / {want['heading'][:40]!r}: {key} is {got.get(key)!r}, files give {want[key]!r}")
            extra = set(got) - {"faq", "about", "question", "type", "heading", "sources"}
            if extra:
                err("questions.json", f"{want['faq']}: unexpected keys {sorted(extra)}")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__.strip())
        return 2
    folder = Path(args[0]).expanduser().resolve()
    if not folder.is_dir():
        print(f"{folder}: not a folder")
        return 2

    cfg = check_config(folder)
    patterns = blocked_patterns(cfg)
    check_user(folder, cfg, patterns)
    faq_folder = Path(cfg["faqsFolder"]).expanduser() if cfg.get("faqsFolder") else folder / "faqs"
    found = check_faqs(faq_folder, cfg, patterns)
    check_indexes(folder, cfg, found)

    for line in warnings:
        print(f"warning: {line}")
    for line in problems:
        print(line)
    if problems:
        print(f"{len(problems)} problem(s)")
        return 1
    print(f"OK - {len(found)} FAQ file(s), {sum(len(q) for _, q in found.values())} question(s), {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
