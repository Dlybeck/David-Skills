#!/usr/bin/env python3
"""The second-opinion script's fence and failures, without agy, bwrap or a model.

The box and agy themselves are proven by the script's own safety test (`second_opinion.py --check`),
which needs a signed-in agy; this covers what can be checked anywhere.
"""

from __future__ import annotations

import io
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "productivity" / "second-opinion" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import fence  # noqa: E402
import second_opinion as so  # noqa: E402

# Built at run time so that no test file holds something that looks like a real key.
AWS_KEY = "AKIA" + "Q" * 16
API_KEY = "k9" + secrets.token_hex(12)
PASSWORD = "Aa1" + secrets.token_hex(6)
PRIVATE_KEY = "-----BEGIN " + "OPENSSH PRIVATE KEY-----\nabc\n"


def git(folder: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   check=True, capture_output=True)


class Temp(unittest.TestCase):
    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = Path(os.path.realpath(holder.name))


class CopyTest(Temp):
    def build(self, files: dict[str, str], links: dict[str, str] | None = None):
        source, copy = self.tmp / "source", self.tmp / "copy"
        source.mkdir()
        copy.mkdir()
        git(source, "init", "-q")
        for name, text in files.items():
            (source / name).parent.mkdir(parents=True, exist_ok=True)
            (source / name).write_text(text)
        for name, target in (links or {}).items():
            (source / name).parent.mkdir(parents=True, exist_ok=True)
            os.symlink(target, source / name)
        left = fence.make_copy(source, True, copy)
        there = {str(p.relative_to(copy)) for p in copy.rglob("*") if p.is_file() or p.is_symlink()}
        return left, there - {fence.FILE_LIST}, copy

    def test_tracked_and_new_files_go_and_ignored_ones_do_not(self):
        source = self.tmp / "source"
        source.mkdir()
        git(source, "init", "-q")
        (source / ".gitignore").write_text("build/\n")
        (source / "kept.py").write_text("x = 1\n")
        git(source, "add", "-A")
        git(source, "commit", "-qm", "base")
        (source / "kept.py").write_text("x = 2\n")
        (source / "new.py").write_text("y = 1\n")
        (source / "build").mkdir()
        (source / "build" / "out.txt").write_text("built\n")
        copy = self.tmp / "copy"
        copy.mkdir()
        fence.make_copy(source, True, copy)
        self.assertEqual((copy / "kept.py").read_text(), "x = 2\n")
        self.assertTrue((copy / "new.py").exists())
        self.assertFalse((copy / "build").exists())
        self.assertFalse((copy / ".git").exists())
        self.assertIn("kept.py (1 lines)", (copy / fence.FILE_LIST).read_text())

    def test_secrets_stay_behind_by_name_and_by_content(self):
        left, there, _ = self.build({
            ".env": "A=1\n", "config/.env.production": "A=1\n", "deploy.pem": "x\n",
            "secrets.yaml": "a: b\n", ".npmrc": "x\n", "notes/token.json": "{}\n",
            "innocent.py": f"KEY = '{AWS_KEY}'\n", "readme.md": PRIVATE_KEY,
            "settings.py": f"API_KEY = '{API_KEY}'\n",
            "db.py": f"URL = 'postgres://app:{PASSWORD}@db.internal/app'\n",
            "login.py": f"DB_PASS = '{PASSWORD}'\n", "app.yaml": f"db:\n  password: {PASSWORD}\n",
            "secrets/prod.txt": "x\n", "credentials/aws.txt": "x\n",
            "tokenizer.py": "def tokens(text):\n    return text.split()\n",
            "auth.py": "token = request.headers.get('authorization')\n",
            "form.py": "password = request.form['password']\nbypass = 'compass-v2-north'\n",
            ".env.example": "API_KEY=\nPASSWORD=changeme\n",
            "docs.md": "postgres://user:password@localhost/db\n",
        })
        self.assertEqual(there, {"tokenizer.py", "auth.py", "form.py", ".env.example", "docs.md"})
        self.assertEqual(len(left["looked like a secret"]), 14)

    def test_no_link_leads_out_of_the_copy(self):
        outside = self.tmp / "outside.txt"
        outside.write_text("private\n")
        left, there, copy = self.build(
            {"a.py": "1\n", "docs/b.md": "2\n"},
            {"absolute": str(outside), "relative": "../outside.txt", "docs/climb": "../../outside.txt",
             "inside": "a.py", "to_docs": "docs", "chain": "absolute", "dangling": "nowhere",
             "absolute_but_inside": str(self.tmp / "source" / "a.py")})
        self.assertEqual({n for n in there if (copy / n).is_symlink()}, {"inside", "to_docs"})
        self.assertEqual(len(left["link pointing outside"]), 6)
        for path in copy.rglob("*"):
            self.assertTrue(os.path.realpath(path).startswith(str(copy)), path)

    def test_nothing_agy_would_run_goes_and_documents_move_somewhere_harmless(self):
        hook = json.dumps({"x": {"PreInvocation": []}})
        left, there, _ = self.build({
            ".agents/hooks.json": hook, "sub/.agent/hooks.json": hook, "_agents/hooks.json": hook,
            "_agent/x.py": "1\n", ".gemini/settings.json": "{}", ".claude/settings.json": "{}",
            ".claude/notes.md": "n\n", ".agents/adr/0001-choice.md": "why\n",
        }, {".agents/link.md": "adr/0001-choice.md"})
        self.assertEqual(there, {"from-agent-folder/agents/adr/0001-choice.md"})
        self.assertEqual(len(left["agent folder"]), 8)

    def test_only_a_folder_that_belongs_to_the_project_is_copied(self):
        parent = self.tmp / "parent"
        (parent / "stray").mkdir(parents=True)
        (parent / "part").mkdir()
        git(parent, "init", "-q")
        (parent / "part" / "a.py").write_text("1\n")
        git(parent, "add", "-A")
        (parent / "stray" / "plan.txt").write_text("private\n")
        self.assertEqual(fence.project_root(str(parent / "part")), (parent, True))
        self.assertEqual(fence.project_root(str(parent / "stray")), (parent / "stray", False))
        with mock.patch.object(Path, "home", lambda: parent):
            self.assertFalse(fence.project_root(str(parent / "part"))[1])
        with mock.patch.object(Path, "home", lambda: parent / "part"):
            self.assertFalse(fence.project_root(str(parent))[1])

    def test_a_checkout_that_points_git_elsewhere_is_refused(self):
        other, here = self.tmp / "other", self.tmp / "here"
        for folder in (other, here):
            folder.mkdir()
            git(folder, "init", "-q")
        git(here, "config", "core.worktree", str(other))
        with self.assertRaises(fence.FenceError):
            fence.project_root(str(here))

    def test_the_project_can_not_write_over_the_file_list(self):
        _, there, copy = self.build({"app.py": "kept\n"}, {fence.FILE_LIST: "app.py"})
        self.assertEqual((copy / "app.py").read_text(), "kept\n")
        self.assertFalse((copy / fence.FILE_LIST).is_symlink())

    def test_a_folder_git_does_not_know_sends_nothing(self):
        source, copy = self.tmp / "plain", self.tmp / "copy"
        source.mkdir()
        copy.mkdir()
        (source / "diary.txt").write_text("private\n")
        root, is_git = fence.project_root(str(source))
        fence.make_copy(root, is_git, copy)
        self.assertFalse(is_git)
        self.assertEqual([p.name for p in copy.iterdir()], [fence.FILE_LIST])

    def test_a_nested_repository_and_a_deleted_file_are_left_out(self):
        source = self.tmp / "source"
        (source / "nested").mkdir(parents=True)
        git(source, "init", "-q")
        git(source / "nested", "init", "-q")
        (source / "nested" / "a.py").write_text("1\n")
        (source / "gone.py").write_text("1\n")
        git(source, "add", "gone.py")
        (source / "gone.py").unlink()
        copy = self.tmp / "copy"
        copy.mkdir()
        fence.make_copy(source, True, copy)
        self.assertEqual([p.name for p in copy.iterdir()], [fence.FILE_LIST])


class GateTest(Temp):
    def decide(self, payload: str, project: Path) -> bool:
        gate = (SCRIPTS / "gate.py").read_text().replace('PROJECT = "/work/project"', f"PROJECT = {str(project)!r}")
        done = subprocess.run([sys.executable, "-I", "-c", gate], input=payload, capture_output=True,
                              text=True, check=True)
        return json.loads(done.stdout).get("decision") != "deny"

    def test_only_reads_inside_the_copy_and_web_search_get_through(self):
        project = self.tmp / "project"
        (project / "sub").mkdir(parents=True)
        (project / "a.py").write_text("1\n")
        os.symlink(self.tmp, project / "way-out")

        def call(name, **args):
            return self.decide(json.dumps({"toolCall": {"name": name, "args": args}}), project)

        self.assertTrue(call("read_file", Path=str(project / "a.py")))
        self.assertTrue(call("view_file", AbsolutePath=f"{project}/sub/../a.py"))
        self.assertTrue(call("search_web", query="anything /etc/passwd"))
        for path in (f"{project}/../secret", f"{project}/sub/../../secret", "/etc/hosts",
                     f"{project}/way-out/secret", "a.py", f"file://{project}/a.py"):
            self.assertFalse(call("read_file", Path=path), path)
        self.assertFalse(call("read_file"))
        for name in ("run_command", "write_file", "read_url_content", "browser_subagent",
                     "invoke_subagent", "some_new_tool"):
            self.assertFalse(call(name, Path=str(project / "a.py")), name)
        for garbage in ("", "nonsense", "[]", '{"toolCall": {}}'):
            self.assertFalse(self.decide(garbage, project), garbage)


def stream(*events: dict) -> so.Watch:
    watch = so.Watch()
    watch.line(json.dumps({"event": "init", "conversation_id": "c" * 20,
                           "init": {"agent": so.AGENT, "model": "gemini-4-neon-low"}}))
    for event in events:
        watch.line(json.dumps(event))
    watch.end()
    return watch


def tool(name: str, state: str, path: str = "", error: str = "") -> dict:
    info: dict = {"parameters": {"Path": path} if path else {}}
    if error:
        info["error"] = {"message": error}
    return {"event": "step_update", "step_update": {"tool_name": name, "state": state, "tool_info": info}}


def result(**fields) -> dict:
    return {"event": "result", "result": {"status": "SUCCESS", "response": "An answer.", **fields}}


class OutcomeTest(unittest.TestCase):
    def failure(self, watch: so.Watch) -> so.Failed:
        with self.assertRaises(so.Failed) as caught:
            so.answer_of(watch)
        return caught.exception

    def test_an_answer_comes_back(self):
        self.assertEqual(so.answer_of(stream(tool("read_file", "DONE", "/work/project/a"), result())),
                         "An answer.")

    def test_a_refused_try_that_it_got_past_is_noted_not_fatal(self):
        watch = stream(tool("read_file", "ERROR", "/etc/hosts", "permission denied"), result())
        self.assertEqual(so.answer_of(watch), "An answer.")
        self.assertEqual(watch.refused, ["read_file"])

    def test_empty_refused_signed_out_and_spent_are_failures_with_reasons(self):
        self.assertIn("empty answer", str(self.failure(stream(result(response="  ")))))
        self.assertIn("isn't allowed: read_file",
                      str(self.failure(stream(result(response="", denied_actions=[{"action": "read_file"}])))))
        out = self.failure(stream(result(status="ERROR", error="RESOURCE_EXHAUSTED: quota reached")))
        self.assertEqual(out.code, 3)
        self.assertIn("signed out", str(self.failure(stream(result(status="ERROR",
                                                                  error="authentication failed")))))
        self.assertIn("without a result", str(self.failure(stream())))

    def test_anything_that_slipped_throws_the_answer_away(self):
        for watch in (stream(tool("run_command", "DONE"), result()),
                      stream(tool("read_url_content", "DONE"), result()),
                      stream(tool("read_file", "DONE", "/home/box/.gemini/x"), result()),
                      stream(tool("read_file", "DONE", "/work/project/../x"), result())):
            self.assertEqual(self.failure(watch).code, 4)

    def test_a_call_counts_unless_it_was_seen_refused(self):
        for state in ("CANCELED", "SUCCESS", "ACTIVE", ""):
            watch = stream(tool("run_command", state), result())
            self.assertEqual(self.failure(watch).code, 4, state)
        refused = stream(tool("run_command", "ACTIVE"), tool("run_command", "ERROR", error="denied"), result())
        self.assertEqual(so.answer_of(refused), "An answer.")

    def test_what_can_not_be_followed_is_not_vouched_for(self):
        self.assertEqual(self.failure(stream({"event": "x", "step_update": "odd"}, result())).code, 4)
        silent = so.Watch()
        silent.line(json.dumps(result()))
        self.assertEqual(self.failure(silent).code, 4)
        other = so.Watch()
        other.line(json.dumps({"event": "init", "init": {"agent": so.AGENT, "model": "claude-opus-5-5"}}))
        other.line(json.dumps(result()))
        self.assertEqual(self.failure(other).code, 4)

    def test_an_agy_that_ignores_the_limited_agent_is_a_violation(self):
        watch = so.Watch()
        watch.line(json.dumps({"event": "init", "conversation_id": "c" * 20, "init": {"agent": "other"}}))
        watch.line(json.dumps(result()))
        self.assertEqual(self.failure(watch).code, 4)


class RunTest(Temp):
    def test_the_hard_stop_ends_a_run_that_will_not(self):
        with mock.patch.object(so, "HARD_STOP", 1), \
                mock.patch.object(fence, "box", lambda *a, **k: ["sleep", "30"]):
            watch = so.run_agy("agy", "bwrap", self.tmp, self.tmp, "q", so.MODEL)
        self.assertIn("minute limit", watch.noise[-1])
        with self.assertRaises(so.Failed):
            so.answer_of(watch)

    def test_only_gemini_models_are_accepted(self):
        for name in ("claude-opus-5-5-high", "gpt-6", "gemini-pro-orchestrator", "gemini-4; rm", "gemini-4\n"):
            with self.assertRaises(so.Failed) as caught:
                so.consult("q", name, ".")
            self.assertEqual(caught.exception.code, 2, name)
        self.assertTrue(so.GEMINI_ONLY.match(so.MODEL))

    def test_it_does_not_run_inside_itself(self):
        with mock.patch.dict(os.environ, {"SECOND_OPINION_INSIDE": "1"}):
            said = io.StringIO()
            with redirect_stdout(said):
                self.assertEqual(so.main([]), 2)
        self.assertIn("doesn't consult another", said.getvalue())

    def test_without_agy_or_bwrap_it_says_so_and_the_chat_goes_on(self):
        for present, missing in (("agy", "bwrap"), ("bwrap", "agy")):
            tools = self.tmp / present
            tools.mkdir()
            (tools / present).write_text("#!/bin/sh\nexit 0\n")
            (tools / present).chmod(0o755)
            done = subprocess.run([sys.executable, str(SCRIPTS / "second_opinion.py")], input="q",
                                  capture_output=True, text=True,
                                  env={"PATH": str(tools), "HOME": str(self.tmp)})
            self.assertEqual(done.returncode, 127, done.stdout + done.stderr)
            self.assertIn(missing, done.stdout)
            self.assertIn("Carry on without it", done.stdout)

    def test_a_changed_agy_or_script_is_tested_again_by_itself(self):
        tested: list[int] = []
        version = ["agy 1"]
        with mock.patch.object(so, "fingerprint", lambda *a: version[0]), \
                mock.patch.object(so, "safety_test", lambda *a: tested.append(1)), \
                mock.patch("sys.stderr", io.StringIO()):
            so.ensure_proven("agy", "bwrap", self.tmp, so.MODEL)
            so.ensure_proven("agy", "bwrap", self.tmp, so.MODEL)
            version[0] = "agy 2"
            so.ensure_proven("agy", "bwrap", self.tmp, so.MODEL)
        self.assertEqual(len(tested), 2)

    def test_a_failed_safety_test_leaves_no_pass_behind(self):
        (self.tmp / "proven.json").write_text("{}")

        def broke(*_):
            raise so.Failed("the fence didn't hold", 4)

        with mock.patch.object(so, "fingerprint", lambda *a: "agy 3"), \
                mock.patch.object(so, "safety_test", broke), mock.patch("sys.stderr", io.StringIO()):
            with self.assertRaises(so.Failed):
                so.ensure_proven("agy", "bwrap", self.tmp, so.MODEL)
        self.assertFalse((self.tmp / "proven.json").exists())


@unittest.skipUnless(shutil.which("git"), "needs git")
class ConversationTest(Temp):
    def patched(self, **more):
        sign_in = self.tmp / "sign-in"
        sign_in.mkdir(exist_ok=True)
        (sign_in / fence.SIGN_IN_FILES[0]).write_text("")
        values = {"find_tools": lambda: ("agy", "bwrap"), "check_box": lambda *a: None,
                  "sign_in_folder": lambda: sign_in}
        patches = [mock.patch.object(fence, k, v) for k, v in values.items()]
        mine = {"ensure_proven": lambda *a: "v", "fingerprint_now": lambda *a: "v",
                "allowance": lambda *a: {"5h": (0.5, ""), "weekly": (0.8, "")}, **more}
        patches += [mock.patch.object(so, k, v) for k, v in mine.items()]
        patches.append(mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(self.tmp / "state")}))
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def project(self, name: str) -> str:
        folder = self.tmp / name
        folder.mkdir()
        git(folder, "init", "-q")
        (folder / ".env").write_text("A=1\n")
        return str(folder)

    def kept(self) -> list[str]:
        return [p.name for p in (self.tmp / "state" / "david-skills" / "second-opinion"
                                 / "conversations").iterdir()]

    def test_a_conversation_is_started_continued_and_tied_to_its_project(self):
        asked: list[tuple[str, str]] = []

        def fake(agy, bwrap, data, copy, prompt, model, conversation=""):
            asked.append((prompt, conversation))
            return stream(result())

        self.patched(run_agy=fake)
        one, two = self.project("one"), self.project("two")
        said = so.consult("Which way?", so.MODEL, one)
        self.assertIn("An answer.", said)
        self.assertIn(f"--continue {'c' * 20}", said)
        self.assertIn("five-hour 50%", said)
        self.assertIn("looked like a secret (.env)", said)
        self.assertIn('log: second opinion from', said)
        so.consult("Are you sure?", so.MODEL, one, "c" * 20)
        self.assertIn("not been told", asked[0][0])
        self.assertIn("Keep your view unless", asked[1][0])
        self.assertEqual(asked[1][1], "c" * 20)
        with self.assertRaises(so.Failed) as caught:
            so.consult("q", so.MODEL, two, "c" * 20)
        self.assertIn("is about", str(caught.exception))
        with self.assertRaises(so.Failed) as caught:
            so.consult("q", so.MODEL, one, "d" * 20)
        self.assertIn("no conversation", str(caught.exception))

    def test_a_secret_in_the_question_is_not_sent(self):
        self.patched(run_agy=lambda *a, **k: self.fail("asked anyway"))
        with self.assertRaises(so.Failed) as caught:
            so.consult(f"why does {AWS_KEY} fail?", so.MODEL, self.project("one"))
        self.assertEqual(caught.exception.code, 2)

    def test_a_violation_is_not_hidden_by_agy_changing(self):
        self.patched(run_agy=lambda *a, **k: stream(tool("run_command", "DONE"), result()),
                     fingerprint_now=lambda *a: "another")
        with self.assertRaises(so.Failed) as caught:
            so.consult("q", so.MODEL, self.project("one"))
        self.assertEqual(caught.exception.code, 4)
        self.assertEqual(self.kept(), [])

    def test_out_of_allowance_is_said_and_nothing_is_sent(self):
        def never(*a, **k):
            raise AssertionError("asked anyway")

        self.patched(run_agy=never, allowance=lambda *a: {"5h": (0.0, "2026-01-01T00:00:00Z")})
        with self.assertRaises(so.Failed) as caught:
            so.consult("q", so.MODEL, self.project("one"))
        self.assertEqual(caught.exception.code, 3)
        self.assertEqual(self.kept(), [])

    def test_a_violation_forgets_the_conversation_and_the_passed_test(self):
        self.patched(run_agy=lambda *a, **k: stream(tool("run_command", "DONE"), result()))
        with self.assertRaises(so.Failed) as caught:
            so.consult("q", so.MODEL, self.project("one"))
        self.assertEqual(caught.exception.code, 4)
        self.assertNotIn("An answer", str(caught.exception))
        self.assertEqual(self.kept(), [])


class BoxTest(Temp):
    def test_the_box_holds_no_environment_and_only_the_sign_in_from_agy_s_folder(self):
        sign_in = self.tmp / "sign-in"
        sign_in.mkdir()
        for name in (*fence.SIGN_IN_FILES, "conversations.db", "settings.json"):
            (sign_in / name).write_text("")
        with mock.patch.object(fence, "sign_in_folder", lambda: sign_in):
            command = fence.box("bwrap", "/x/agy", self.tmp / "data", self.tmp, "true")
        self.assertIn("--clearenv", command)
        self.assertEqual({a for a in command if a.startswith(str(sign_in))},
                         {str(sign_in / name) for name in fence.SIGN_IN_FILES})
        self.assertNotIn(str(Path.home()), command)


if __name__ == "__main__":
    unittest.main()
