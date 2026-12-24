"""Granola source: public API (https://public-api.granola.ai/v1), key GRANOLA_API_KEY in the settings.

The stable id is the UUID in the note's web_url (notes.granola.ai/d/<uuid>), which is
what older vault notes store as granola_id. API note id -> UUID is cached so a tick
with nothing new makes one list call only.
"""
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import timezone

NAME = "granola"
KEYS = ("GRANOLA_API_KEY",)
API = "https://public-api.granola.ai/v1"


def api_key(cfg):
    return (cfg.get("GRANOLA_API_KEY") or os.environ.get("GRANOLA_API_KEY") or "").strip()


def available(cfg):
    return bool(api_key(cfg))


def probe(cfg):
    """(ok, detail): one GET on the API with the key."""
    if not api_key(cfg):
        return False, "GRANOLA_API_KEY is empty in the settings file"
    try:
        api_get(cfg, "/notes", {"page_size": 1})
    except urllib.error.HTTPError as e:
        return False, f"Granola API answered HTTP {e.code} (check GRANOLA_API_KEY)"
    except Exception as e:  # noqa: BLE001 - reported to the user as-is
        return False, f"Granola API unreachable: {e}"
    return True, f"Granola API ok ({API})"


def api_get(cfg, path, params=None):
    key = api_key(cfg)
    if not key:
        raise RuntimeError("GRANOLA_API_KEY not set")
    qs = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in (params or {}).items() if v is not None)
    req = urllib.request.Request(f"{API}{path}{'?' + qs if qs else ''}",
                                 headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def uuid_from_url(url):
    m = re.search(r"/d/([0-9a-f-]{36})", url or "")
    return m.group(1) if m else None


def list_recent(since, cfg, cache):
    out, cursor, owner = [], None, (cfg.get("owner_email") or "").lower()
    ids = cache.setdefault("uuid_by_note_id", {})
    since_iso = since.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    while True:
        page = api_get(cfg, "/notes", {"updated_after": since_iso, "page_size": 30, "cursor": cursor})
        for n in page.get("notes", []):
            if n.get("deleted_at"):
                continue
            if owner and (n.get("owner") or {}).get("email", "").lower() != owner:
                continue
            out.append({"key": n["id"], "id": ids.get(n["id"])})
        cursor = page.get("cursor")
        if not page.get("hasMore") or not cursor:
            return out


def get_note(cfg, note_id):
    try:
        return api_get(cfg, f"/notes/{note_id}", {"include": "transcript"})
    except urllib.error.HTTPError as e:
        if e.code != 413:
            raise
    note = api_get(cfg, f"/notes/{note_id}")
    items, cursor = [], None
    while True:
        page = api_get(cfg, f"/notes/{note_id}/transcript", {"page_size": 100, "cursor": cursor})
        items += page.get("transcript", [])
        cursor = page.get("cursor")
        if not page.get("hasMore") or not cursor:
            break
    note["transcript"] = items
    return note


def normalize(note):
    """Granola note (API JSON) -> normalized meeting."""
    uuid = uuid_from_url(note.get("web_url"))
    title = (note.get("title") or "").strip()
    cal = note.get("calendar_event") or {}
    transcript = []
    for it in note.get("transcript") or []:
        sp = it.get("speaker") or {}
        is_self = sp.get("attribution") == "me" or (
            sp.get("source") == "microphone" and sp.get("attribution") != "them" and not sp.get("diarization_label"))
        transcript.append({"speaker": None if is_self else (sp.get("name") or sp.get("diarization_label")),
                           "is_self": is_self, "text": it.get("text") or "",
                           "ts": it.get("start_time") or it.get("start_timestamp") or ""})
    m = {"id": uuid, "source": NAME, "title": title,
         "start": cal.get("scheduled_start_time") or "", "end": cal.get("scheduled_end_time") or "",
         "created_at": note.get("created_at") or "",
         "url": f"https://notes.granola.ai/d/{uuid}" if uuid else "",
         "folders": [f["name"] for f in note.get("folder_membership") or [] if f.get("name")],
         "participants": [{"name": (a.get("name") or "").strip(), "email": (a.get("email") or "").strip()}
                          for a in note.get("attendees") or []],
         "manual_notes": (note.get("private_notes_markdown") or "").strip(),
         "source_summary": (note.get("summary_markdown") or note.get("summary_text") or "").strip(),
         "transcript": transcript,
         "recorded": True}  # Granola notes are synced even without a transcript (legacy behaviour)
    if not title:
        m["ambiguous"] = "sem título"
    elif not uuid:
        m["ambiguous"] = "sem UUID no web_url"
    return m


def fetch(stub, cfg, cache):
    m = normalize(get_note(cfg, stub["key"]))
    if m["id"] and m["title"]:
        cache.setdefault("uuid_by_note_id", {})[stub["key"]] = m["id"]
    return m
