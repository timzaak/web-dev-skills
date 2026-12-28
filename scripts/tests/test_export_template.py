from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location("export_template", Path(__file__).resolve().parents[1] / "export-template.py")
exporter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(exporter)


class ExportTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "source"
        self.root.mkdir()
        self.output = Path(self.temp.name) / "exported"
        self.profile = self.root / exporter.CATALOG / "sample"
        (self.profile / "files").mkdir(parents=True)
        (self.profile / "files/agent.md").write_text("template customization\n", encoding="utf-8")
        self.manifest = dict(schema_version=2, id="sample", description="sample",
                             source_paths=["agent.md"])
        self.save_manifest()

    def save_manifest(self):
        (self.profile / "template.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def test_export_uses_only_listed_local_sources_without_git(self):
        (self.root / "private.txt").write_text("private")
        (self.profile / "files/extra.txt").write_text("unlisted")
        result = exporter.export_template(self.root, "sample", self.output)
        self.assertEqual(result["status"], "exported")
        self.assertEqual({p.name for p in self.output.iterdir()}, {"README.md", "agent.md", exporter.ORIGIN_FILE})
        self.assertEqual((self.output / "agent.md").read_text(encoding="utf-8"), "template customization\n")
        self.assertFalse((self.output / ".git").exists())

    def test_dry_run_does_not_create_output(self):
        self.assertEqual(exporter.export_template(self.root, "sample", self.output, dry_run=True)["status"], "planned")
        self.assertFalse(self.output.exists())

    def test_repeat_export_preserves_changes_and_unrelated_files(self):
        exporter.export_template(self.root, "sample", self.output)
        (self.output / "notes.txt").write_text("user notes", encoding="utf-8")
        self.assertEqual(exporter.export_template(self.root, "sample", self.output)["status"], "unchanged")
        (self.output / "agent.md").write_text("user edit", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "preserved"):
            exporter.export_template(self.root, "sample", self.output)
        self.assertEqual((self.output / "agent.md").read_text(encoding="utf-8"), "user edit")
        self.assertEqual((self.output / "notes.txt").read_text(encoding="utf-8"), "user notes")

    def test_existing_project_and_source_repository_are_rejected(self):
        self.output.mkdir()
        (self.output / "AGENTS.md").write_text("existing project", encoding="utf-8")
        with self.assertRaises(ValueError):
            exporter.export_template(self.root, "sample", self.output)
        for target in (self.root, self.root / "generated", self.root.parent):
            with self.subTest(target=target), self.assertRaises(ValueError):
                exporter.export_template(self.root, "sample", target)

    def test_missing_payload_is_rejected(self):
        (self.profile / "files/agent.md").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            exporter.export_template(self.root, "sample", self.output)
        self.assertFalse(self.output.exists())

    def test_invalid_paths_and_unknown_template_are_rejected(self):
        for name in ("../outside", "/absolute", "C:/outside", ".git/config", "a/../outside", "a\\outside"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                exporter.safe_name(name)
        self.manifest["source_paths"] = ["agent.md", "agent.md"]
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            exporter.load_manifest(self.root, "sample")
        with self.assertRaisesRegex(ValueError, "Unknown"):
            exporter.load_manifest(self.root, "unknown")

    def test_failed_staging_does_not_leave_partial_output(self):
        with patch.object(Path, "write_bytes", side_effect=OSError("simulated disk failure")):
            with self.assertRaises(OSError):
                exporter.export_template(self.root, "sample", self.output)
        self.assertFalse(self.output.exists())
        self.assertEqual(exporter.export_template(self.root, "sample", self.output)["status"], "exported")

    def test_shared_files_are_explicit_and_cannot_replace_domain_files(self):
        self.manifest["shared_paths"] = ["agent.md"]
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            exporter.load_manifest(self.root, "sample")
        self.manifest["shared_paths"] = ["protocols/domain.md"]
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "Missing"):
            exporter.load_manifest(self.root, "sample")
        shared = self.root / "templates/shared/protocols/domain.md"
        shared.parent.mkdir(parents=True)
        shared.write_text("shared")
        exporter.export_template(self.root, "sample", self.output)
        self.assertEqual((self.output / "protocols/domain.md").read_text(), "shared")

    def test_catalog_exports_are_isolated(self):
        for profile, category, role, forbidden in [
            ("rust-backend", "backend", "backend", "frontend"),
            ("java-backend", "backend", "backend", "frontend"),
            ("react-admin", "web-admin", "frontend", "backend"),
        ]:
            _, manifest = exporter.load_manifest(exporter.REPO_ROOT, profile)
            self.assertEqual(manifest["category"], category)
            out = self.output / profile
            exporter.export_template(exporter.REPO_ROOT, profile, out)
            self.assertTrue((out / f"agents/{role}-dev.md").exists())
            self.assertFalse(any(forbidden in p.relative_to(out).as_posix() for p in out.rglob("*")))


if __name__ == "__main__":
    unittest.main()
