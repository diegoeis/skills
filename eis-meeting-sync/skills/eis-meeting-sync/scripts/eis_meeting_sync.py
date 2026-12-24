#!/usr/bin/env python3
"""eis-meeting-sync: meetings (Granola | Anarlog) -> Markdown notes. Deterministic part, stdlib only.

Usage: eis_meeting_sync.py [--settings PATH] <command> ...        (every command prints JSON)

Settings: one JSON file, <notes folder>/eis-meeting-sync-settings-local.json. It holds the API
keys and every option. Relative paths in it are relative to the notes folder (the folder of the
file). The script finds it with, in this order: --settings (file or folder), the env var
EIS_MEETING_SYNC_SETTINGS, the one-line pointer written by setup in the per-OS config folder:
Windows %APPDATA%\\eis-meeting-sync\\settings-path; macOS and Linux
$XDG_CONFIG_HOME/eis-meeting-sync/settings-path or ~/.config/eis-meeting-sync/settings-path.
State and queue: <notes folder>/.eis-meeting-sync/.

Commands:
  setup --notes-folder P [--source granola|anarlog] [--transcripts-folder F] [--template P]
        [--instructions P] [--link-style markdown|wikilink] [--people-notes-folder F]
        [--my-name N] [--owner-email E] [--lookback-days N] [--timezone TZ] [--no-pointer]
        [--rule-template P (--rule-title-contains T | --rule-folder F)... [--rule-instructions P]]
        [--remove-rule N]
      Create the settings from the example (never overwritten), apply the flags, write the
      pointer, chmod 600 the file (where the OS supports it) and validate. Without --notes-folder it edits the
      settings already found. --rule-* adds a template rule (or replaces the rule with the same
      conditions); --remove-rule N removes rule N (1-based, as listed in `template_rules`).
  setup --show   Settings path, values (API keys masked) and detected tools. Writes nothing.
  precheck       Fetch recent meetings from the source, write missing transcripts, queue the
                 meetings whose note is missing. Last line is {"wakeAgent": false} when there
                 is nothing for the agent.
  pending        List queued meetings (context file + target note path).
  check <id>     Validate the note the agent wrote; dequeue it when valid.

The agent only writes the note body. Listing, dedupe by <source>_id, file names, YAML, links and
the transcript happen here. The note structure comes from the template ("## " headings) and the
writing rules from the instructions file next to it. `template_rules` (first match wins) picks
another template for a meeting by its title or its folder in the source tool.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sources  # noqa: E402

SCRIPT = os.path.abspath(__file__)
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
EXAMPLE_SETTINGS = os.path.join(ASSETS, "eis-meeting-sync-settings.example.json")
SETUP_SCRIPT = os.path.normpath(os.path.join(os.path.dirname(HERE), "..", "eis-meeting-setup", "scripts", "setup.py"))
SETTINGS_NAME = "eis-meeting-sync-settings-local.json"
STATE_NAME = ".eis-meeting-sync"
ENV_SETTINGS = "EIS_MEETING_SYNC_SETTINGS"
LINK_STYLES = ("markdown", "wikilink")
INVALID_CHARS = re.compile(r'[\\:*?"<>|]')
def read(path, size=-1):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read(size)


# The example file is the single source of the keys and their defaults.
DEFAULTS = json.loads(read(EXAMPLE_SETTINGS))


class SetupRequired(Exception):
    pass



# ---------- settings ----------

def config_dir():
    """Per-OS config folder of the tool: %APPDATA% on Windows, else $XDG_CONFIG_HOME or ~/.config."""
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "eis-meeting-sync"


def pointer_path():
    return str(config_dir() / "settings-path")


def as_settings_path(p):
    p = os.path.abspath(os.path.expanduser(p))
    return os.path.join(p, SETTINGS_NAME) if os.path.isdir(p) else p


def find_settings(flag=None):
    """(path or None, how): --settings, then $EIS_MEETING_SYNC_SETTINGS, then the pointer file."""
    if flag:
        return as_settings_path(flag), "--settings"
    if os.environ.get(ENV_SETTINGS):
        return as_settings_path(os.environ[ENV_SETTINGS]), ENV_SETTINGS
    pp = pointer_path()
    if os.path.exists(pp):
        line = read(pp).strip()
        if line:
            return as_settings_path(line), pp
    return None, None


def load_settings(path):
    """Settings + derived paths (_path, _notes, _state, _pending, _state_file). Keys missing in
    the file come from the example; empty API keys fall back to the env var of the same name."""
    if not path or not os.path.exists(path):
        raise SetupRequired(f"settings not found{': ' + path if path else ''}")
    cfg = {**DEFAULTS, **json.loads(read(path))}
    for k in sources.all_keys():
        cfg[k] = (cfg.get(k) or os.environ.get(k) or "").strip()
    notes = os.path.dirname(os.path.abspath(path))
    state = os.path.join(notes, STATE_NAME)
    cfg.update(_path=os.path.abspath(path), _notes=notes, _state=state,
               _pending=os.path.join(state, "pending"), _state_file=os.path.join(state, "state.json"))
    return cfg


def resolve(cfg, p):
    """A settings path: absolute (or ~) as is, else relative to the notes folder."""
    p = os.path.expanduser(p or "")
    return os.path.normpath(p if os.path.isabs(p) else os.path.join(cfg["_notes"], p))


def require_ready(cfg):
    if not cfg["source"]:
        raise SetupRequired(f"no source in {cfg['_path']}")


def masked(cfg):
    keys = set(sources.all_keys())
    return {k: ("<set>" if v else "") if k in keys else v for k, v in cfg.items() if not k.startswith("_")}


def tz(cfg):
    return ZoneInfo(cfg["timezone"]) if cfg.get("timezone") else datetime.now().astimezone().tzinfo


def template_path(cfg):
    return resolve(cfg, cfg["template"])


def sibling_instructions(template):
    return re.sub(r"\.md$", "", template) + ".instructions.md"


def instructions_path(cfg, rule=None):
    """Writing rules of the default template, or of a rule: the rule's `instructions`, else the
    file next to the rule's template, else the default template's instructions."""
    if rule:
        if rule.get("instructions"):
            return resolve(cfg, rule["instructions"])
        own = resolve(cfg, sibling_instructions(rule["template"]))
        if os.path.exists(own):
            return own
    return resolve(cfg, cfg.get("instructions") or sibling_instructions(cfg["template"]))


# ---------- template rules ----------

RULE_CONDITIONS = ("title_contains", "folder")


def rule_matches(rule, meeting):
    """Every condition in the rule must hold (case-insensitive). title_contains: substring of the
    title. folder: one of the meeting's folders in the source tool, or a parent of it ("A" also
    matches "A/B"). A rule without conditions never matches."""
    conds = [c for c in RULE_CONDITIONS if rule.get(c)]
    if not conds:
        return False
    if rule.get("title_contains") and rule["title_contains"].casefold() not in (meeting.get("title") or "").casefold():
        return False
    if rule.get("folder"):
        want = rule["folder"].strip("/").casefold()
        have = [f.strip("/").casefold() for f in meeting.get("folders") or [] if f]
        if not any(f == want or f.startswith(want + "/") for f in have):
            return False
    return True


def pick_rule(cfg, meeting):
    """The first template rule that matches the meeting, or None (default template)."""
    return next((r for r in cfg.get("template_rules") or [] if isinstance(r, dict) and r.get("template")
                 and rule_matches(r, meeting)), None)


def load_state(cfg):
    state = {}
    if os.path.exists(cfg["_state_file"]):
        state = json.loads(read(cfg["_state_file"]))
    if "uuid_by_note_id" in state:  # legacy state layout
        state.setdefault("cache", {}).setdefault("granola", {})["uuid_by_note_id"] = state.pop("uuid_by_note_id")
    state.setdefault("cache", {})
    state.setdefault("reported_ambiguous", [])
    return state


def save_state(cfg, state):
    os.makedirs(cfg["_state"], exist_ok=True)
    tmp = cfg["_state_file"] + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, ensure_ascii=False)
    os.replace(tmp, cfg["_state_file"])


# ---------- pure helpers (unit-tested) ----------

def sanitize(title):
    return re.sub(r"\s+", " ", INVALID_CHARS.sub("", title.replace("/", "-"))).strip()


def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def is_upcoming(meeting, now):
    """True while the meeting hasn't started yet (pre-created from the calendar)."""
    start = parse_dt(meeting.get("start"))
    return bool(start) and start > now


def meeting_date(meeting, zone):
    return (parse_dt(meeting.get("start")) or parse_dt(meeting["created_at"])).astimezone(zone).strftime("%Y-%m-%d")


def speaker_name(item, my_name):
    if item.get("is_self"):
        return my_name or "Eu"
    return item.get("speaker") or "Participante"


def transcript_body(items, my_name):
    """Merge consecutive lines of the same speaker into one paragraph."""
    blocks = []
    for it in items:
        text = (it.get("text") or "").strip()
        if not text:
            continue
        who = speaker_name(it, my_name)
        if blocks and blocks[-1][0] == who:
            blocks[-1][1].append(text)
        else:
            blocks.append((who, [text]))
    return "\n\n".join(f"**{who}:** {' '.join(parts)}" for who, parts in blocks)


def make_link(name, path, from_dir, style):
    """wikilink: [[name]] (also for a name without a note). markdown: [name](relative%20path.md),
    or the plain name when there is no file to point at."""
    if style == "wikilink":
        return f"[[{name}]]"
    if not path:
        return name
    return f"[{name}]({urllib.parse.quote(os.path.relpath(path, from_dir))})"


def yq(s):
    """Double-quoted YAML scalar."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def resolve_people(meeting, my_name, owner_email, index=None):
    """Participants except the owner, as (name, note path or None). With an index (people notes
    found in the vault) names, e-mails and aliases resolve to the person note."""
    index = index or {"name": {}, "email": {}}
    speakers = {it.get("speaker") for it in meeting.get("transcript") or []} - {None}
    people = []
    for a in meeting.get("participants") or []:
        email, name = (a.get("email") or "").lower(), (a.get("name") or "").strip()
        if (owner_email and email == owner_email.lower()) or (my_name and name == my_name):
            continue
        if email in index["email"]:
            people.append(index["email"][email])
            continue
        if not name:
            continue  # only an e-mail and no person note: don't invent a name
        cands = [name] + sorted(s for s in speakers if s.startswith(name + " "))
        hit = next((index["name"][c.lower()] for c in cands if c.lower() in index["name"]), None)
        if not hit:
            pref = [n for k, n in index["name"].items() if k.startswith(name.lower() + " ")]
            hit = pref[0] if len(set(pref)) == 1 else (max(cands, key=len), None)
        people.append(hit)
    return list(dict.fromkeys(people))


def split_front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def yaml_keys(template_yaml):
    return re.findall(r"^([A-Za-z_]+):", template_yaml, re.M)


def fill_yaml(template_yaml, values, append=()):
    """Replace top-level keys of the template YAML, keeping order and other keys.
    Keys listed in `append` that the template lacks are added at the end."""
    lines, out, skip = template_yaml.split("\n"), [], False

    def render(k, v):
        if isinstance(v, list):
            return [f"{k}:"] + [f"  - {yq(x)}" for x in v]  # empty list stays an empty key
        return [f"{k}: {v}"]

    for line in lines:
        key = re.match(r"^([A-Za-z_]+):", line)
        if key:
            skip = False
            if key.group(1) in values:
                out += render(key.group(1), values[key.group(1)])
                skip = True
                continue
        elif skip and (line.startswith("  ") or line.startswith("- ")):
            continue
        out.append(line)
    present = set(yaml_keys(template_yaml))
    for k in append:
        if k not in present and k in values:
            out += render(k, values[k])
    return "\n".join(out)


def template_list(yaml, key):
    m = re.search(rf"^{key}:\n((?:[ ]+- .*\n?)+)", yaml, re.M)
    return [x.strip().strip('"') for x in re.findall(r"- (.+)", m.group(1))] if m else []


def transcript_yaml(tpl_yaml, date, source, sid, url, note_link):
    """Transcript YAML; tpl_yaml is always the default template (a template rule changes the note only)."""
    lines = [f"created: {date}", "type: transcript", f"isPartOf: {yq(note_link)}"]
    if url:
        lines.append(f"{source}_url: {url}")
    lines += [f"{source}_id: {sid}", "tags:", "  - meet/transcript"]
    lines += [f"  - {t}" for t in template_list(tpl_yaml, "tags") if t != "meet"]
    for k in ("company", "database"):
        m = re.search(rf"^{k}:.*$", tpl_yaml, re.M)
        if m:
            lines.append(m.group(0))
    return "\n".join(lines)


def template_sections(tpl_body):
    """Required sections = the template's '## ' headings (placeholder headings excluded)."""
    return [h.strip() for h in re.findall(r"^(## .+)$", tpl_body, re.M) if "{{" not in h and "<%" not in h]


DESC_RE = re.compile(r"^description:[^\n]*$", re.M)


def check_note(text, expected_header, sections):
    errors = []
    head = text.split("\n---", 1)[0] if text.startswith("---") else ""
    if DESC_RE.search(expected_header):
        m = DESC_RE.search(head)
        desc = m.group(0)[len("description:"):].strip().strip('"').strip() if m else ""
        if not desc:
            errors.append("fill 'description:' in the YAML (see the instructions in the context file)")
        text = DESC_RE.sub("description:", text, count=1)
    if not text.startswith(expected_header):
        errors.append("YAML/H1 differ from the header in the context file; copy it verbatim")
    for s in sections:
        if not re.search(rf"^{re.escape(s)}\s*$", text, re.M):
            errors.append(f"missing section '{s}'")
    if "{{" in text or "<%" in text:
        errors.append("template placeholders left in the note")
    if len(text) - len(expected_header) < 400:
        errors.append("note body too short")
    return errors


# ---------- notes index ----------

GREP_EXCLUDES = ["--exclude-dir=.trash", "--exclude-dir=.git", "--exclude-dir=node_modules",
                 f"--exclude-dir={STATE_NAME}"]


def index_roots(cfg):
    """Folders scanned for existing notes: the notes folder and the transcripts folder
    (a folder inside another one is scanned once)."""
    roots = []
    for r in sorted({cfg["_notes"], resolve(cfg, cfg["transcripts_folder"])}, key=len):
        if os.path.isdir(r) and not any(r == x or r.startswith(x + os.sep) for x in roots):
            roots.append(r)
    return roots


def notes_index(cfg):
    """(source, id) -> list of (path, type) for every note in the index roots."""
    roots = index_roots(cfg)
    if not roots:
        return {}
    tr_dir = resolve(cfg, cfg["transcripts_folder"]) + os.sep
    names = "|".join(sources.NAMES)
    res = subprocess.run(["grep", "-rIH", "--include=*.md", *GREP_EXCLUDES, "-E", rf"^ *({names})_id: *[^ ]+", *roots],
                         capture_output=True, text=True)
    idx = {}
    for line in res.stdout.splitlines():
        path, _, rest = line.partition(":")
        m = re.match(rf"^ *({names})_id: *(\S+)", rest)
        if not m:
            continue
        is_tr = path.startswith(tr_dir) or "/transcripts/" in path or path.endswith("- transcript.md")
        entry = (path, "transcript" if is_tr else "meet")
        lst = idx.setdefault((m.group(1), m.group(2).strip('"')), [])
        if entry not in lst:
            lst.append(entry)
    return idx


def person_index(folder):
    """Person notes (type: person) under folder: name/alias (lower) and e-mail -> (name, path)."""
    res = subprocess.run(["grep", "-rlI", "--include=*.md", *GREP_EXCLUDES, "-E", "^type: *person", folder],
                         capture_output=True, text=True)
    idx = {"name": {}, "email": {}}
    for path in res.stdout.splitlines():
        base = os.path.basename(path)[:-3]
        hit = (base, path)
        idx["name"].setdefault(base.lower(), hit)
        y, _ = split_front_matter(read(path, 4000))
        m = re.search(r"^email: *(\S+@\S+)", y, re.M)
        if m:
            idx["email"].setdefault(m.group(1).lower(), hit)
        for al in re.findall(r'^\s+- "?([^"\n]+)"?$', y.split("aliases:")[1] if "aliases:" in y else "", re.M):
            idx["name"].setdefault(al.strip().lower(), hit)
    return idx


def link_target(raw):
    """'[[X]]', '[X](X.md)', '"[[X|y]]"' -> 'X'."""
    raw = raw.strip().strip('"').strip("'")
    m = re.match(r"^\[\[([^\]|#]+)", raw) or re.match(r"^\[[^\]]*\]\(([^)]+?)(?:\.md)?\)$", raw)
    return urllib.parse.unquote(os.path.basename(m.group(1))).strip() if m else raw


def yaml_list(y, key):
    m = re.search(rf"^{key}:(.*(?:\n[ ]+.*)*)", y, re.M)
    if not m:
        return []
    inline = m.group(1).strip()
    items = re.findall(r"^\s+- (.+)$", m.group(1), re.M) or ([inline] if inline else [])
    return [link_target(i) for i in items if i.strip()]


def team_index(folder):
    """Team notes (type: team) under folder: name/alias (lower) -> (team, path); and
    person note name -> set of team names (memberOf)."""
    res = subprocess.run(["grep", "-rlI", "--include=*.md", *GREP_EXCLUDES, "--exclude-dir=templates",
                          "-E", "^type: *(team|person) *$", folder], capture_output=True, text=True)
    teams, members = {}, {}
    for path in res.stdout.splitlines():
        y, _ = split_front_matter(read(path, 6000))
        base = os.path.basename(path)[:-3]
        if re.search(r"^type: *team *$", y, re.M):
            for n in [base] + yaml_list(y, "aliases"):
                teams.setdefault(n.lower(), (base, path))
        else:
            members[base] = set(yaml_list(y, "memberOf"))
    return {"teams": teams, "members": members}


def resolve_teams(title, people_names, idx):
    """Teams named in the title; else the one team shared by every participant (memberOf)."""
    low = title.lower()
    hits = [t for n, t in sorted(idx["teams"].items(), key=lambda kv: -len(kv[0]))
            if re.search(rf"(?<![\w]){re.escape(n)}(?![\w])", low)]
    if hits:
        return list(dict.fromkeys(hits))
    if not people_names or any(n not in idx["members"] for n in people_names):
        return []
    by_name = {base: (base, path) for base, path in idx["teams"].values()}
    common = set.intersection(*(idx["members"][n] for n in people_names)) & set(by_name)
    return [by_name[t] for t in sorted(common)] if len(common) == 1 else []


# ---------- setup ----------

def write_settings(path, data):
    """Atomic write; the file is created and kept with mode 600 (it holds API keys)."""
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def write_pointer(path):
    pp = pointer_path()
    os.makedirs(os.path.dirname(pp), exist_ok=True)
    with open(pp, "w", encoding="utf-8") as f:
        f.write(path + "\n")
    return pp


def protect(path):
    """chmod 600 where the OS supports it (no-op on Windows). The file holds the API keys."""
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return {"mode": oct(os.stat(path).st_mode & 0o777)[2:]}


def copy_example(example, dest):
    """Copy an asset into the notes folder unless the file exists. True when copied."""
    if os.path.exists(dest):
        return False
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(os.path.join(ASSETS, example), dest)
    return True


def key_message(cfg):
    """The chat message asking for the API key, or None when the source needs none or has it."""
    if not cfg["source"]:
        return None
    missing = [k for k in sources.get(cfg["source"]).KEYS if not cfg.get(k)]
    if not missing:
        return None
    tool = cfg["source"].capitalize()
    return (f"Edite a linha {missing[0]}, colocando a sua chave de API do {tool}, "
            f"no arquivo {cfg['_path']}")


def validate(cfg):
    """Check the settings against this machine; copy a missing template. Returns a report dict."""
    rep = {"problems": [], "copied": [], "missing": [k for k in ("my_name", "owner_email") if not cfg.get(k)]}
    tpl, ins = template_path(cfg), instructions_path(cfg)
    if copy_example("meet.example.md", tpl):  # the instructions example only fits the example template
        rep["copied"].append(tpl)
        if copy_example("meet.instructions.example.md", ins):
            rep["copied"].append(ins)
    sections = template_sections(split_front_matter(read(tpl))[1])
    rep["template"] = {"path": tpl, "sections": sections, "instructions": ins if os.path.exists(ins) else None}
    if not sections:
        rep["problems"].append(f"template has no '## ' headings: {tpl}")
    rep["template_rules"] = validate_rules(cfg, rep["problems"])
    if rep["copied"]:
        rep["edit"] = ("example template copied; edit its '## ' headings (note structure) and the "
                       "instructions file (writing rules) to taste")
    rep["transcripts_folder"] = resolve(cfg, cfg["transcripts_folder"])
    if cfg["link_style"] not in LINK_STYLES:
        rep["problems"].append(f"link_style must be one of {', '.join(LINK_STYLES)}")
    if cfg.get("people_notes_folder") and not os.path.isdir(resolve(cfg, cfg["people_notes_folder"])):
        rep["problems"].append(f"people_notes_folder not found: {resolve(cfg, cfg['people_notes_folder'])}")
    if cfg.get("timezone"):
        try:
            ZoneInfo(cfg["timezone"])
        except Exception:  # noqa: BLE001
            rep["problems"].append(f"unknown timezone: {cfg['timezone']} (use an IANA name, e.g. Europe/Lisbon)")
    if not isinstance(cfg.get("lookback_days"), int) or cfg["lookback_days"] < 1:
        rep["problems"].append("lookback_days must be an integer >= 1")
    if not cfg["source"]:
        rep["problems"].append("source not set: pass --source " + "|".join(sources.NAMES))
        return rep
    msg = key_message(cfg)
    if msg:
        rep["next_step"] = msg
        rep["problems"].append(f"{cfg['source']} API key empty in {cfg['_path']}")
        return rep
    ok, detail = sources.get(cfg["source"]).probe(cfg)
    rep["source_check"] = {"ok": ok, "detail": detail}
    if not ok:
        rep["problems"].append(f"source '{cfg['source']}' not answering: {detail}")
    return rep


def validate_rules(cfg, problems):
    """One line per template rule (no example copied: a rule points at a template the user owns)."""
    rules = cfg.get("template_rules")
    if rules in (None, ""):
        return []
    if not isinstance(rules, list):
        problems.append("template_rules must be a list")
        return []
    out = []
    for n, r in enumerate(rules, 1):
        if not isinstance(r, dict):
            problems.append(f"template rule {n} must be an object")
            continue
        unknown = sorted(set(r) - set(RULE_CONDITIONS) - {"template", "instructions"})
        if unknown:
            problems.append(f"template rule {n}: unknown keys {', '.join(unknown)}")
        if not any(r.get(c) for c in RULE_CONDITIONS):
            problems.append(f"template rule {n}: needs {' or '.join(RULE_CONDITIONS)}")
        if not r.get("template"):
            problems.append(f"template rule {n}: needs template")
            continue
        tpl = resolve(cfg, r["template"])
        line = {"rule": n, **{c: r[c] for c in RULE_CONDITIONS if r.get(c)}, "template": tpl}
        if not os.path.exists(tpl):
            problems.append(f"template rule {n}: template not found: {tpl}")
        else:
            line["sections"] = template_sections(split_front_matter(read(tpl))[1])
            if not line["sections"]:
                problems.append(f"template rule {n}: template has no '## ' headings: {tpl}")
        ins = instructions_path(cfg, r)
        if r.get("instructions") and not os.path.exists(ins):
            problems.append(f"template rule {n}: instructions not found: {ins}")
        line["instructions"] = ins if os.path.exists(ins) else None
        out.append(line)
    return out


def edit_rules(rules, args):
    """Apply --remove-rule / --rule-* to a copy of the rules. Returns (rules, problem or None)."""
    rules = [dict(r) if isinstance(r, dict) else r for r in rules or []]
    if args.remove_rule is not None:
        if not 1 <= args.remove_rule <= len(rules):
            return rules, f"--remove-rule {args.remove_rule}: there are {len(rules)} rules"
        rules.pop(args.remove_rule - 1)
    conds = {c: getattr(args, "rule_" + c) for c in RULE_CONDITIONS if getattr(args, "rule_" + c)}
    if args.rule_template is None:
        if conds or args.rule_instructions:
            return rules, "--rule-title-contains/--rule-folder/--rule-instructions need --rule-template"
        return rules, None
    if not conds:
        return rules, "--rule-template needs --rule-title-contains or --rule-folder"
    new = {**conds, "template": args.rule_template}
    if args.rule_instructions:
        new["instructions"] = args.rule_instructions
    same = [i for i, r in enumerate(rules) if isinstance(r, dict)
            and {c: r.get(c) for c in RULE_CONDITIONS if r.get(c)} == conds]
    if same:
        rules[same[0]] = new
    else:
        rules.append(new)
    return rules, None


FLAGS = {"transcripts_folder": str, "template": str, "instructions": str, "link_style": str,
         "people_notes_folder": str, "my_name": str, "owner_email": str, "lookback_days": int, "timezone": str}


def parse_setup_args(argv):
    p = argparse.ArgumentParser(prog="eis_meeting_sync.py setup")
    p.add_argument("--show", action="store_true", help="print the current settings and exit")
    p.add_argument("--notes-folder", dest="notes_folder", help="folder for the meeting notes (holds the settings)")
    p.add_argument("--no-pointer", action="store_true", help=f"don't write {pointer_path()}")
    p.add_argument("--source", choices=sources.NAMES)
    for key, typ in FLAGS.items():
        p.add_argument("--" + key.replace("_", "-"), dest=key, type=typ,
                       **({"choices": LINK_STYLES} if key == "link_style" else {}))
    p.add_argument("--rule-template", help="add a template rule: template for the meetings that match")
    p.add_argument("--rule-title-contains", dest="rule_title_contains", help="rule condition: text in the title")
    p.add_argument("--rule-folder", help="rule condition: folder of the meeting in the source tool")
    p.add_argument("--rule-instructions", help="rule: writing rules (default: next to the rule's template)")
    p.add_argument("--remove-rule", type=int, help="remove template rule N (1-based)")
    return p.parse_args(argv)


def emit(out):
    print(json.dumps(out, ensure_ascii=False, indent=1))


def setup(argv, settings_flag=None):
    args = parse_setup_args(argv)
    if args.notes_folder is not None:
        notes = os.path.abspath(os.path.expanduser(args.notes_folder))
        path, how = os.path.join(notes, SETTINGS_NAME), "--notes-folder"
        if not os.path.isdir(notes):
            emit({"ok": False, "problems": [f"notes folder not found: {notes} (create it or pick another)"]})
            return 1
    else:
        path, how = find_settings(settings_flag)
    exists = bool(path and os.path.exists(path))
    current = load_settings(path) if exists else {**DEFAULTS}
    found = [n for n in sources.NAMES if sources.get(n).available(current)]
    if args.show:
        emit({"settings": path, "found_by": how, "exists": exists, "pointer": pointer_path(),
              "settings_values": masked(current), "detected": found})
        return 0
    if not path:
        emit({"ok": False, "setup_required": True,
              "problems": ["no settings yet: pass --notes-folder <folder where the meeting notes go>"]})
        return 1
    if not os.path.isdir(os.path.dirname(path)):
        emit({"ok": False, "problems": [f"notes folder not found: {os.path.dirname(path)}"]})
        return 1
    if not exists:  # copied from the example right away; never overwritten
        shutil.copyfile(EXAMPLE_SETTINGS, path)
    os.chmod(path, 0o600)
    raw = json.loads(read(path))
    before = {**DEFAULTS, **raw}
    flags = {k: getattr(args, k) for k in FLAGS if getattr(args, k) is not None}
    rules, rule_problem = edit_rules(raw.get("template_rules", DEFAULTS["template_rules"]), args)
    if rule_problem:
        emit({"ok": False, "settings": path, "problems": [rule_problem]})
        return 1
    if rules != raw.get("template_rules", DEFAULTS["template_rules"]):
        flags["template_rules"] = rules
    # never switch silently: an explicit --source wins, then the configured one, then the only tool found
    choice = args.source or raw.get("source") or (found[0] if len(found) == 1 else "")
    new = {**DEFAULTS, **raw, **flags, "source": choice}
    write_settings(path, new)
    out = {"settings": path, "created": not exists, "detected": found, "source": choice or None,
           "changed": sorted(k for k in new if new[k] != before.get(k) and k not in sources.all_keys())}
    if not choice:
        out["needs_choice"] = found
    if not args.no_pointer:
        out["pointer"] = write_pointer(path)
    out["security"] = protect(path)
    out.update(validate(load_settings(path)))
    out["ok"] = not out["problems"]
    emit(out)
    return 0 if out["ok"] else 1


# ---------- sync ----------

def build_context(meeting, note_path, header, people, tpl_body, instructions, my_name):
    sid_key = f"{meeting['source']}_id"
    return "\n".join([
        f"# Contexto da reunião: {meeting['title']} ({meeting['date']})", "",
        f"note_path: {note_path}", f"source: {meeting['source']}", f"{sid_key}: {meeting['id']}", "",
        "## Cabeçalho exato (o arquivo da nota começa com isto, sem nenhuma alteração)",
        "<<<HEADER", header.rstrip("\n"), "HEADER>>>", "",
        "## Participantes (exceto o dono)", ", ".join(people) or "(nenhum identificado)", "",
        "## Notas manuais do usuário", meeting["manual_notes"] or "(nenhuma)", "",
        f"## Resumo gerado pela fonte ({meeting['source']})", meeting["source_summary"] or "(vazio)", "",
        "## Estrutura do corpo (template)", re.sub(r"^\s*# .*\n", "", tpl_body, count=1).strip(), "",
        "## Instruções de escrita", instructions.strip() or "(nenhuma; siga a estrutura do template)", "",
        "## Transcript", transcript_body(meeting["transcript"], my_name), "",
    ])


def precheck(cfg):
    require_ready(cfg)
    state = load_state(cfg)
    src, zone, style = sources.get(cfg["source"]), tz(cfg), cfg["link_style"]
    cache = state["cache"].setdefault(src.NAME, {})
    default_yaml = split_front_matter(read(template_path(cfg)))[0]  # transcripts always use it
    templates = {}

    def template_for(meeting):
        """(path, yaml, body, instructions) of the template the first matching rule picks, else the default."""
        rule = pick_rule(cfg, meeting)
        path = resolve(cfg, rule["template"]) if rule else template_path(cfg)
        ipath = instructions_path(cfg, rule)
        if (path, ipath) not in templates:
            y, b = split_front_matter(read(path))
            templates[(path, ipath)] = (path, y, b, read(ipath) if os.path.exists(ipath) else "")
        return templates[(path, ipath)]
    since = (datetime.now(zone) - timedelta(days=cfg["lookback_days"])).replace(hour=0, minute=0, second=0, microsecond=0)
    listed = src.list_recent(since, cfg, cache)
    idx, people_idx, team_idx = notes_index(cfg), None, None
    people_dir = resolve(cfg, cfg["people_notes_folder"]) if cfg.get("people_notes_folder") else None
    pending_dir, notes_dir = cfg["_pending"], cfg["_notes"]
    report = {"source": src.NAME, "settings": cfg["_path"], "transcripts_created": [], "pending": [],
              "ambiguous": [], "already_synced": 0, "check_command": f"python3 {SCRIPT} check <id>"}
    os.makedirs(pending_dir, exist_ok=True)
    synced = lambda sid: any(t == "meet" for _, t in idx.get((src.NAME, sid), []))  # noqa: E731

    for stub in listed:
        sid = stub.get("id")
        if sid and os.path.exists(os.path.join(pending_dir, f"{sid}.md")):
            continue  # already queued; listed below
        if sid and synced(sid):
            report["already_synced"] += 1
            continue
        m = src.fetch(stub, cfg, cache)
        if is_upcoming(m, datetime.now(zone)) or not m.get("recorded", True):
            continue  # retried once the meeting happens and gets content
        if m.get("ambiguous"):
            if stub["key"] not in state["reported_ambiguous"]:
                state["reported_ambiguous"].append(stub["key"])
                report["ambiguous"].append({"key": stub["key"], "id": m.get("id"), "reason": m["ambiguous"]})
            continue
        sid, title = m["id"], m["title"]
        files = idx.get((src.NAME, sid), [])
        if synced(sid):
            report["already_synced"] += 1
            continue
        if os.path.exists(os.path.join(pending_dir, f"{sid}.md")):
            continue

        if people_dir and people_idx is None:
            people_idx, team_idx = person_index(people_dir), team_index(people_dir)
        date = m["date"] = meeting_date(m, zone)
        base = sanitize(title)
        note_path = os.path.join(notes_dir, f"{base} - {date}.md")
        if os.path.exists(note_path):  # same name, different meeting
            base = f"{base} ({sid[:8]})"
            note_path = os.path.join(notes_dir, f"{base} - {date}.md")
        note_name = f"{base} - {date}"

        # transcript: deterministic, no LLM
        existing_tr = [p for p, t in files if t == "transcript"]
        if existing_tr:
            tr_path = existing_tr[0]
        else:
            tr_path = os.path.join(resolve(cfg, cfg["transcripts_folder"]), date[:7], f"{note_name} - transcript.md")
            note_link = make_link(note_name, note_path, os.path.dirname(tr_path), style)
            tr_yaml = transcript_yaml(default_yaml, date, src.NAME, sid, m["url"], note_link)
            body = transcript_body(m["transcript"], cfg["my_name"])
            write_new(tr_path, f"---\n{tr_yaml}\n---\n\n# {title} - {date} - transcript\n\n{body}\n")
            report["transcripts_created"].append(tr_path)
        tr_name = os.path.basename(tr_path)[:-3]

        people = resolve_people(m, cfg["my_name"], cfg["owner_email"], people_idx)
        teams = resolve_teams(title, [n for n, _ in people], team_idx) if team_idx else []
        link = lambda name, path: make_link(name, path, notes_dir, style)  # noqa: E731
        people_links = [link(n, p) for n, p in people]
        values = {"people": people_links, "created": date, "hasPart": yq(link(tr_name, tr_path)),
                  "owner": [link(n, p) for n, p in teams], f"{src.NAME}_id": sid}
        if m["url"]:
            values[f"{src.NAME}_url"] = m["url"]
        tpl, tpl_yaml, tpl_body, instructions = template_for(m)
        yaml = fill_yaml(tpl_yaml, values, append=("hasPart", f"{src.NAME}_id", f"{src.NAME}_url"))
        header = f"---\n{yaml}\n---\n\n# {title} - {date}\n"
        ctx = build_context(m, note_path, header, people_links, tpl_body, instructions, cfg["my_name"])
        with open(os.path.join(pending_dir, f"{sid}.json"), "w", encoding="utf-8") as f:
            json.dump({"id": sid, "source": src.NAME, "title": title, "date": date, "note_path": note_path,
                       "header": header, "transcript_path": tr_path, "template": tpl,
                       "sections": template_sections(tpl_body)},
                      f, ensure_ascii=False)
        with open(os.path.join(pending_dir, f"{sid}.md"), "w", encoding="utf-8") as f:
            f.write(ctx)

    save_state(cfg, state)
    report["pending"] = pending_list(cfg)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    if not report["pending"] and not report["ambiguous"]:
        print(json.dumps({"wakeAgent": False}))


def write_new(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "x", encoding="utf-8") as f:  # "x": never overwrite
        f.write(text)


def pending_list(cfg):
    out, d = [], cfg["_pending"]
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if fn.endswith(".json"):
            meta = json.loads(read(os.path.join(d, fn)))
            mid = meta.get("id") or meta.get("uuid")
            out.append({"id": mid, "title": meta["title"], "note_path": meta["note_path"],
                        "context_file": os.path.join(d, f"{mid}.md"), "note_exists": os.path.exists(meta["note_path"])})
    return out


def check(cfg, mid):
    meta_path = os.path.join(cfg["_pending"], f"{mid}.json")
    if not os.path.exists(meta_path):
        print(json.dumps({"ok": False, "errors": [f"{mid} is not pending"]}))
        return 1
    meta = json.loads(read(meta_path))
    if not os.path.exists(meta["note_path"]):
        print(json.dumps({"ok": False, "errors": [f"note not found: {meta['note_path']}"]}, ensure_ascii=False))
        return 1
    sections = meta.get("sections")
    if sections is None:  # queued before sections were stored: read the template now
        sections = template_sections(split_front_matter(read(meta.get("template") or template_path(cfg)))[1])
    errors = check_note(read(meta["note_path"]), meta["header"], sections)
    if not errors:
        os.remove(meta_path)
        os.remove(os.path.join(cfg["_pending"], f"{mid}.md"))
    print(json.dumps({"ok": not errors, "errors": errors, "note_path": meta["note_path"],
                      "transcript_path": meta["transcript_path"]}, ensure_ascii=False))
    return 0 if not errors else 1


def pop_settings_flag(argv):
    """Remove the global --settings PATH / --settings=PATH from argv; return (flag, rest)."""
    rest, flag, i = [], None, 0
    while i < len(argv):
        a = argv[i]
        if a == "--settings" and i + 1 < len(argv):
            flag, i = argv[i + 1], i + 2
            continue
        if a.startswith("--settings="):
            flag = a.split("=", 1)[1]
        else:
            rest.append(a)
        i += 1
    return flag, rest


def main(argv):
    flag, args = pop_settings_flag(argv[1:])
    cmd = args[0] if args else ""
    try:
        if cmd == "setup":
            return setup(args[1:], flag)
        if cmd not in ("precheck", "pending", "check") or (cmd == "check" and len(args) != 2):
            print(__doc__)
            return 2
        cfg = load_settings(find_settings(flag)[0])
        if cmd == "precheck":
            precheck(cfg)
        elif cmd == "pending":
            print(json.dumps(pending_list(cfg), ensure_ascii=False, indent=1))
        else:
            return check(cfg, args[1])
    except SetupRequired as e:
        print(json.dumps({"setup_required": True, "error": f"eis-meeting-sync is not set up: {e}",
                          "next_step": "run the eis-meeting-setup skill (or: python3 "
                                       f"{SETUP_SCRIPT} --notes-folder <folder for the meeting notes>)"},
                         ensure_ascii=False))
        return 1
    except Exception as e:  # report instead of failing silently
        print(json.dumps({"scan_error": f"{type(e).__name__}: {e}"}))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
