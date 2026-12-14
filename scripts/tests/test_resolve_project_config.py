from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "resolve-project-config.py"
SPEC = importlib.util.spec_from_file_location("resolve_project_config_under_test", SCRIPT_PATH)
assert SPEC and SPEC.loader
resolver = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = resolver
SPEC.loader.exec_module(resolver)


def write_file(path: Path, content: str = "# doc\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


class ResolveProjectConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="t-tools-project-cfg-")
        self.addCleanup(temporary.cleanup)
        self.tmp = Path(temporary.name)
        self.source = self.tmp / "t-tools-src"
        self.project = self.tmp / "sample-project"
        self.project.mkdir()

        write_file(self.source / "guides" / "core" / "quality.md")
        write_file(self.source / "guides" / "core" / "environment-and-testing-guide.md")
        write_file(self.source / "guides" / "web-demo" / "e2e-testing.md")
        write_file(self.source / "protocols" / "runtime-boundaries.md")
        write_file(self.source / "protocols" / "project-routing-contract.md")
        write_file(self.source / "protocols" / "task-phase-execution.md")

        write_file(self.project / "docs" / "engineering" / "quality.md")
        write_file(self.project / "docs" / "engineering" / "testing.md")
        write_file(self.project / "docs" / "engineering" / "release-gate.md")

    def write_config(self, payload: dict) -> Path:
        cfg = self.project / ".agents" / "t-tools.json"
        write_file(cfg, json.dumps(payload, ensure_ascii=False, indent=2))
        return cfg

    def write_source_json(self, payload: dict) -> Path:
        src = self.project / ".agents" / "t-tools-source.json"
        write_file(src, json.dumps(payload, ensure_ascii=False, indent=2))
        return src

    def base_config(self) -> dict:
        return {
            "$schema_version": 1,
            "domains": ["core", "web-demo"],
            "supported_phases": ["implementation", "web-demo"],
            "guides": {
                "core": [
                    {"path": "source:guides/core/quality.md", "when": "before dev/accept"},
                    {"path": "source:guides/core/environment-and-testing-guide.md", "when": "before test"},
                ],
                "web-demo": [
                    {"path": "source:guides/web-demo/e2e-testing.md", "when": "before demo"},
                ],
            },
            "protocols": {
                "core": [
                    {"path": "source:protocols/runtime-boundaries.md", "when": "always"},
                    {"path": "source:protocols/project-routing-contract.md", "when": "mapping"},
                ],
                "execution": [
                    {"path": "source:protocols/task-phase-execution.md", "when": "planning"},
                ],
            },
            "custom": {
                "guides": {
                    "overrides": {
                        "source:guides/core/quality.md": "local:docs/engineering/quality.md",
                    },
                    "append": {
                        "core": [
                            {"path": "local:docs/engineering/testing.md", "when": "project testing"},
                        ],
                        "backend": [
                            {"path": "local:docs/engineering/release-gate.md", "when": "backend rule"},
                        ],
                    },
                },
                "protocols": {
                    "append": {
                        "execution": [
                            {"path": "local:docs/engineering/release-gate.md", "when": "extra gate"},
                        ],
                    },
                },
            },
        }

    def run_cli(self, *args: str, env: dict[str, str] | None = None) -> tuple[int, dict]:
        output = io.StringIO()
        clean_env = {k: v for k, v in (env or {}).items()}
        with redirect_stdout(output), patch.dict("os.environ", clean_env, clear=True):
            code = resolver.main(list(args))
        return code, json.loads(output.getvalue())

    def test_resolves_overrides_appends_and_preserves_foreign_source_keys(self) -> None:
        self.write_config(self.base_config())
        self.write_source_json(
            {"root": self.source.as_posix(), "revision": "abcdef123456", "other_tool": {"enabled": True}}
        )

        code, result = self.run_cli("--project", str(self.project))
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["source_from"], "file:.agents/t-tools-source.json")
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["warnings"], [])

        core_guides = result["resolved"]["guides"]["core"]
        self.assertEqual(len(core_guides), 3)
        self.assertEqual(core_guides[0]["origin"], "override")
        self.assertEqual(core_guides[0]["replaces"], "source:guides/core/quality.md")
        self.assertEqual(core_guides[0]["resolved_path"], (self.project / "docs/engineering/quality.md").resolve().as_posix())
        self.assertEqual(core_guides[1]["origin"], "source")
        self.assertEqual(core_guides[2]["origin"], "append")

        self.assertIn("backend", result["resolved"]["guides"])
        exec_protocols = result["resolved"]["protocols"]["execution"]
        self.assertEqual([e["origin"] for e in exec_protocols], ["source", "append"])

    def test_source_resolution_priority_and_filters(self) -> None:
        self.write_config(self.base_config())
        self.write_source_json({"root": str(self.tmp / "nonexistent")})

        code, result = self.run_cli(
            "--project",
            str(self.project),
            "--kind",
            "guides",
            "--topic",
            "web-demo",
            env={"T_TOOLS_ROOT": str(self.source)},
        )
        self.assertEqual(code, 0)
        self.assertEqual(result["source_from"], "env:T_TOOLS_ROOT")
        self.assertEqual(list(result["resolved"].keys()), ["guides"])
        self.assertEqual(list(result["resolved"]["guides"].keys()), ["web-demo"])

        code2, result2 = self.run_cli(
            "--project",
            str(self.project),
            "--source",
            str(self.source),
            "--check",
            env={"CLAUDE_PLUGIN_ROOT": str(self.tmp / "ignored")},
        )
        self.assertEqual(code2, 0)
        self.assertEqual(result2["source_from"], "arg:--source")
        self.assertEqual(result2["counts"], {"guides": 5, "protocols": 4})

    def test_forbids_protocol_overrides(self) -> None:
        cfg = self.base_config()
        cfg["custom"]["protocols"]["overrides"] = {
            "source:protocols/runtime-boundaries.md": "local:docs/engineering/release-gate.md"
        }
        self.write_config(cfg)

        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "error")
        self.assertTrue(any("custom.protocols.overrides is forbidden" in err for err in result["errors"]))

    def test_rejects_path_traversal_and_absolute_paths(self) -> None:
        cfg = self.base_config()
        cfg["guides"]["core"].append({"path": "source:../outside.md", "when": "bad traversal"})
        cfg["custom"]["guides"]["append"]["core"].append({"path": "local:C:/abs/file.md", "when": "bad abs"})
        self.write_config(cfg)

        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code, 1)
        self.assertTrue(any("traversal" in err for err in result["errors"]))
        self.assertTrue(any("absolute path" in err for err in result["errors"]))

    def test_reports_missing_target_files_and_unused_overrides(self) -> None:
        cfg = self.base_config()
        cfg["guides"]["core"].append({"path": "source:guides/core/does-not-exist.md", "when": "missing"})
        cfg["custom"]["guides"]["overrides"]["source:guides/core/unused.md"] = "local:docs/engineering/quality.md"
        self.write_config(cfg)

        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source))
        self.assertEqual(code, 1)
        self.assertTrue(any("does not exist" in err for err in result["errors"]))
        self.assertTrue(any("unused guide override" in w for w in result["warnings"]))

    def test_rejects_missing_config_bad_json_and_unsupported_schema(self) -> None:
        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source))
        self.assertEqual(code, 1)
        self.assertTrue(any("config file not found" in err for err in result["errors"]))

        write_file(self.project / ".agents" / "t-tools.json", "{not-json")
        code2, result2 = self.run_cli("--project", str(self.project), "--source", str(self.source))
        self.assertEqual(code2, 1)
        self.assertTrue(any("invalid JSON" in err for err in result2["errors"]))

        cfg = self.base_config()
        cfg["$schema_version"] = 2
        self.write_config(cfg)
        code3, result3 = self.run_cli("--project", str(self.project), "--source", str(self.source))
        self.assertEqual(code3, 1)
        self.assertTrue(any("$schema_version" in err for err in result3["errors"]))

    def test_detects_legacy_routing_artifacts(self) -> None:
        self.write_config(self.base_config())
        write_file(self.project / ".agents" / "skills" / "t-tool" / "SKILL.md")
        write_file(self.project / ".agents" / "guides" / "index.md")

        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code, 0)
        self.assertEqual(
            result["legacy_artifacts"],
            [".agents/skills/t-tool/SKILL.md", ".agents/guides/index.md"],
        )

    def test_fails_when_source_root_cannot_be_resolved(self) -> None:
        self.write_config(self.base_config())
        code, result = self.run_cli("--project", str(self.project), "--check")
        self.assertEqual(code, 1)
        self.assertTrue(any("unable to resolve <SOURCE_ROOT>" in err for err in result["errors"]))

    def test_accepts_project_supported_phases_and_preserves_order(self) -> None:
        cfg = self.base_config()
        cfg["supported_phases"] = ["backend", "frontend", "pi", "web-demo"]
        self.write_config(cfg)

        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code, 0, result)
        self.assertEqual(result["supported_phases"], ["backend", "frontend", "pi", "web-demo"])

    def test_rejects_missing_supported_phases_and_removed_source_revision(self) -> None:
        cfg_missing = self.base_config()
        del cfg_missing["supported_phases"]
        self.write_config(cfg_missing)

        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code, 1)
        self.assertTrue(any("supported_phases must be a non-empty list" in err for err in result["errors"]))

        cfg_legacy_rev = self.base_config()
        cfg_legacy_rev["source_revision"] = "abcdef123456"
        self.write_config(cfg_legacy_rev)

        code2, result2 = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code2, 1)
        self.assertTrue(any("source_revision" in err for err in result2["errors"]))

    def test_rejects_invalid_or_duplicate_supported_phases(self) -> None:
        cfg = self.base_config()
        cfg["supported_phases"] = ["Backend", "web_demo", "pi", "pi", "../bad"]
        self.write_config(cfg)

        code, result = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code, 1)
        self.assertTrue(any("must match" in err for err in result["errors"]))
        self.assertTrue(any("duplicate phase name 'pi'" in err for err in result["errors"]))

        cfg_empty = self.base_config()
        cfg_empty["supported_phases"] = []
        self.write_config(cfg_empty)

        code2, result2 = self.run_cli("--project", str(self.project), "--source", str(self.source), "--check")
        self.assertEqual(code2, 1)
        self.assertTrue(any("supported_phases must be a non-empty list" in err for err in result2["errors"]))


if __name__ == "__main__":
    unittest.main()
