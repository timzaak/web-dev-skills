from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "template-drift.py"
SPEC = importlib.util.spec_from_file_location("template_drift", SCRIPT)
drift = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = drift
SPEC.loader.exec_module(drift)


class TemplateDriftTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "source"
        self.root.mkdir()
        self.run_git("init")
        self.run_git("config", "user.email", "drift@example.invalid")
        self.run_git("config", "user.name", "Drift Test")
        self.run_git("config", "core.hooksPath", str(Path(self.temp.name) / "no-hooks"))
        self.commit_sources({"agents/a.md": b"original agent\n", "guides/g.md": b"original guide\n"})
        self.profile = self.root / "templates" / "project-profiles" / "sample"
        self.payload("agents/a.md", b"original agent\n")
        self.payload("guides/g.md", b"original guide\n")
        self.manifest = dict(schema_version=1, id="sample", description="sample", upstream_revision=self.revision,
                             source_paths=["agents/a.md", "guides/g.md"])
        self.save_manifest()

    def run_git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def commit_sources(self, sources: dict[str, bytes]):
        for name, data in sources.items():
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        self.run_git("add", ".")
        self.run_git("commit", "-m", "baseline")
        self.revision = self.run_git("rev-parse", "HEAD").stdout.strip()

    def payload(self, name: str, data: bytes) -> Path:
        target = self.profile / "files" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return target

    def save_manifest(self):
        (self.profile / "template.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def statuses(self, result: dict) -> dict[str, str]:
        return {item["path"]: item["status"] for item in result["files"]}

    def test_clean_payload_reports_every_source_as_same(self):
        result = drift.collect(self.root, "sample")
        self.assertEqual(result["summary"], {"same": 2, "modified": 0, "added": 0, "unlisted": 0})
        self.assertEqual(result["upstream_revision"], self.revision)
        self.assertNotIn("diff", result["files"][0])

    def test_modified_added_and_unlisted_files_are_classified(self):
        self.payload("agents/a.md", b"template customization\n")
        self.payload("agents/new.md", b"harvested agent\n")
        self.payload("guides/extra.md", b"forgot to register\n")
        self.payload("guides/__pycache__/extra.cpython-313.pyc", b"\x00bytecode")
        self.manifest["source_paths"].append("agents/new.md")
        self.save_manifest()
        result = drift.collect(self.root, "sample")
        self.assertEqual(self.statuses(result), {"agents/a.md": "modified", "guides/g.md": "same",
                                                 "agents/new.md": "added", "guides/extra.md": "unlisted"})
        self.assertEqual(result["summary"], {"same": 1, "modified": 1, "added": 1, "unlisted": 1})
        report = drift.render(result)
        self.assertIn("preserve them by hand", report)
        self.assertIn("not exported", report)

    def test_crlf_checkout_still_matches_lf_blob(self):
        self.run_git("config", "core.autocrlf", "true")
        self.payload("agents/a.md", b"original agent\r\n")
        self.assertEqual(drift.collect(self.root, "sample")["summary"]["same"], 2)

    def test_line_endings_only_difference_is_flagged(self):
        (self.root / ".gitattributes").write_text("agents/eol.md -text\n", encoding="utf-8")
        self.commit_sources({"agents/eol.md": b"alpha\r\nbeta\r\n"})
        self.payload("agents/eol.md", b"alpha\nbeta\n")
        self.manifest["upstream_revision"] = self.revision
        self.manifest["source_paths"].append("agents/eol.md")
        self.save_manifest()
        result = drift.collect(self.root, "sample")
        item = next(entry for entry in result["files"] if entry["path"] == "agents/eol.md")
        self.assertEqual((item["status"], item["eol_only"]), ("modified", True))
        self.assertIn("(line endings only)", drift.render(result))

    def test_diff_covers_modified_and_added_files(self):
        self.payload("agents/a.md", b"revised agent\n")
        self.payload("agents/new.md", b"harvested agent\n")
        self.manifest["source_paths"].append("agents/new.md")
        self.save_manifest()
        result = drift.collect(self.root, "sample", show_diff=True)
        diffs = {item["path"]: "".join(item["diff"]) for item in result["files"] if "diff" in item}
        self.assertEqual(set(diffs), {"agents/a.md", "agents/new.md"})
        self.assertIn("-original agent\n+revised agent\n", diffs["agents/a.md"])
        self.assertIn("--- /dev/null\n+++ template\n@@", diffs["agents/new.md"])
        self.assertIn("+harvested agent\n", diffs["agents/new.md"])

    def test_missing_baseline_is_rejected_through_cli(self):
        self.manifest["upstream_revision"] = "0" * 40
        self.save_manifest()
        with redirect_stdout(io.StringIO()) as output:
            code = drift.main(["sample", "--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("baseline unavailable", output.getvalue())

    def test_unknown_template_and_missing_source_are_rejected(self):
        for template in ("unknown", "sample"):
            with self.subTest(template=template):
                output = io.StringIO()
                if template == "sample":
                    (self.profile / "files" / "guides" / "g.md").unlink()
                with redirect_stdout(output):
                    code = drift.main([template, "--root", str(self.root)])
                self.assertEqual(code, 1)
                self.assertIn("ERROR:", output.getvalue())
                self.assertIn(("Unknown template" if template == "unknown" else "Missing"), output.getvalue())

    def test_cli_json_output_is_a_list_of_results(self):
        self.payload("agents/a.md", b"template customization\n")
        result = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), "sample", "--root", str(self.root), "--json"],
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual([entry["template"] for entry in report], ["sample"])
        self.assertEqual(report[0]["summary"]["modified"], 1)
        self.assertTrue(all(entry["path"] and entry["status"] for entry in report[0]["files"]))


if __name__ == "__main__":
    unittest.main()
