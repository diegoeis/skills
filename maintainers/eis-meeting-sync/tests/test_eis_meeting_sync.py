import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from unittest import mock
from zoneinfo import ZoneInfo

HERE = os.path.dirname(__file__)
# tests live in maintainers/eis-meeting-sync/tests; the set lives at <repo>/eis-meeting-sync
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(HERE))))
SKILLS = os.path.join(REPO, "eis-meeting-sync", "skills")
sys.path.insert(0, os.path.join(SKILLS, "eis-meeting-sync", "scripts"))
import eis_meeting_sync as g  # noqa: E402
import sources  # noqa: E402
from sources import anarlog, granola  # noqa: E402

SP = ZoneInfo("America/Sao_Paulo")


def fixture(name):
    return json.loads(g.read(os.path.join(HERE, "fixtures", name)))


TPL_YAML = """tags:
  - meet
  - work/acme
type: meet
description:
database: "[[meet.base]]"
people:
owner:
hasPart:
granola_id:
granola_url:
created: <% tp.date.now("YYYY-MM-DD") %>"""

TPL_BODY = """
# Reunião - <% tp.file.title %>

## Resumo
{{resumo}}

## Assuntos
### {{Nome do tópico}}
#### {{Perguntas}}

## Análise
{{x}}
"""


class Adapters(unittest.TestCase):
    def test_granola_normalizes_fixture(self):
        m = granola.normalize(fixture("granola_note.json"))
        self.assertEqual(m["id"], "0f1e2d3c-4b5a-4968-8778-695a4b3c2d1e")
        self.assertEqual((m["source"], m["title"], m["recorded"]), ("granola", "PM Sync - Roadmap", True))
        self.assertEqual(m["url"], "https://notes.granola.ai/d/0f1e2d3c-4b5a-4968-8778-695a4b3c2d1e")
        self.assertEqual(m["start"], "2026-10-29T15:00:00-03:00")
        self.assertEqual(m["participants"][1], {"name": "Ana", "email": "ana@example.com"})
        self.assertEqual((m["manual_notes"], m["source_summary"]), ("- ver prazo", "Resumo da fonte"))
        self.assertEqual([(t["speaker"], t["is_self"]) for t in m["transcript"]],
                         [(None, True), (None, True), ("Ana Lima", False), (None, False), ("Speaker B", False)])
        self.assertEqual(g.transcript_body(m["transcript"], "Eu Mesmo"),
                         "**Eu Mesmo:** Oi tudo bem?\n\n**Ana Lima:** Sim\n\n**Participante:** Ok\n\n**Speaker B:** Hm")
        self.assertNotIn("ambiguous", m)
        self.assertEqual(m["folders"], ["Produto"])
        self.assertEqual(granola.normalize({**fixture("granola_note.json"), "folder_membership": None})["folders"], [])

    def test_granola_ambiguous(self):
        n = fixture("granola_note.json")
        self.assertEqual(granola.normalize({**n, "web_url": None})["ambiguous"], "sem UUID no web_url")
        self.assertEqual(granola.normalize({**n, "title": " "})["ambiguous"], "sem título")

    def test_granola_fetch_caches_uuid(self):
        cache = {}
        with mock.patch.object(granola, "get_note", return_value=fixture("granola_note.json")):
            granola.fetch({"key": "not_abc", "id": None}, {"GRANOLA_API_KEY": "k"}, cache)
        self.assertEqual(cache, {"uuid_by_note_id": {"not_abc": "0f1e2d3c-4b5a-4968-8778-695a4b3c2d1e"}})

    def test_anarlog_normalizes_fixture(self):
        m = anarlog.normalize(fixture("anarlog_export.json"))
        self.assertEqual((m["id"], m["source"], m["recorded"], m["url"]),
                         ("5b0c7d1e-1111-4222-8333-944455556666", "anarlog", True, ""))
        self.assertEqual(m["source_summary"], "Resumo do Anarlog\n\nPassos")  # sort_order respected
        self.assertEqual(m["manual_notes"], "- revisar fluxo")
        self.assertEqual(m["participants"][1], {"name": "Ana Lima", "email": "ana@example.com"})
        self.assertEqual([(t["speaker"], t["is_self"], t["text"]) for t in m["transcript"]], [
            (None, True, "Oi, tudo bem?"), ("Ana Lima", False, "Sim."),
            ("Speaker 2", False, "Concordo. Eu também"), (None, False, "fim")])
        self.assertEqual(m["transcript"][0]["ts"], 1.0)
        self.assertEqual(m["folders"], ["Times/Design"])
        self.assertEqual(anarlog.normalize({**fixture("anarlog_export.json"), "folder_path": None})["folders"], [])

    def test_anarlog_welcome_is_not_recorded(self):
        m = anarlog.normalize(fixture("anarlog_welcome.json"))
        self.assertFalse(m["recorded"])
        self.assertEqual((m["title"], m["transcript"], m["source_summary"]), ("Welcome to Anarlog", [], ""))
        self.assertTrue(m["manual_notes"].startswith("Welcome"))

    def test_anarlog_list_recent_filters_by_window(self):
        page = {"data": [
            {"id": "old", "kind": "meeting", "status": "active", "updated_at": "2026-01-01T00:00:00Z", "started_at": ""},
            {"id": "new", "kind": "meeting", "status": "active", "updated_at": "2026-12-28T10:00:00Z", "started_at": ""},
            {"id": "future", "kind": "meeting", "status": "active", "updated_at": "2026-01-01T00:00:00Z",
             "started_at": "2027-01-05T10:00:00-03:00"},
            {"id": "gone", "kind": "meeting", "status": "deleted", "updated_at": "2026-12-28T10:00:00Z"}],
            "pagination": {"next_offset": None}}
        with mock.patch.object(anarlog, "run", return_value=page):
            out = anarlog.list_recent(datetime(2026, 12, 24, tzinfo=timezone.utc), {}, {})
        self.assertEqual([s["key"] for s in out], ["new", "future"])

    @unittest.skipUnless(os.environ.get("MEETING_SYNC_LIVE_ANARLOG") and anarlog.available({}),
                         "set MEETING_SYNC_LIVE_ANARLOG=1 to read the local Anarlog database (read-only)")
    def test_anarlog_live_welcome(self):
        page = anarlog.run({}, "--json", "meetings", "list", "--query", "Welcome to Anarlog", "--limit", "5")
        mid = page["data"][0]["id"]
        m = anarlog.fetch({"key": mid, "id": mid}, {}, {})
        self.assertEqual((m["id"], m["source"]), (mid, "anarlog"))
        self.assertFalse(m["recorded"])


class Helpers(unittest.TestCase):
    def test_sanitize(self):
        self.assertEqual(g.sanitize('A/B: "x" <y> | z?'), "A-B x y z")

    def test_meeting_date_and_upcoming(self):
        self.assertEqual(g.meeting_date({"start": "", "created_at": "2026-10-30T01:30:00Z"}, SP), "2026-10-29")
        self.assertEqual(g.meeting_date({"start": "2026-10-29T23:00:00-03:00", "created_at": "x"}, SP), "2026-10-29")
        now = datetime(2026, 11, 6, 12, 0, tzinfo=timezone.utc)
        self.assertTrue(g.is_upcoming({"start": "2026-11-06T13:00:00-03:00"}, now))
        self.assertFalse(g.is_upcoming({"start": "2026-11-06T08:00:00-03:00"}, now))
        self.assertFalse(g.is_upcoming({"start": ""}, now))

    def test_resolve_people(self):
        idx = {"name": {"ana lima": ("Ana Lima", "/v/p/Ana Lima.md"), "bruno costa": ("Bruno Costa", "/v/p/Bruno Costa.md")},
               "email": {"carla@example.com": ("Carla S", "/v/p/Carla S.md")}}
        m = {"participants": [{"name": "Eu Mesmo", "email": "me@example.com"}, {"name": "Ana", "email": "a@example.com"},
                              {"name": "Bruno", "email": "b@example.com"}, {"name": "", "email": "carla@example.com"},
                              {"name": "", "email": "nobody@example.com"}, {"name": "Davi", "email": "d@example.com"}],
             "transcript": [{"speaker": "Ana Lima"}]}
        self.assertEqual(g.resolve_people(m, "Eu Mesmo", "me@example.com", idx),
                         [("Ana Lima", "/v/p/Ana Lima.md"), ("Bruno Costa", "/v/p/Bruno Costa.md"),
                          ("Carla S", "/v/p/Carla S.md"), ("Davi", None)])
        # people resolution off: names only (longest speaker name), no e-mail-only entries
        self.assertEqual(g.resolve_people(m, "Eu Mesmo", "me@example.com"),
                         [("Ana Lima", None), ("Bruno", None), ("Davi", None)])

    def test_make_link(self):
        self.assertEqual(g.make_link("Ana Lima", "/v/p/Ana Lima.md", "/v", "wikilink"), "[[Ana Lima]]")
        self.assertEqual(g.make_link("Davi", None, "/v", "wikilink"), "[[Davi]]")
        self.assertEqual(g.make_link("Ana Lima", "/v/p/Ana Lima.md", "/v", "markdown"), "[Ana Lima](p/Ana%20Lima.md)")
        self.assertEqual(g.make_link("N", "/v/n/N.md", "/v/t/2026-12", "markdown"), "[N](../../n/N.md)")
        self.assertEqual(g.make_link("Davi", None, "/v", "markdown"), "Davi")

    def test_fill_yaml_keeps_order_and_appends_missing_source_key(self):
        y = g.fill_yaml(TPL_YAML, {"people": ["[[Ana]]"], "owner": [], "granola_id": "u", "granola_url": "https://x"},
                        append=("granola_id", "granola_url"))
        self.assertIn('people:\n  - "[[Ana]]"\nowner:\nhasPart:\ngranola_id: u\ngranola_url: https://x\ncreated:', y)
        y = g.fill_yaml(TPL_YAML, {"anarlog_id": "a1"}, append=("anarlog_id", "anarlog_url"))
        self.assertTrue(y.endswith("\nanarlog_id: a1"))
        self.assertIn("\ngranola_id:\ngranola_url:\n", y)

    def test_transcript_yaml(self):
        ty = g.transcript_yaml(TPL_YAML, "2026-10-29", "anarlog", "a1", "", "[[Reuniao - 2026-10-29]]")
        self.assertEqual(ty.split("\n")[:5], ["created: 2026-10-29", "type: transcript",
                                              'isPartOf: "[[Reuniao - 2026-10-29]]"', "anarlog_id: a1", "tags:"])
        self.assertIn("granola_url: https://x\ngranola_id: u",
                      g.transcript_yaml(TPL_YAML, "d", "granola", "u", "https://x", "n"))

    def test_sections_come_from_template(self):
        self.assertEqual(g.template_sections(TPL_BODY), ["## Resumo", "## Assuntos", "## Análise"])
        header = "---\na: 1\ndescription:\n---\n\n# T - 2026-10-29\n"
        secs = g.template_sections(TPL_BODY)
        body = "\n".join(s + "\n" + "texto " * 30 for s in secs)
        good = header.replace("description:", 'description: "Reunião sobre X."') + body
        self.assertEqual(g.check_note(good, header, secs), [])
        self.assertTrue(g.check_note(header + body, header, secs))  # empty description
        self.assertTrue(g.check_note(good.replace("## Assuntos", "## X"), header, secs))
        self.assertTrue(g.check_note(good.replace("a: 1", "a: 2"), header, secs))
        self.assertTrue(g.check_note(good + "{{x}}", header, secs))
        # a different template asks for different sections, with no code change
        self.assertEqual(g.check_note(good, header, ["## Resumo"]), [])
        self.assertIn("missing section '## Riscos'", g.check_note(good, header, secs + ["## Riscos"]))
        # template without description: no description required
        h2 = "---\na: 1\n---\n\n# T\n"
        self.assertEqual(g.check_note(h2 + body, h2, secs), [])


class TemplateRules(unittest.TestCase):
    CFG = {"_notes": "/v", "template": "templates/meet.md", "instructions": "", "template_rules": [
        {"title_contains": "Mentoria", "template": "templates/mentoring.md"},
        {"folder": "Clientes", "template": "templates/client.md", "instructions": "rules/client.md"},
        {"title_contains": "sync", "folder": "Times", "template": "templates/team.md"},
        {"template": "templates/never.md"}]}

    def pick(self, title, folders=()):
        r = g.pick_rule(self.CFG, {"title": title, "folders": list(folders)})
        return r and r["template"]

    def test_first_match_wins_and_conditions_combine(self):
        self.assertEqual(self.pick("Sessão de mentoria - Exemplo"), "templates/mentoring.md")  # case-insensitive
        self.assertEqual(self.pick("Mentoria com cliente", ["Clientes"]), "templates/mentoring.md")  # order
        self.assertEqual(self.pick("Kickoff", ["clientes/Norte"]), "templates/client.md")  # subfolder
        self.assertIsNone(self.pick("Kickoff", ["Clientes Antigos"]))  # not a parent folder
        self.assertEqual(self.pick("Sync semanal", ["Times/Design"]), "templates/team.md")  # both conditions
        self.assertIsNone(self.pick("Sync semanal", []))
        self.assertIsNone(self.pick("Planejamento"))  # no rule, and a rule without conditions never matches
        self.assertIsNone(g.pick_rule({**self.CFG, "template_rules": []}, {"title": "Mentoria"}))

    def test_instructions_of_a_rule(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = {**self.CFG, "_notes": d}
            mentoring, client = self.CFG["template_rules"][:2]
            default = os.path.join(d, "templates", "meet.instructions.md")
            self.assertEqual(g.instructions_path(cfg), default)
            self.assertEqual(g.instructions_path(cfg, mentoring), default)  # no own file: the default's
            own = os.path.join(d, "templates", "mentoring.instructions.md")
            os.makedirs(os.path.dirname(own))
            open(own, "w").close()
            self.assertEqual(g.instructions_path(cfg, mentoring), own)
            self.assertEqual(g.instructions_path(cfg, client), os.path.join(d, "rules", "client.md"))


def fake_source(meetings):
    mod = mock.MagicMock()
    mod.NAME = "granola"
    mod.KEYS = ()
    mod.list_recent.side_effect = lambda since, cfg, cache: [{"key": k, "id": cache.get(k)} for k in meetings]

    def fetch(stub, cfg, cache):
        cache[stub["key"]] = meetings[stub["key"]]["id"]
        mod.fetched.append(stub["key"])
        return json.loads(json.dumps(meetings[stub["key"]]))
    mod.fetched = []
    mod.fetch.side_effect = fetch
    return mod


def meeting(mid, title, start="2026-12-22T10:00:00-03:00", **kw):
    m = {"id": mid, "source": "granola", "title": title, "start": start, "end": "", "created_at": start,
         "url": f"https://notes.example/d/{mid}", "participants": [{"name": "Ana Lima", "email": "ana@example.com"}],
         "manual_notes": "", "source_summary": "sum", "recorded": True,
         "transcript": [{"speaker": "Ana Lima", "is_self": False, "text": "Olá", "ts": ""}]}
    m.update(kw)
    return m


class TempHome(unittest.TestCase):
    """Temporary HOME (pointer goes to the config folder under the temp HOME) and notes folder; no env leaks in."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.home = os.path.join(self.tmp, "home")
        self.notes = os.path.join(self.tmp, "vault")
        os.makedirs(self.home)
        os.makedirs(self.notes)
        self.env = mock.patch.dict(os.environ, {"HOME": self.home})
        self.env.start()
        for k in ("XDG_CONFIG_HOME", g.ENV_SETTINGS, "GRANOLA_API_KEY"):
            os.environ.pop(k, None)
        self.settings = os.path.join(self.notes, g.SETTINGS_NAME)

    def tearDown(self):
        self.env.stop()
        shutil.rmtree(self.tmp)

    def write_settings(self, **values):
        json.dump({**g.DEFAULTS, **values}, open(self.settings, "w"))
        return g.load_settings(self.settings)


class Precheck(TempHome):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.notes, "templates"))
        os.makedirs(os.path.join(self.notes, "people"))
        open(os.path.join(self.notes, "templates", "meet.md"), "w").write(f"---\n{TPL_YAML}\n---\n{TPL_BODY}")
        open(os.path.join(self.notes, "templates", "meet.instructions.md"), "w").write("- Resumo: curto.\n")
        open(os.path.join(self.notes, "people", "Ana Lima.md"), "w").write("---\ntype: person\nemail: ana@example.com\n---\n")
        # already synced by the old routine: must never be recreated
        open(os.path.join(self.notes, "Antiga - 2026-12-21.md"), "w").write("---\ntype: meet\ngranola_id: old-1\n---\n# Antiga\n")
        self.cfg = self.write_settings(source="granola", my_name="Eu", owner_email="me@example.com", timezone="America/Sao_Paulo",
                                       link_style="wikilink", people_notes_folder=".")
        self.state = os.path.join(self.notes, ".eis-meeting-sync")

    def run_precheck(self, meetings, cfg=None):
        src = fake_source(meetings)
        buf = io.StringIO()
        with mock.patch.object(sources, "get", return_value=src), contextlib.redirect_stdout(buf):
            g.precheck(cfg or self.cfg)
        lines = buf.getvalue().strip().split("\n")
        gate = json.loads(lines[-1]) if lines[-1].startswith("{\"wakeAgent\"") else None
        report = json.loads("\n".join(lines[:-1] if gate else lines))
        return report, gate, src

    def snapshot(self):
        out = {}
        for root, _, files in os.walk(self.tmp):
            for f in files:
                p = os.path.join(root, f)
                out[p] = hashlib.sha1(open(p, "rb").read()).hexdigest()
        return out

    def test_queue_idempotent_dedupe_and_never_overwrite_wikilinks(self):
        meetings = {"k-old": meeting("old-1", "Antiga"), "k-new": meeting("new-1", "Nova / Reunião"),
                    "k-up": meeting("up-1", "Futura", start="2999-01-01T10:00:00-03:00"),
                    "k-empty": meeting("e-1", "Vazia", recorded=False)}
        r1, gate1, _ = self.run_precheck(meetings)
        self.assertIsNone(gate1)
        self.assertEqual(r1["already_synced"], 1)
        self.assertEqual([p["id"] for p in r1["pending"]], ["new-1"])
        self.assertTrue(r1["pending"][0]["context_file"].startswith(os.path.join(self.state, "pending")))
        tr = os.path.join(self.notes, "transcripts", "2026-12", "Nova - Reunião - 2026-12-22 - transcript.md")
        self.assertEqual(r1["transcripts_created"], [tr])
        trt = g.read(tr)
        self.assertIn("granola_id: new-1", trt)
        self.assertIn('isPartOf: "[[Nova - Reunião - 2026-12-22]]"', trt)
        ctx = g.read(r1["pending"][0]["context_file"])
        self.assertIn("## Instruções de escrita\n- Resumo: curto.", ctx)
        self.assertIn('people:\n  - "[[Ana Lima]]"', ctx)
        self.assertIn('hasPart: "[[Nova - Reunião - 2026-12-22 - transcript]]"', ctx)
        self.assertIn("granola_id: new-1\ngranola_url: https://notes.example/d/new-1", ctx)

        before = self.snapshot()
        r2, _, src2 = self.run_precheck(meetings)  # second tick: nothing new, nothing rewritten
        self.assertEqual((r2["transcripts_created"], [p["id"] for p in r2["pending"]]), ([], ["new-1"]))
        self.assertNotIn("k-old", src2.fetched)  # cached id + note on disk: no fetch
        after = self.snapshot()
        for snap in (before, after):
            snap.pop(os.path.join(self.state, "state.json"))
        self.assertEqual(before, after)

        # agent writes the note, check dequeues it, next tick sees it as synced
        meta = json.loads(g.read(os.path.join(self.state, "pending", "new-1.json")))
        self.assertEqual(meta["sections"], ["## Resumo", "## Assuntos", "## Análise"])
        body = "\n".join(s + "\n" + "texto " * 30 for s in meta["sections"])
        open(meta["note_path"], "w").write(meta["header"].replace("description:", 'description: "Sobre X."') + body)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(g.check(self.cfg, "new-1"), 0)
        r3, gate3, _ = self.run_precheck(meetings)
        self.assertEqual((r3["already_synced"], r3["pending"], gate3), (2, [], {"wakeAgent": False}))

    def test_markdown_links_relative_and_people_off_by_default(self):
        cfg = self.write_settings(source="granola", my_name="Eu", timezone="America/Sao_Paulo")  # defaults
        self.assertEqual((cfg["link_style"], cfg["people_notes_folder"]), ("markdown", ""))
        r, _, _ = self.run_precheck({"k": meeting("n1", "Nova")}, cfg)
        tr = r["transcripts_created"][0]
        self.assertIn('isPartOf: "[Nova - 2026-12-22](../../Nova%20-%202026-12-22.md)"', g.read(tr))
        ctx = g.read(r["pending"][0]["context_file"])
        self.assertIn('hasPart: "[Nova - 2026-12-22 - transcript](transcripts/2026-12/'
                      'Nova%20-%202026-12-22%20-%20transcript.md)"', ctx)
        self.assertIn('people:\n  - "Ana Lima"', ctx)  # no person lookup: plain name
        self.assertNotIn("[[", ctx.split("HEADER>>>")[0].replace('"[[meet.base]]"', ""))  # template's own value kept

    def test_markdown_links_to_people_notes_when_configured(self):
        cfg = self.write_settings(source="granola", timezone="America/Sao_Paulo", people_notes_folder="people")
        r, _, _ = self.run_precheck({"k": meeting("n1", "Nova")}, cfg)
        ctx = g.read(r["pending"][0]["context_file"])
        self.assertIn('people:\n  - "[Ana Lima](people/Ana%20Lima.md)"', ctx)

    def test_transcripts_folder_outside_notes_folder_is_indexed(self):
        meet_dir = os.path.join(self.notes, "meetings")
        os.makedirs(meet_dir)
        json.dump({**g.DEFAULTS, "source": "granola", "transcripts_folder": "../tr", "template": "../templates/meet.md"},
                  open(os.path.join(meet_dir, g.SETTINGS_NAME), "w"))
        cfg = g.load_settings(os.path.join(meet_dir, g.SETTINGS_NAME))
        r, _, _ = self.run_precheck({"k": meeting("n1", "Nova")}, cfg)
        self.assertTrue(r["transcripts_created"][0].startswith(os.path.join(self.tmp, "vault", "tr", "2026-12")))
        self.assertEqual(r["pending"][0]["note_path"], os.path.join(meet_dir, "Nova - 2026-12-22.md"))
        self.assertTrue(os.path.isdir(os.path.join(meet_dir, ".eis-meeting-sync", "pending")))
        # the transcript exists but the note doesn't: still pending, transcript not rewritten
        shutil.rmtree(os.path.join(meet_dir, ".eis-meeting-sync"))
        r2, _, _ = self.run_precheck({"k": meeting("n1", "Nova")}, cfg)
        self.assertEqual((r2["transcripts_created"], len(r2["pending"])), ([], 1))

    def test_same_name_other_meeting_gets_suffix_and_existing_file_is_untouched(self):
        clash = os.path.join(self.notes, "Nova - 2026-12-22.md")
        open(clash, "w").write("mine")
        r, _, _ = self.run_precheck({"k": meeting("abcdef12-xx", "Nova")})
        self.assertTrue(r["pending"][0]["note_path"].endswith("Nova (abcdef12) - 2026-12-22.md"))
        self.assertEqual(g.read(clash), "mine")

    def test_template_rule_picks_the_note_template(self):
        tpl = os.path.join(self.notes, "templates")
        open(os.path.join(tpl, "mentoring.md"), "w").write(
            '---\ntags:\n  - meet/mentoring\ndatabase: "[[mentoring.base]]"\ntype: mentoring\npeople:\n'
            '  - "{{person-name}}"\ncreated: 2025-01-01\n---\n\n# {{person-name}} - Mentoria\n\n'
            '## Contexto\n{{x}}\n\n## Próximos passos\n{{y}}\n')
        # already synced with the rule's type: never recreated
        open(os.path.join(self.notes, "Mentoria antiga - 2026-12-20.md"), "w").write(
            "---\ntype: mentoring\ngranola_id: old-m\n---\n# Mentoria antiga\n")
        cfg = self.write_settings(**{**{k: self.cfg[k] for k in ("source", "my_name", "owner_email", "timezone",
                                                                 "link_style", "people_notes_folder")},
                                     "template_rules": [{"title_contains": "mentoria", "template": "templates/mentoring.md"}]})
        meetings = {"k1": meeting("m-1", "Sessão de Mentoria - Exemplo"), "k2": meeting("n-1", "Planejamento"),
                    "k3": meeting("old-m", "Mentoria antiga")}
        r, _, _ = self.run_precheck(meetings, cfg)
        self.assertEqual((r["already_synced"], sorted(p["id"] for p in r["pending"])), (1, ["m-1", "n-1"]))
        meta = {i: json.loads(g.read(os.path.join(self.state, "pending", f"{i}.json"))) for i in ("m-1", "n-1")}
        self.assertEqual(meta["m-1"]["sections"], ["## Contexto", "## Próximos passos"])
        self.assertEqual(meta["m-1"]["template"], os.path.join(tpl, "mentoring.md"))
        self.assertEqual(meta["n-1"]["sections"], ["## Resumo", "## Assuntos", "## Análise"])  # default template
        h = meta["m-1"]["header"]
        self.assertIn("type: mentoring", h)
        self.assertIn('database: "[[mentoring.base]]"', h)
        self.assertIn('people:\n  - "[[Ana Lima]]"\ncreated: 2026-12-22\n', h)
        # hasPart and the dedupe keys are appended when the rule's template lacks them
        self.assertTrue(h.split("\n---")[0].endswith(
            'hasPart: "[[Sessão de Mentoria - Exemplo - 2026-12-22 - transcript]]"\n'
            "granola_id: m-1\ngranola_url: https://notes.example/d/m-1"))
        self.assertNotIn("description:", h)
        ctx = g.read(os.path.join(self.state, "pending", "m-1.md"))
        self.assertIn("## Instruções de escrita\n- Resumo: curto.", ctx)  # no own instructions: the default's
        self.assertIn("## Contexto\n{{x}}", ctx)
        # the transcript is the same for every template: tags and database of the default template
        tr = g.read(r["transcripts_created"][0] if "Mentoria" in r["transcripts_created"][0] else r["transcripts_created"][1])
        self.assertIn("tags:\n  - meet/transcript\n  - work/acme\ndatabase: \"[[meet.base]]\"", tr)
        self.assertNotIn("mentoring", tr)
        self.assertIn('isPartOf: "[[Sessão de Mentoria - Exemplo - 2026-12-22]]"', tr)
        # check uses the rule's sections; an own instructions file is used when it exists
        body = "\n".join(s + "\n" + "texto " * 50 for s in meta["m-1"]["sections"])
        open(meta["m-1"]["note_path"], "w").write(h + body)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(g.check(cfg, "m-1"), 0)
        open(os.path.join(tpl, "mentoring.instructions.md"), "w").write("- Contexto: quem pediu ajuda.\n")
        r2, _, _ = self.run_precheck({"k4": meeting("m-2", "Mentoria 2")}, cfg)
        self.assertIn("m-2", [p["id"] for p in r2["pending"]])
        self.assertIn("## Instruções de escrita\n- Contexto: quem pediu ajuda.",
                      g.read(os.path.join(self.state, "pending", "m-2.md")))

    def test_template_rule_by_folder(self):
        open(os.path.join(self.notes, "templates", "client.md"), "w").write("---\ntype: client-meet\nhasPart:\n---\n# X\n\n## Pedido\n")
        cfg = self.write_settings(source="granola", timezone="America/Sao_Paulo",
                                  template_rules=[{"folder": "Clientes", "template": "templates/client.md"}])
        r, _, _ = self.run_precheck({"k": meeting("c-1", "Kickoff", folders=["Clientes/Norte"]),
                                     "j": meeting("c-2", "Kickoff 2", folders=[])}, cfg)
        meta = {p["id"]: json.loads(g.read(os.path.join(self.state, "pending", f"{p['id']}.json"))) for p in r["pending"]}
        self.assertEqual(meta["c-1"]["sections"], ["## Pedido"])
        self.assertIn("type: client-meet\nhasPart: ", meta["c-1"]["header"])
        self.assertIn("type: meet", meta["c-2"]["header"])

    def test_write_new_refuses_existing(self):
        p = os.path.join(self.tmp, "x.md")
        open(p, "w").write("a")
        with self.assertRaises(FileExistsError):
            g.write_new(p, "b")
        self.assertEqual(g.read(p), "a")

    def test_legacy_state_is_migrated(self):
        os.makedirs(self.state)
        json.dump({"uuid_by_note_id": {"n1": "u1"}, "reported_ambiguous": []}, open(os.path.join(self.state, "state.json"), "w"))
        self.assertEqual(g.load_state(self.cfg)["cache"], {"granola": {"uuid_by_note_id": {"n1": "u1"}}})


def run_main(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = g.main(["eis_meeting_sync.py", *argv])
    return rc, buf.getvalue()


class SettingsDiscovery(TempHome):
    def test_sync_without_settings_asks_for_setup(self):
        for cmd in (["precheck"], ["pending"], ["check", "x"]):
            rc, out = run_main(cmd)
            res = json.loads(out)
            self.assertEqual((rc, res["setup_required"]), (1, True))
            self.assertIn("eis-meeting-setup", res["next_step"])
        self.write_settings()  # file exists but no source chosen yet
        os.makedirs(os.path.dirname(g.pointer_path()))
        open(g.pointer_path(), "w").write(self.settings + "\n")
        rc, out = run_main(["precheck"])
        self.assertEqual((rc, json.loads(out)["setup_required"]), (1, True))

    def test_order_flag_env_pointer(self):
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        self.assertEqual(g.find_settings(), (None, None))
        os.makedirs(os.path.dirname(g.pointer_path()))
        open(g.pointer_path(), "w").write(self.settings + "\n")
        self.assertEqual(g.find_settings()[0], self.settings)
        os.environ[g.ENV_SETTINGS] = other  # a folder means <folder>/<settings name>
        self.assertEqual(g.find_settings()[0], os.path.join(other, g.SETTINGS_NAME))
        self.assertEqual(g.find_settings("/x/s.json")[0], "/x/s.json")
        self.assertEqual(g.pop_settings_flag(["--settings", "/a", "check", "1"]), ("/a", ["check", "1"]))
        self.assertEqual(g.pop_settings_flag(["pending", "--settings=/b"]), ("/b", ["pending"]))
        self.assertEqual(g.pointer_path(), os.path.join(self.home, ".config", "eis-meeting-sync", "settings-path"))

    def test_key_from_settings_env_fallback_and_masked(self):
        cfg = self.write_settings(source="granola")
        self.assertEqual(cfg["GRANOLA_API_KEY"], "")
        os.environ["GRANOLA_API_KEY"] = "from-env"
        self.assertEqual(g.load_settings(self.settings)["GRANOLA_API_KEY"], "from-env")
        cfg = self.write_settings(source="granola", GRANOLA_API_KEY="from-file")
        self.assertEqual(cfg["GRANOLA_API_KEY"], "from-file")  # the settings file wins
        self.assertEqual(g.masked(cfg)["GRANOLA_API_KEY"], "<set>")


def fake_sources(avail, probe=(True, "fake ok")):
    keys = {"granola": ("GRANOLA_API_KEY",), "anarlog": ()}
    return {n: mock.MagicMock(KEYS=keys[n], available=mock.MagicMock(return_value=avail[n]),
                              probe=mock.MagicMock(return_value=probe)) for n in sources.NAMES}


def run_setup(argv, avail, probe=(True, "fake ok"), flag=None):
    mods = fake_sources(avail, probe)
    buf = io.StringIO()
    with mock.patch.object(sources, "get", side_effect=lambda n: mods[n]), contextlib.redirect_stdout(buf):
        rc = g.setup(argv, flag)
    return rc, json.loads(buf.getvalue()), buf.getvalue()


class Setup(TempHome):
    ANAR = {"granola": False, "anarlog": True}
    BOTH = {"granola": True, "anarlog": True}

    def all_flags(self, **over):
        flags = {"--notes-folder": self.notes, "--source": "anarlog", "--transcripts-folder": "tr",
                 "--template": "tpl/meet.md", "--link-style": "wikilink", "--my-name": "Ana",
                 "--owner-email": "ana@example.com", "--lookback-days": "7", "--timezone": "Europe/Lisbon"}
        flags.update(over)
        return [x for kv in flags.items() for x in kv]

    def test_creates_settings_from_example_chmod_600_and_pointer(self):
        rc, out, _ = run_setup(["--notes-folder", self.notes], self.ANAR)
        self.assertEqual((rc, out["created"], out["settings"], out["source"]), (0, True, self.settings, "anarlog"))
        self.assertEqual(os.stat(self.settings).st_mode & 0o777, 0o600)
        self.assertEqual(list(json.loads(g.read(self.settings))), list(g.DEFAULTS))  # same keys as the example
        self.assertEqual(g.read(g.pointer_path()).strip(), self.settings)
        self.assertEqual(out["pointer"], g.pointer_path())
        self.assertNotIn("next_step", out)  # Anarlog needs no key
        self.assertEqual(out["security"], {"mode": "600"})

    def test_never_overwrites_settings(self):
        run_setup(["--notes-folder", self.notes, "--source", "anarlog"], self.ANAR)
        data = json.loads(g.read(self.settings))
        data["my_name"] = "Edited by hand"
        json.dump(data, open(self.settings, "w"))
        rc, out, _ = run_setup(["--notes-folder", self.notes, "--lookback-days", "9"], self.ANAR)
        cfg = json.loads(g.read(self.settings))
        self.assertEqual((out["created"], cfg["my_name"], cfg["lookback_days"], out["changed"]),
                         (False, "Edited by hand", 9, ["lookback_days"]))
        rc, out, _ = run_setup(["--transcripts-folder", "t2"], self.ANAR)  # found by the pointer
        self.assertEqual((rc, out["settings"], json.loads(g.read(self.settings))["transcripts_folder"]),
                         (0, self.settings, "t2"))

    def test_no_gitignore_written_in_git_repo(self):
        repo = os.path.join(self.tmp, "repo")
        notes = os.path.join(repo, "notes")
        os.makedirs(notes)
        subprocess.run(["git", "init", "-q", repo], check=True)
        rc, out, _ = run_setup(["--notes-folder", notes, "--source", "anarlog"], self.ANAR)
        self.assertEqual((rc, out["security"]), (0, {"mode": "600"}))
        for gi in (os.path.join(notes, ".gitignore"), os.path.join(repo, ".gitignore")):
            self.assertFalse(os.path.exists(gi), gi)

    def test_pointer_path_per_os(self):
        cases = [
            ("win32", {"APPDATA": os.path.join(self.tmp, "Roaming")},
             os.path.join(self.tmp, "Roaming", "eis-meeting-sync", "settings-path")),
            ("win32", {}, os.path.join(self.home, "AppData", "Roaming", "eis-meeting-sync", "settings-path")),
            ("darwin", {"XDG_CONFIG_HOME": os.path.join(self.tmp, "xdg")},
             os.path.join(self.tmp, "xdg", "eis-meeting-sync", "settings-path")),
            ("darwin", {}, os.path.join(self.home, ".config", "eis-meeting-sync", "settings-path")),
            ("linux", {"XDG_CONFIG_HOME": os.path.join(self.tmp, "xdg")},
             os.path.join(self.tmp, "xdg", "eis-meeting-sync", "settings-path")),
            ("linux", {}, os.path.join(self.home, ".config", "eis-meeting-sync", "settings-path")),
        ]
        for platform, env, want in cases:
            with self.subTest(platform=platform, env=env), mock.patch.object(g.sys, "platform", platform), \
                    mock.patch.dict(os.environ, {"HOME": self.home, "USERPROFILE": self.home, **env}):
                if "APPDATA" not in env:
                    os.environ.pop("APPDATA", None)
                if "XDG_CONFIG_HOME" not in env:
                    os.environ.pop("XDG_CONFIG_HOME", None)
                self.assertEqual(g.pointer_path(), want)
                # the pointer is found on that OS; env and --settings still win
                os.makedirs(os.path.dirname(want), exist_ok=True)
                with open(want, "w") as f:
                    f.write(self.settings + "\n")
                self.assertEqual(g.find_settings(), (self.settings, want))
                other = os.path.join(self.tmp, "other.json")
                with mock.patch.dict(os.environ, {g.ENV_SETTINGS: other}):
                    self.assertEqual(g.find_settings()[0], other)
                    self.assertEqual(g.find_settings(self.notes), (self.settings, "--settings"))
                os.remove(want)

    def test_anarlog_cli_per_os(self):
        fake = os.path.join(self.tmp, "anarlog-cli")
        open(fake, "w").close()
        with mock.patch.object(anarlog.shutil, "which", return_value=None):
            self.assertEqual(anarlog.cli_path({"anarlog_cli": fake}), fake)  # settings win on any OS
            for platform in ("win32", "linux"):
                with mock.patch.object(anarlog.sys, "platform", platform):
                    self.assertIsNone(anarlog.cli_path({"anarlog_cli": ""}))  # no known install path
        with mock.patch.object(anarlog.sys, "platform", "win32"), \
                mock.patch.object(anarlog.shutil, "which", side_effect=lambda n: fake if n == "anarlog-cli" else None):
            self.assertEqual(anarlog.cli_path({"anarlog_cli": ""}), fake)  # PATH

    def test_granola_key_message_and_key_never_printed(self):
        rc, out, _ = run_setup(["--notes-folder", self.notes, "--source", "granola"], {"granola": False, "anarlog": False})
        self.assertEqual(rc, 1)
        self.assertEqual(out["next_step"], "Edite a linha GRANOLA_API_KEY, colocando a sua chave de API do Granola, "
                                           f"no arquivo {self.settings}")
        data = json.loads(g.read(self.settings))
        data["GRANOLA_API_KEY"] = "secret-123"
        json.dump(data, open(self.settings, "w"))
        rc, out, raw = run_setup([], self.BOTH)
        self.assertEqual((rc, out["ok"], "next_step" in out), (0, True, False))
        self.assertNotIn("secret-123", raw)
        rc, out, raw = run_setup(["--show"], self.BOTH)
        self.assertEqual(out["settings_values"]["GRANOLA_API_KEY"], "<set>")
        self.assertNotIn("secret-123", raw)
        self.assertEqual(json.loads(g.read(self.settings))["GRANOLA_API_KEY"], "secret-123")  # setup keeps the key

    def test_source_choice(self):
        rc, out, _ = run_setup(["--notes-folder", self.notes], self.BOTH)
        self.assertEqual((rc, out["needs_choice"], out["source"]), (1, ["granola", "anarlog"], None))
        self.assertTrue(os.path.exists(self.settings))  # created as soon as the notes folder is known
        run_setup(["--source", "anarlog", "--my-name", "Eu"], self.BOTH)
        rc, out, _ = run_setup([], self.BOTH)  # already configured: no silent switch
        self.assertEqual((rc, out["source"]), (0, "anarlog"))
        run_setup(["--source", "granola"], self.BOTH)
        cfg = json.loads(g.read(self.settings))
        self.assertEqual((cfg["source"], cfg["my_name"]), ("granola", "Eu"))  # other keys kept

    def test_all_flags_and_example_templates(self):
        rc, out, _ = run_setup(self.all_flags(), self.ANAR)
        self.assertEqual((rc, out["ok"], out["problems"]), (0, True, []))
        cfg = json.loads(g.read(self.settings))
        self.assertEqual({k: cfg[k] for k in ("source", "transcripts_folder", "template", "link_style", "my_name",
                                              "owner_email", "lookback_days", "timezone")},
                         {"source": "anarlog", "transcripts_folder": "tr", "template": "tpl/meet.md",
                          "link_style": "wikilink", "my_name": "Ana", "owner_email": "ana@example.com",
                          "lookback_days": 7, "timezone": "Europe/Lisbon"})
        tpl, ins = os.path.join(self.notes, "tpl", "meet.md"), os.path.join(self.notes, "tpl", "meet.instructions.md")
        self.assertEqual(out["copied"], [tpl, ins])
        self.assertEqual(out["template"]["sections"], ["## Resumo", "## Assuntos", "## Ações"])
        self.assertEqual(g.read(tpl), g.read(os.path.join(g.ASSETS, "meet.example.md")))

    def test_never_overwrites_existing_template(self):
        tpl = os.path.join(self.notes, "templates", "meet.md")
        os.makedirs(os.path.dirname(tpl))
        open(tpl, "w").write("---\ntype: meet\n---\n# X\n\n## Mine\n")
        rc, out, _ = run_setup(["--notes-folder", self.notes, "--source", "anarlog"], self.ANAR)
        self.assertEqual((rc, out["copied"], out["template"]["sections"]), (0, [], ["## Mine"]))
        self.assertEqual(g.read(tpl), "---\ntype: meet\n---\n# X\n\n## Mine\n")
        self.assertFalse(os.path.exists(os.path.join(self.notes, "templates", "meet.instructions.md")))

    def test_reports_problems(self):
        rc, out, _ = run_setup(self.all_flags(**{"--timezone": "Mars/Base", "--people-notes-folder": "nope"}),
                               self.ANAR, probe=(False, "anarlog-cli not found"))
        self.assertEqual((rc, out["ok"]), (1, False))
        joined = " | ".join(out["problems"])
        for frag in ("unknown timezone", "people_notes_folder not found", "not answering: anarlog-cli not found"):
            self.assertIn(frag, joined)
        self.assertTrue(os.path.exists(self.settings))  # answers are kept so the user only fixes what failed

    def test_missing_notes_folder_or_no_settings(self):
        rc, out, _ = run_setup(["--notes-folder", os.path.join(self.tmp, "nope")], self.ANAR)
        self.assertEqual(rc, 1)
        self.assertIn("notes folder not found", out["problems"][0])
        self.assertFalse(os.path.exists(g.pointer_path()))
        rc, out, _ = run_setup(["--source", "anarlog"], self.ANAR)
        self.assertEqual((rc, out["setup_required"]), (1, True))

    def test_show_writes_nothing(self):
        rc, out, _ = run_setup(["--show"], self.ANAR)
        self.assertEqual((rc, out["exists"], out["settings_values"]["template"], out["detected"]),
                         (0, False, "templates/meet.md", ["anarlog"]))
        self.assertFalse(os.path.exists(g.pointer_path()))

    def test_no_pointer(self):
        run_setup(["--notes-folder", self.notes, "--source", "anarlog", "--no-pointer"], self.ANAR)
        self.assertTrue(os.path.exists(self.settings))
        self.assertFalse(os.path.exists(g.pointer_path()))

    def test_template_rules_add_replace_remove_and_validate(self):
        run_setup(["--notes-folder", self.notes, "--source", "anarlog"], self.ANAR)
        tpl = os.path.join(self.notes, "templates")
        open(os.path.join(tpl, "mentoring.md"), "w").write("---\ntype: mentoring\n---\n# M\n\n## Contexto\n")
        rc, out, _ = run_setup(["--rule-title-contains", "Mentoria", "--rule-template", "templates/mentoring.md"], self.ANAR)
        self.assertEqual((rc, out["changed"]), (0, ["template_rules"]))
        self.assertEqual(out["template_rules"], [{"rule": 1, "title_contains": "Mentoria",
                                                  "template": os.path.join(tpl, "mentoring.md"),
                                                  "sections": ["## Contexto"],
                                                  "instructions": os.path.join(tpl, "meet.instructions.md")}])
        # same conditions: replaced in place; new conditions: appended; nothing else touched
        run_setup(["--rule-title-contains", "Mentoria", "--rule-template", "templates/mentoring.md",
                   "--rule-instructions", "templates/meet.instructions.md"], self.ANAR)
        rc, out, _ = run_setup(["--rule-folder", "Clientes", "--rule-template", "templates/missing.md"], self.ANAR)
        rules = json.loads(g.read(self.settings))["template_rules"]
        self.assertEqual(rules, [{"title_contains": "Mentoria", "template": "templates/mentoring.md",
                                  "instructions": "templates/meet.instructions.md"},
                                 {"folder": "Clientes", "template": "templates/missing.md"}])
        self.assertEqual(rc, 1)
        self.assertIn(f"template rule 2: template not found: {os.path.join(tpl, 'missing.md')}", out["problems"])
        self.assertFalse(os.path.exists(os.path.join(tpl, "missing.md")))  # no example copied for a rule
        rc, out, _ = run_setup(["--remove-rule", "2"], self.ANAR)
        self.assertEqual((rc, len(json.loads(g.read(self.settings))["template_rules"])), (0, 1))
        rc, out, _ = run_setup(["--show"], self.ANAR)
        self.assertEqual(out["settings_values"]["template_rules"][0]["title_contains"], "Mentoria")
        for argv, frag in ((["--remove-rule", "5"], "there are 1 rules"),
                           (["--rule-template", "templates/mentoring.md"], "needs --rule-title-contains"),
                           (["--rule-folder", "X"], "need --rule-template")):
            rc, out, _ = run_setup(argv, self.ANAR)
            self.assertEqual(rc, 1)
            self.assertIn(frag, out["problems"][0])
        self.assertEqual(len(json.loads(g.read(self.settings))["template_rules"]), 1)  # bad flags write nothing
        # rules edited by hand are validated too
        data = json.loads(g.read(self.settings))
        data["template_rules"] = [{"template": "templates/mentoring.md"}, {"title_contains": "x", "tpl": "y"}]
        json.dump(data, open(self.settings, "w"))
        rc, out, _ = run_setup([], self.ANAR)
        joined = " | ".join(out["problems"])
        for frag in ("rule 1: needs title_contains or folder", "rule 2: unknown keys tpl", "rule 2: needs template"):
            self.assertIn(frag, joined)

    def test_bad_flags_rejected(self):
        for argv in (["--source", "zoom"], ["--link-style", "html"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                run_setup(argv, self.ANAR)


class SetupSkillScript(TempHome):
    """The eis-meeting-setup wrapper, run as a subprocess, also through a symlinked skills hub."""

    def test_wrapper_runs_core_setup_and_prints_key_message(self):
        hub = os.path.join(self.tmp, "hub")
        os.makedirs(hub)
        os.symlink(os.path.join(SKILLS, "eis-meeting-setup"), os.path.join(hub, "eis-meeting-setup"))
        env = {k: v for k, v in os.environ.items() if k != "GRANOLA_API_KEY"}
        res = subprocess.run([sys.executable, os.path.join(hub, "eis-meeting-setup", "scripts", "setup.py"),
                              "--notes-folder", self.notes, "--source", "granola"],
                             capture_output=True, text=True, env=env)
        out = json.loads(res.stdout)
        self.assertEqual(res.returncode, 1)
        self.assertTrue(out["created"])
        self.assertEqual(out["next_step"], "Edite a linha GRANOLA_API_KEY, colocando a sua chave de API do Granola, "
                                           f"no arquivo {self.settings}")
        self.assertEqual(g.read(os.path.join(self.home, ".config", "eis-meeting-sync", "settings-path")).strip(),
                         self.settings)


class AgentAgnostic(unittest.TestCase):
    def test_no_hermes_paths_in_skills(self):
        for root, _, files in os.walk(SKILLS):
            for f in files:
                if f.endswith((".py", ".md", ".json")):
                    text = g.read(os.path.join(root, f))
                    self.assertNotIn(".hermes", text, os.path.join(root, f))

    def test_skill_front_matter(self):
        for name in ("eis-meeting-sync", "eis-meeting-setup"):
            text = g.read(os.path.join(SKILLS, name, "SKILL.md"))
            y, _ = g.split_front_matter(text)
            self.assertIn(f"name: {name}\n", y + "\n")
            self.assertRegex(y, r"(?m)^description: .{20,}")


if __name__ == "__main__":
    unittest.main()
