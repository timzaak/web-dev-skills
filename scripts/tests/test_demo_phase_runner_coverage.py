from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
SPEC = importlib.util.spec_from_file_location("runner_coverage", SCRIPTS_DIR / "check-test-runner-coverage.py")
assert SPEC and SPEC.loader
coverage = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = coverage
SPEC.loader.exec_module(coverage)


class DemoPhaseCoverageTests(unittest.TestCase):
    def test_cli_validates_manifest_and_full_suite_gate(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plan = root / ".ai/super-run/feature/web-demo.md"
            plan.parent.mkdir(parents=True)
            content = (
                "## Validation\n### Expected Test Manifest\n"
                "| File | Case | Source | Command |\n|---|---|---|---|\n"
                "| demo/e2e/login.e2e.ts | `login flow` | US-1 | "
                "`uv run scripts/web-demo-test-runner.py demo/e2e/login.e2e.ts` |\n"
            )
            command = [
                sys.executable, str(SCRIPTS_DIR / "check-test-runner-coverage.py"),
                "feature", "--project-root", str(root), "--layer", "web-demo",
            ]
            missing = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(missing.returncode, 1)
            self.assertIn("Missing phase plan", missing.stderr)
            for text, expected_code, expected_output in (
                ("## Tasks\n`dev`\n" + content.replace("Expected Test Manifest", "Notes"), 1, "No expected tests found"),
                (content, 0, "expected tests: 1"),
                (content.replace("`login flow`", ""), 1, "No expected tests found"),
                (content.replace("demo/e2e/login.e2e.ts", "demo/e2e/"), 1, "Full-suite command lacks escalation reason"),
            ):
                with self.subTest(expected_output=expected_output):
                    plan.write_text(text, encoding="utf-8")
                    result = subprocess.run(command, capture_output=True, text=True, check=False)
                    self.assertEqual(result.returncode, expected_code, result.stdout + result.stderr)
                    self.assertIn(expected_output, result.stdout)


if __name__ == "__main__":
    unittest.main()
