from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("push_under_test", REPO_ROOT / "scripts" / "push.py")
assert SPEC and SPEC.loader
push = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = push
SPEC.loader.exec_module(push)


class PushRecoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="t-tools-push-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "work"
        self.remote = Path(temporary.name) / "remote.git"
        self.root.mkdir()
        self.command("git", "init", "--bare", str(self.remote))
        self.command("git", "init", "-b", "main")
        self.command("git", "config", "user.name", "Push Test")
        self.command("git", "config", "user.email", "push-test@example.invalid")
        self.command("git", "config", "core.hooksPath", str(Path(temporary.name) / "no-hooks"))
        # Mirror real repos: workflow state under .ai/ is ignored, so a
        # mid-run state write never turns a push retry into a new commit.
        (self.root / ".gitignore").write_text(".ai\n", encoding="utf-8")
        self.source = self.root / "sample.txt"
        self.source.write_text("base\n", encoding="utf-8")
        ci = self.root / "scripts" / "ci.py"
        ci.parent.mkdir()
        ci.write_text("print('project checks passed')\n", encoding="utf-8")
        self.command("git", "add", ".")
        self.command("git", "commit", "-m", "base")
        self.command("git", "remote", "add", "origin", str(self.remote))
        self.command("git", "push", "-u", "origin", "main")
        self.base_head = self.command("git", "rev-parse", "HEAD").stdout.strip()
        self.addCleanup(patch.stopall)
        patch.object(push, "REPO_ROOT", self.root).start()

    def command(self, *args: str) -> subprocess.CompletedProcess:
        result = subprocess.run(args, cwd=self.root, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def run_script(self, *extra: str, session: str = "recovery") -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = push.main(["--ci-session", session, "--message", "phase implementation", *extra])
        return code, output.getvalue()

    def remote_head(self) -> str:
        return self.command("git", "--git-dir", str(self.remote), "rev-parse", "refs/heads/main").stdout.strip()

    def fail_push(self, *args: str, capture: bool = False):
        if args[0] == "push":
            return subprocess.CompletedProcess(args, 1, "", "simulated transport failure")
        return self.original_git(*args, capture=capture)

    def create_failed_push(self) -> str:
        self.source.write_text("implementation\n", encoding="utf-8")
        self.original_git = push.git
        with patch.object(push, "git", side_effect=self.fail_push):
            code, _ = self.run_script()
        self.assertEqual(code, 1)
        head = push.current_head()
        self.assertNotEqual(head, self.base_head)
        self.assertEqual(self.remote_head(), self.base_head)
        self.assertEqual(self.command("git", "status", "--short").stdout, "")
        return head

    def test_failed_push_retries_existing_commit_without_creating_another(self) -> None:
        head = self.create_failed_push()
        code, output = self.run_script()
        self.assertEqual(code, 0, output)
        self.assertEqual(push.current_head(), head)
        self.assertEqual(self.remote_head(), head)

    def test_clean_tree_with_new_session_pushes_unpublished_commit(self) -> None:
        head = self.create_failed_push()
        code, output = self.run_script(session="fresh-retry")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.remote_head(), head)

    def test_runtime_state_write_does_not_turn_retry_into_new_commit(self) -> None:
        head = self.create_failed_push()
        runtime = self.root / ".ai" / "super-run" / "demo" / ".state.json"
        runtime.parent.mkdir(parents=True)
        runtime.write_text('{"status":"in_progress"}\n', encoding="utf-8")
        code, output = self.run_script()
        self.assertEqual(code, 0, output)
        self.assertEqual(push.current_head(), head)
        self.assertEqual(self.remote_head(), head)

    def test_reboot_after_unpushed_commit_pushes_head_without_duplicate(self) -> None:
        # Commit created but the process died before any push: git state alone
        # (clean tree, unpublished HEAD) must recover the push without a new commit.
        self.source.write_text("implementation\n", encoding="utf-8")
        self.command("git", "add", ".")
        self.command("git", "commit", "-m", "phase implementation")
        head = push.current_head()
        code, output = self.run_script()
        self.assertEqual(code, 0, output)
        self.assertEqual(push.current_head(), head)
        self.assertEqual(self.remote_head(), head)

    def test_edits_after_failed_push_are_regated_and_pushed_to_configured_ref(self) -> None:
        self.create_failed_push()
        self.source.write_text("later edit\n", encoding="utf-8")
        code, output = self.run_script()
        self.assertEqual(code, 0, output)
        count = int(self.command("git", "rev-list", "--count", f"{self.base_head}..HEAD").stdout.strip())
        self.assertEqual(count, 2, "the new edit must go through the gate as its own commit, not ride the unpublished one")
        self.assertEqual(self.command("git", "show", "HEAD:sample.txt").stdout.strip(), "later edit")
        main_head = self.remote_head()

        self.command("git", "config", "branch.main.merge", "refs/heads/other")
        self.source.write_text("target change\n", encoding="utf-8")
        code, output = self.run_script()
        self.assertEqual(code, 0, output)
        other = self.command("git", "--git-dir", str(self.remote), "rev-parse", "refs/heads/other").stdout.strip()
        self.assertEqual(other, push.current_head())
        self.assertEqual(self.remote_head(), main_head)

    def test_remote_descendant_and_unconfirmed_remote_handling(self) -> None:
        self.source.write_text("implementation\n", encoding="utf-8")
        with patch.object(push, "remote_contains", return_value=False):
            code, output = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("Remote has not confirmed", output)
        # The real push happened; only the remote confirmation check failed.
        head = push.current_head()
        self.assertEqual(self.remote_head(), head)
        other = self.root.parent / "other"
        self.command("git", "clone", "--branch", "main", str(self.remote), str(other))
        for key, value in (("user.name", "Other"), ("user.email", "other@example.invalid")):
            self.command("git", "-C", str(other), "config", key, value)
        (other / "later.txt").write_text("later\n", encoding="utf-8")
        self.command("git", "-C", str(other), "add", ".")
        self.command("git", "-C", str(other), "commit", "-m", "later remote commit")
        self.command("git", "-C", str(other), "push")
        remote_head = self.remote_head()

        code, output = self.run_script()
        self.assertEqual(code, 0, output)
        self.assertEqual((push.current_head(), self.remote_head()), (head, remote_head))

    def test_commit_hook_change_blocks_push_and_keeps_local_commit(self) -> None:
        self.source.write_text("implementation\n", encoding="utf-8")
        original_git = push.git

        def hook(*args: str, capture: bool = False):
            if args[0] == "commit":
                self.source.write_text("hook change\n", encoding="utf-8")
                original_git("add", "sample.txt")
            return original_git(*args, capture=capture)

        with patch.object(push, "git", side_effect=hook):
            code, output = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("Commit hooks changed", output)
        self.assertEqual(self.remote_head(), self.base_head)
        self.assertNotEqual(push.current_head(), self.base_head)


class CiCachePathTests(unittest.TestCase):
    def test_cache_path_is_temp_dir_and_keyed_per_repo(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="t-tools-push-cache-")
        self.addCleanup(temporary.cleanup)
        repo = Path(temporary.name)
        with patch.object(push, "REPO_ROOT", repo):
            path = push.ci_cache_path("session-1")
        # Outside the repo so t-push never writes into .git or the worktree,
        # keyed per repo so two clones never share a cache entry.
        key = hashlib.sha256(str(repo).encode("utf-8")).hexdigest()[:12]
        self.assertEqual(path.parent, Path(tempfile.gettempdir()) / "t-tools-push-ci")
        self.assertEqual(path.name, f"{key}-session-1.json")


class ProjectAreaTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        patcher = patch.object(push, "REPO_ROOT", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_any_project_layout_requires_ci(self):
        self.assertEqual(push.detect_areas(["src/main.py", "README.md"]), {"project"})
        self.assertEqual(push.detect_areas([".ai/state.json"]), set())
        with self.assertRaisesRegex(RuntimeError, "scripts/ci.py"):
            push.project_steps()

    def test_shared_project_changes_recheck_demo(self):
        package = self.root / "demo/package.json"
        package.parent.mkdir()
        package.write_text('{"scripts":{}}', encoding="utf-8")
        self.assertEqual(push.detect_areas(["config.toml"]), {"project", "demo"})
        self.assertEqual(push.detect_areas(["demo/e2e/smoke.e2e.ts"]), {"demo"})
        self.assertEqual(push.area_pathspecs("project"), push.area_pathspecs("demo"))

    def test_failed_project_ci_stops_execution(self):
        script = self.root / "scripts" / "ci.py"
        script.parent.mkdir()
        script.write_text("raise SystemExit(3)\n", encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "exit code 3"):
            push.run_steps("project", push.project_steps(), log_dir=self.root / "logs")


class QuietStepLogTests(unittest.TestCase):
    """Console keeps one line per step; full child output lives in step logs."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="t-tools-push-quiet-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "work"
        self.root.mkdir()
        self.log_dir = Path(temporary.name) / "logs"
        self.addCleanup(patch.stopall)
        patch.object(push, "REPO_ROOT", self.root).start()

    def step(self, name: str, code: str) -> push.Step:
        return push.Step(name=name, command=[sys.executable, "-c", code], cwd=self.root)

    def test_quiet_step_writes_full_output_to_log_and_one_console_line(self) -> None:
        step = self.step("Clippy check", "print('full child output')\nraise SystemExit(0)")
        output = io.StringIO()
        with redirect_stdout(output):
            push.run_steps("project", [step], log_dir=self.log_dir)

        log_path = self.log_dir / "project-01-Clippy-check.log"
        self.assertIn("full child output", log_path.read_text(encoding="utf-8"))
        self.assertIn(f"[project] Running Clippy check (log: {log_path})", output.getvalue())
        self.assertNotIn("full child output", output.getvalue())

    def test_quiet_failure_message_carries_log_tail_and_path(self) -> None:
        step = self.step("Clippy check", "print('boom marker line')\nraise SystemExit(3)")
        with redirect_stdout(io.StringIO()):
            with self.assertRaises(RuntimeError) as context:
                push.run_steps("project", [step], log_dir=self.log_dir)

        message = str(context.exception)
        log_path = self.log_dir / "project-01-Clippy-check.log"
        self.assertIn("Clippy check failed with exit code 3", message)
        self.assertIn(f"Log: {log_path}", message)
        self.assertIn("boom marker line", message)

    def test_verbose_passthrough_writes_no_step_logs(self) -> None:
        step = self.step("Clippy check", "print('passthrough marker')")
        output = io.StringIO()
        with redirect_stdout(output):
            push.run_steps("project", [step], verbose=True)

        self.assertIn("(cwd:", output.getvalue())
        self.assertFalse(self.log_dir.exists())

    def test_quiet_without_log_dir_is_rejected(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "log directory"):
            push.run_steps("project", [])


if __name__ == "__main__":
    unittest.main()
