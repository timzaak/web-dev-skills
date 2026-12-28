import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


PROFILE = Path(__file__).resolve().parents[2] / "templates/project-profiles/rust-backend"
check_runner = runpy.run_path(str(PROFILE / "files/scripts/check-test-runner-coverage.py"))["check_runner"]


class RustRunnerCommandsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.runner = self.root / "backend/runner.md"
        self.runner.parent.mkdir()

    def check(self, args, reason="", dynamic=False):
        self.runner.write_text(
            "## Expected Test Manifest\n- test_selected\n## Validation\n"
            f"`uv run scripts/backend-test.py{args}`\n{reason}\n", encoding="utf-8"
        )
        return check_runner(self.root, self.runner, dynamic).errors

    def test_full_suite_always_requires_a_reason_and_checks_workspace_coverage(self):
        with patch("subprocess.run") as run:
            self.assertIn("lacks escalation reason", self.check("")[0])
            run.return_value.returncode = 0
            run.return_value.stdout = "crate::test_selected"
            reason = "Full-suite escalation: shared workspace change"
            self.assertEqual(self.check("", reason, dynamic=True), [])
            self.assertEqual(run.call_args.args[0][-1], "--workspace")
            run.return_value.stdout = "crate::other"
            self.assertIn("not selected", self.check("", reason, dynamic=True)[0])
    def test_empty_separator_cannot_trigger_a_full_run_even_with_a_reason(self):
        with patch("subprocess.run") as run:
            errors = self.check(" --", "Full-suite escalation: shared workspace change", dynamic=True)
            self.assertIn("Remove '--'", errors[0])
            run.assert_not_called()

    def test_nextest_options_still_require_a_separator(self):
        self.assertEqual(self.check(" -- -E 'test(test_selected)'"), [])
        self.assertIn("must include '--'", self.check(" -E 'test(test_selected)'")[0])
