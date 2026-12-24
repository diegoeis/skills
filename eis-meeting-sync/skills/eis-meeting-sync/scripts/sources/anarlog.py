"""Anarlog source: the local CLI (`anarlog-cli`, reads the app's local database read-only).

  anarlog-cli --json meetings list --limit 200 --offset N   -> {"data": [...], "pagination": {...}}
  anarlog-cli meetings export <id> --format json            -> full meeting (note, summaries,
                                                               participants, transcripts)

The stable id is the Anarlog meeting id. Calendar events show up as meetings before they
happen and stay empty when nobody recorded them: those are `recorded: False` until a
transcript or a summary exists.

Speaker resolution (from the export's word list), first match wins:
  1. a speaker hint on the word that carries a human_id -> that person's name
     (is_self when the person is marked is_self)
  2. a speaker-index hint or an integer `speaker` on the word -> "Speaker N"
  3. a string `speaker` on the word -> that string
  4. channel 0 (the local microphone) -> the user; any other channel -> unknown
Checked against fixtures only: confirm on the first real recording.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

NAME = "anarlog"
KEYS = ()  # local CLI, no API key
APP_CLI = {"darwin": "/Applications/Anarlog.app/Contents/MacOS/anarlog-cli"}  # known install paths per OS


def cli_path(cfg):
    """`anarlog_cli` from the settings, then the app's install path on this OS, then PATH
    (`shutil.which` adds .exe on Windows). No install path is known for Windows or Linux yet:
    set `anarlog_cli` there when the CLI is not on PATH."""
    for p in (cfg.get("anarlog_cli"), APP_CLI.get(sys.platform), shutil.which("anarlog-cli"), shutil.which("anarlog")):
        if p and os.path.exists(os.path.expanduser(p)):
            return os.path.expanduser(p)
    return None


def available(cfg):
    return cli_path(cfg) is not None


def probe(cfg):
    """(ok, detail): the CLI answers `doctor` and the app database is ready."""
    try:
        data = run(cfg, "--json", "doctor").get("data") or {}
    except Exception as e:  # noqa: BLE001 - reported to the user as-is
        return False, str(e)
    db = data.get("database") or {}
    if data.get("ready"):
        return True, f"anarlog-cli {data.get('cli_version', '?')}, database {db.get('path', '?')}"
    return False, f"anarlog-cli doctor: not ready ({db.get('error') or 'open the Anarlog app once'})"


def run(cfg, *args):
    cli = cli_path(cfg)
    if not cli:
        raise RuntimeError("anarlog-cli not found")
    res = subprocess.run([cli, *args], capture_output=True, text=True, timeout=120)
    if res.returncode != 0:
        err = res.stderr.strip() or res.stdout.strip()  # the CLI prints its JSON error on stdout
        try:
            err = json.loads(err)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        raise RuntimeError(f"anarlog-cli {' '.join(args[:3])} failed: {err[:300]}")
    return json.loads(res.stdout)


def parse_ts(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def list_recent(since, cfg, cache):
    out, offset = [], 0
    while True:
        page = run(cfg, "--json", "meetings", "list", "--limit", "200", "--offset", str(offset))
        for m in page.get("data") or []:
            if m.get("status") not in (None, "", "active") or m.get("kind") not in (None, "", "meeting"):
                continue
            stamps = [t for t in (parse_ts(m.get("updated_at")), parse_ts(m.get("started_at"))) if t]
            if stamps and max(stamps) >= since:
                out.append({"key": m["id"], "id": m["id"]})
        nxt = (page.get("pagination") or {}).get("next_offset")
        if nxt is None or not page.get("data"):
            return out
        offset = nxt


def _value(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except ValueError:
            return v
    return v


def _join(words):
    text = ""
    for w in words:
        t = w.get("text") or ""
        text += t if t[:1].isspace() or not text else " " + t
    return re.sub(r"\s+", " ", text).strip()


def transcript(export):
    """Export JSON -> [{"speaker", "is_self", "text", "ts"}], one item per speaker turn."""
    people = {}
    for p in export.get("participants") or []:
        if p.get("human_id"):
            people[p["human_id"]] = (p.get("display_name") or p.get("name") or "", bool(p.get("is_self")))
    sources = [export] + list(export.get("transcripts") or [])
    for src in sources:
        for s in src.get("speakers") or []:
            if s.get("human_id"):
                people[s["human_id"]] = (s.get("name") or s.get("display_name") or "", bool(s.get("is_self")))

    turns = []
    for tr in export.get("transcripts") or []:
        hints = {}
        for h in tr.get("speaker_hints") or []:
            hints.setdefault(h.get("word_id"), []).append(h)
        for w in sorted(tr.get("words") or [], key=lambda w: w.get("start_ms") or 0):
            who, is_self = None, False
            for h in hints.get(w.get("id"), []):
                v = _value(h.get("value"))
                v = v if isinstance(v, dict) else {}
                if v.get("human_id") in people:
                    who, is_self = people[v["human_id"]]
                    break
                if who is None and isinstance(v.get("speaker_index"), int):
                    who = f"Speaker {v['speaker_index'] + 1}"
            if who is None:
                sp = w.get("speaker")
                if isinstance(sp, int):
                    who = f"Speaker {sp + 1}"
                elif isinstance(sp, str) and sp.strip():
                    who = sp.strip()
                elif w.get("channel") == 0:
                    is_self = True
            key = (None, True) if is_self else (who, False)
            if turns and turns[-1][0] == key:
                turns[-1][1].append(w)
            else:
                turns.append((key, [w]))
    return [{"speaker": None if is_self else who, "is_self": is_self, "text": _join(ws),
             "ts": (ws[0].get("start_ms") or 0) / 1000} for (who, is_self), ws in turns if _join(ws)]


def normalize(export):
    """Anarlog export JSON -> normalized meeting."""
    note = export.get("note") or {}
    summaries = sorted(export.get("summaries") or [], key=lambda d: d.get("sort_order") or 0)
    summary = "\n\n".join((d.get("markdown") or "").strip() for d in summaries if (d.get("markdown") or "").strip())
    tr = transcript(export)
    title = (export.get("title") or "").strip()
    m = {"id": export.get("id"), "source": NAME, "title": title,
         "start": export.get("started_at") or "", "end": export.get("ended_at") or "",
         "created_at": export.get("created_at") or "", "url": "",
         "folders": [export["folder_path"]] if export.get("folder_path") else [],
         "participants": [{"name": (p.get("display_name") or p.get("name") or "").strip(),
                           "email": (p.get("email") or "").strip()}
                          for p in export.get("participants") or [] if not p.get("is_self")],
         "manual_notes": (note.get("markdown") or "").strip(),
         "source_summary": summary,
         "transcript": tr,
         "recorded": bool(tr or summary)}
    if not title:
        m["ambiguous"] = "sem título"
    return m


def fetch(stub, cfg, cache):
    return normalize(run(cfg, "meetings", "export", stub["key"], "--format", "json"))
