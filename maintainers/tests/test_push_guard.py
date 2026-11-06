"""Tests for the pre-push guard and maintainers/scripts/check-sensitive.sh.

Each test builds a throwaway repo with a local bare remote, copies the hook and
scripts into it, runs maintainers/scripts/setup.sh and pushes synthetic fixtures.
Sensitive-looking fixtures are assembled at runtime so this file stays clean.

Run: python3 -m unittest discover -s maintainers/tests
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
AT = "@"

# Synthetic values, built so the literal never appears in this file.
FAKE_EMAIL = "fulano" + AT + "acme-fake.test"
FAKE_CPF = ".".join(["529", "982", "247"]) + "-" + "25"  # valid check digits, not a real person
FAKE_CPF_DIGITS = "529982247" + "25"
FAKE_CNPJ = "11.222.333/0001" + "-81"
FAKE_PHONE = "(11) 9" + "8765-4321"
FAKE_HOME = "/" + "Users" + "/" + "someone/notes/file.md"
FAKE_GH_TOKEN = "ghp" + "_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
FAKE_PASSWORD_LINE = "pass" + "word = " + '"' + "S3cr3tValue99" + '"'
FAKE_PRIVATE_KEY = "-----" + "BEGIN RSA PRIVATE KEY" + "-----"
DENY_TERM = "Acme Fakecorp"
DENY_TERM_ACCENT = "Fábrica Imaginária"
DENY_AUTHOR = "Jane Fakeauthor"


class GuardRepo:
    def __init__(self, base: Path, denylist_terms: list[str] | None, gitleaks: bool):
        self.base = base
        self.work = base / "work"
        self.remote = base / "remote.git"
        self.denylist = base / "denylist.txt"
        self.env = dict(os.environ)
        self.env.update(
            HOME=str(base / "home"),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test" + AT + "example.com",
            GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test" + AT + "example.com",
            EIS_SKILLS_DENYLIST=str(self.denylist),
        )
        if not gitleaks:
            self.env["EIS_SKILLS_NO_GITLEAKS"] = "1"
        (base / "home").mkdir()
        if denylist_terms is not None:
            self.denylist.write_text("# test denylist\n" + "\n".join(denylist_terms) + "\n")

        self.run("git", "init", "-q", "--bare", "-b", "main", str(self.remote), cwd=base)
        self.run("git", "init", "-q", "-b", "main", str(self.work), cwd=base)
        shutil.copytree(REPO / "maintainers/hooks", self.work / "maintainers/hooks")
        shutil.copytree(REPO / "maintainers/scripts", self.work / "maintainers/scripts",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(REPO / ".gitignore", self.work / ".gitignore")
        self.run("bash", "maintainers/scripts/setup.sh")
        self.run("git", "remote", "add", "origin", str(self.remote))
        self.commit({"README.md": "# test repo\n"}, "init")

    def run(self, *cmd: str, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
        result = subprocess.run(cmd, cwd=cwd or self.work, env=self.env, capture_output=True, text=True)
        if check and result.returncode != 0:
            raise AssertionError(f"{cmd} failed:\n{result.stdout}\n{result.stderr}")
        return result

    def commit(self, files: dict[str, str | None], message: str) -> None:
        for rel, content in files.items():
            path = self.work / rel
            if content is None:
                self.run("git", "rm", "-q", rel)
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
            self.run("git", "add", "-f", rel)
        self.run("git", "commit", "-q", "-m", message)

    def push(self, *extra: str) -> subprocess.CompletedProcess:
        return self.run("git", "push", "-u", "origin", "HEAD:main", *extra, check=False)

    def check(self, *args: str) -> subprocess.CompletedProcess:
        return self.run("bash", "maintainers/scripts/check-sensitive.sh", *args, check=False)


class PushGuardTest(unittest.TestCase):
    gitleaks = False

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="push-guard-")
        self.repo = GuardRepo(Path(self._tmp.name), [DENY_TERM, DENY_TERM_ACCENT, DENY_AUTHOR], gitleaks=self.gitleaks)

    def tearDown(self):
        self._tmp.cleanup()

    def assertBlocked(self, result, rule: str, path: str):
        self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"[{rule}", result.stderr)
        self.assertIn(path, result.stderr)
        self.assertIn("push BLOCKED", result.stderr)
        self.assertIn("--no-verify", result.stderr)

    # ---- pass cases
    def test_clean_push_passes(self):
        self.repo.commit({
            "skills/demo/SKILL.md": "---\nname: demo\ndescription: Demo.\nauthor: " + DENY_AUTHOR + "\n---\n# Demo\n"
                                    "Write to ~/notes or /Users/<you>/notes. Example: user" + AT + "example.com, format xxx" + AT + "xxx.xxx\n"
                                    "Set token: <your-token> and password = ${PASSWORD}.\n",
        }, "clean")
        result = self.repo.push()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("check-sensitive: clean", result.stdout + result.stderr)

    def test_author_fields_allowed_but_name_elsewhere_blocked(self):
        self.repo.commit({
            "plugins/p/.claude-plugin/plugin.json": '{\n  "name": "p",\n  "author": { "name": "' + DENY_AUTHOR + '" }\n}\n',
            ".claude-plugin/marketplace.json": '{\n  "owner": {\n    "name": "' + DENY_AUTHOR + '"\n  }\n}\n',
        }, "manifests")
        self.assertEqual(self.repo.push().returncode, 0)
        self.repo.commit({"README.md": "Made by " + DENY_AUTHOR + ".\n"}, "prose")
        self.assertBlocked(self.repo.push(), "denylist", "README.md:1")

    def test_second_push_only_checks_new_commits(self):
        self.assertEqual(self.repo.push().returncode, 0)
        self.repo.commit({"notes.md": "plain text\n"}, "more")
        result = self.repo.push()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 commit(s)", result.stdout + result.stderr)

    def test_missing_denylist_warns_but_passes(self):
        self.repo.denylist.unlink()
        self.repo.commit({"notes.md": "Acme Fakecorp is fine without a denylist\n"}, "x")
        result = self.repo.push()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("denylist not found", result.stderr)

    # ---- block cases
    def test_private_path_blocks(self):
        self.repo.commit({"private/notes.md": "secret plans\n"}, "private")
        self.assertBlocked(self.repo.push(), "private-path", "private/notes.md")

    def test_email_blocks_with_line(self):
        self.repo.commit({"prompts/a.md": "line one\ncontact " + FAKE_EMAIL + "\n"}, "email")
        self.assertBlocked(self.repo.push(), "email", "prompts/a.md:2")

    def test_cpf_cnpj_phone_block(self):
        self.repo.commit({"prompts/b.md": f"cpf {FAKE_CPF}\nraw {FAKE_CPF_DIGITS}\ncnpj {FAKE_CNPJ}\ncall {FAKE_PHONE}\n"}, "ids")
        result = self.repo.push()
        self.assertBlocked(result, "cpf", "prompts/b.md:1")
        self.assertIn("prompts/b.md:2: [cpf]", result.stderr)
        self.assertIn("prompts/b.md:3: [cnpj]", result.stderr)
        self.assertIn("prompts/b.md:4: [phone]", result.stderr)

    def test_home_path_blocks(self):
        self.repo.commit({"skills/x/SKILL.md": "read " + FAKE_HOME + "\n"}, "path")
        self.assertBlocked(self.repo.push(), "home-path", "skills/x/SKILL.md:1")

    def test_secret_regex_blocks(self):
        self.repo.commit({"cfg.txt": FAKE_GH_TOKEN + "\n" + FAKE_PASSWORD_LINE + "\n" + FAKE_PRIVATE_KEY + "\n"}, "secrets")
        result = self.repo.push()
        self.assertBlocked(result, "secret:", "cfg.txt")
        for rule in ("cfg.txt:1: [secret:github-token]", "cfg.txt:2: [secret:assignment]", "cfg.txt:3: [secret:private-key]"):
            self.assertIn(rule, result.stderr)
        self.assertNotIn("S3cr3tValue99", result.stderr)  # values are masked

    def test_denylist_term_blocks_accent_and_case_insensitive(self):
        self.repo.commit({"prompts/c.md": "Built for ACME Fakecorp.\nand fabrica imaginaria too\nnot Acme Fakecorporation\n"}, "deny")
        result = self.repo.push()
        self.assertBlocked(result, "denylist", "prompts/c.md:1")
        self.assertIn("prompts/c.md:2: [denylist]", result.stderr)
        self.assertNotIn("prompts/c.md:3", result.stderr)

    def test_secret_removed_in_later_commit_still_blocks(self):
        self.repo.commit({"leak.txt": FAKE_GH_TOKEN + "\n"}, "leak")
        self.repo.commit({"leak.txt": None}, "remove leak")
        self.assertBlocked(self.repo.push(), "secret:", "leak.txt")

    def test_no_verify_bypasses(self):
        self.repo.commit({"prompts/a.md": FAKE_EMAIL + "\n"}, "email")
        self.assertEqual(self.repo.push("--no-verify").returncode, 0)

    # ---- standalone mode
    def test_standalone_working_tree(self):
        self.assertEqual(self.repo.check().returncode, 0)
        (self.repo.work / "draft.md").write_text("mail " + FAKE_EMAIL + "\n")  # untracked, not ignored
        result = self.repo.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("draft.md:1: [email]", result.stderr)

    def test_standalone_ignores_gitignored_private(self):
        (self.repo.work / "private").mkdir()
        (self.repo.work / "private" / "x.md").write_text(FAKE_EMAIL + "\n")
        self.assertEqual(self.repo.check().returncode, 0)


@unittest.skipUnless(shutil.which("gitleaks"), "gitleaks not installed")
class PushGuardWithGitleaksTest(PushGuardTest):
    gitleaks = True

    def test_gitleaks_reports_findings(self):
        token = "xoxb-" + "123456789012-1234567890123-" + "AbCdEfGhIjKlMnOpQrStUvWx"
        self.repo.commit({"slack.txt": "SLACK_BOT=" + token + "\n"}, "slack")
        result = self.repo.push()
        self.assertBlocked(result, "secret:gitleaks:", "slack.txt")


if __name__ == "__main__":
    unittest.main()
