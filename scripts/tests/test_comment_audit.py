from __future__ import annotations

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
SPEC = importlib.util.spec_from_file_location("comment_audit_under_test", REPO_ROOT / "scripts" / "comment-audit.py")
assert SPEC and SPEC.loader
audit = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = audit
SPEC.loader.exec_module(audit)


class CommentAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="t-tools-comment-audit-test-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "work"
        self.root.mkdir()
        self.command("git", "init", "-b", "main")
        self.command("git", "config", "user.name", "Audit Test")
        self.command("git", "config", "user.email", "audit-test@example.invalid")
        (self.root / "base.txt").write_text("base\n", encoding="utf-8")
        self.command("git", "add", ".")
        self.command("git", "commit", "-m", "base")
        self.addCleanup(patch.stopall)
        patch.object(audit, "REPO_ROOT", self.root).start()

    def command(self, *args: str) -> subprocess.CompletedProcess:
        result = subprocess.run(args, cwd=self.root, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def write(self, relpath: str, content: str) -> Path:
        target = self.root / relpath
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def run_audit(self, *extra: str) -> dict:
        output = io.StringIO()
        with redirect_stdout(output):
            code = audit.main([*extra])
        self.assertEqual(code, 0, output.getvalue())
        return json.loads(output.getvalue())

    def findings(self, report: dict, **match: object) -> list[dict]:
        return [f for f in report["findings"] if all(f.get(k) == v for k, v in match.items())]

    def test_remove_candidates_and_keep_whitelist(self) -> None:
        self.write("src/app.ts", "\n".join([
            "// Now uses the cache as requested",
            "// 改为使用 Redis 缓存",
            "// See .ai/design/login/backend.md section 2",
            "// ==== handlers ====",
            "// TODO clean this up eventually",
            "export const a = 1;",
            "",
        ]))
        self.write("src/lib.rs", "\n".join([
            "// Copyright (c) 2026 Example Corp. SPDX-License-Identifier: MIT",
            "//! Crate-level docs.",
            "/// Sums two values.",
            "fn sum(a: u32, b: u32) -> u32 {",
            "    // TODO(tim): remove once v2 migration lands",
            "    a + b",
            "}",
            "// Regression guard for US-142 checkout total",
            "fn checkout() {}",
            "// prettier-ignore",
            "// eslint-disable-next-line no-console",
            "// @ts-ignore upstream type mismatch",
            "",
        ]))
        report = self.run_audit()
        removals = {(f["file"], f["signals"][0]) for f in self.findings(report, category="remove-candidate")}
        self.assertEqual(removals, {
            ("src/app.ts", "change-narration"),
            ("src/app.ts", "workflow-ref"),
            ("src/app.ts", "section-banner"),
        })
        keeps = {f["signals"][0] for f in self.findings(report, category="likely-keep")}
        self.assertEqual(keeps, {"license-header", "todo", "traceability", "lint-directive"})
        # Ownerless TODOs are not auto-kept; doc comments and suppressions always surface for arbitration.
        bare_todo = self.findings(report, file="src/app.ts", category="review-candidate")
        self.assertEqual([f["text"] for f in bare_todo], ["TODO clean this up eventually"])
        docs = self.findings(report, file="src/lib.rs", category="review-candidate")
        self.assertEqual(
            [(f["text"], f["signals"]) for f in docs],
            [
                ("! Crate-level docs.", ["doc"]),
                ("Sums two values.", ["doc"]),
                ("eslint-disable-next-line no-console", ["suppression"]),
                ("@ts-ignore upstream type mismatch", ["suppression"]),
            ],
        )

    def test_density_flagging_and_threshold_override(self) -> None:
        self.write("src/dense.ts", "\n".join([
            "export function load() {",
            "  // fetch the data",
            "  const res = await fetch('/api');",
            "  // parse the response",
            "  const json = await res.json();",
            "  // return the result",
            "  return json;",
            "}",
            "",
        ]))
        self.write("src/sparse.ts", "\n".join(
            ["// fetch data", "// parse response", "// return result"]
            + [f"export const v{i} = {i};" for i in range(20)]
            + [""]
        ))
        report = self.run_audit()
        dense = next(d for d in report["density"] if d["file"] == "src/dense.ts")
        sparse = next(d for d in report["density"] if d["file"] == "src/sparse.ts")
        self.assertTrue(dense["flagged"])
        self.assertFalse(sparse["flagged"])
        # Density prioritizes only: sparse files' comments still surface for arbitration.
        self.assertEqual(len(self.findings(report, file="src/dense.ts", category="review-candidate")), 3)
        self.assertEqual(len(self.findings(report, file="src/sparse.ts", category="review-candidate")), 3)

        strict = self.run_audit("--density-threshold", "0.05")
        sparse_strict = next(d for d in strict["density"] if d["file"] == "src/sparse.ts")
        self.assertTrue(sparse_strict["flagged"])

    def test_existing_vs_added_scope_across_git_states(self) -> None:
        self.write("src/legacy.py", "# Blocklist per .ai/task/T-42.md\nVALUE = 1\n")
        self.command("git", "add", ".")
        self.command("git", "commit", "-m", "legacy")
        self.write("src/legacy.py", "# Blocklist per .ai/task/T-42.md\nVALUE = 2\n")
        self.write("src/staged.ts", "// Moved from utils.ts during refactor\nexport const s = 1;\n")
        self.command("git", "add", "src/staged.ts")
        self.write("docs/notes.md", "// Now uses the cache\n")

        report = self.run_audit()
        existing = self.findings(report, file="src/legacy.py", scope="existing", category="remove-candidate")
        staged = self.findings(report, file="src/staged.ts", scope="added", category="remove-candidate")
        self.assertEqual((len(existing), existing[0]["signals"]), (1, ["workflow-ref"]))
        self.assertEqual(len(staged), 1)
        self.assertEqual(self.findings(report, file="docs/notes.md"), [])

    def test_three_dash_banner_and_javadoc_are_screened(self) -> None:
        self.write("src/client.ts", "\n".join([
            "// --- Organizations ---",
            "// Strict equality (===) is required for ids",
            "export const org = 1;",
            "/** Request body for creating an organization. */",
            "export interface CreateOrg {",
            "  /**",
            "   * ownerId is required.",
            "   * Previously optional.",
            "   */",
            "  ownerId: string;",
            "}",
            "",
        ]))
        report = self.run_audit()

        # The contract's own banner example uses three dashes; a `===` inside prose is not a banner.
        removals = {
            (f["line"], f["signals"][0])
            for f in self.findings(report, file="src/client.ts", category="remove-candidate")
        }
        self.assertEqual(removals, {(1, "section-banner"), (8, "change-narration")})

        # Structural JSDoc lines carry nothing to audit; doc content always surfaces.
        docs = {
            (f["line"], tuple(f["signals"]))
            for f in self.findings(report, file="src/client.ts", category="review-candidate")
        }
        self.assertEqual(docs, {(2, ()), (4, ("doc",)), (7, ("doc",))})
        density = next(d for d in report["density"] if d["file"] == "src/client.ts")
        self.assertEqual(density["added_comments"], 5)

    def test_long_block_trace_dup_and_restates_signals(self) -> None:
        self.write("src/guard.ts", "\n".join([
            "// The poll runs every two seconds while the attempt is pending",
            "// so a failed poll is the concrete signal, registered before the",
            "// failure is injected so it cannot be missed by the waiter, and",
            "// the waiter resolves deterministically afterwards.",
            "export const poll = 1;",
            "",
        ]))
        self.write("src/trace.ts", "\n".join([
            "// US-900 Scene 1: the list shows seeded rows after the batch",
            "// finishes, covering the accumulation behaviour end to end,",
            "// including the seeded legacy row from the migration.",
            "export const trace = 1;",
            "// The poll runs every two seconds while the attempt is pending",
            "// so a failed poll is the concrete signal, registered before the",
            "export const dup = 2;",
            "/** Whether the session may open the manage dashboard. */",
            "export function hasDashboardViewPermission(): boolean {",
            "  return true;",
            "}",
            "",
        ]))
        report = self.run_audit()

        guard = self.findings(report, file="src/guard.ts", category="review-candidate")
        self.assertEqual({tuple(f["signals"]) for f in guard}, {("long-block",)})

        trace = {(f["line"], tuple(f["signals"]))
                 for f in self.findings(report, file="src/trace.ts", category="review-candidate")}
        self.assertEqual(trace, {
            # US marker on a >2-line block no longer blanket-keeps the comment.
            (1, ("traceability", "long-block")),
            (2, ()),
            (3, ()),
            # Verbatim repeats of an earlier added comment flag as duplicates.
            (5, ("duplicated-comment",)),
            (6, ("duplicated-comment",)),
            # One-line doc that just re-names its declaration.
            (8, ("doc", "restates-declaration")),
        })

    def test_categories_filter_findings_but_not_summary_counts(self) -> None:
        self.write("src/mixed.ts", "\n".join([
            "// US-142 keeps this traceable",
            "// ---- section banner ----",
            "export const tracked = 1;",
            "// The poll runs every two seconds while the attempt is pending",
            "export const poll = 2;",
            "",
        ]))
        filtered = self.run_audit("--categories", "remove-candidate")
        self.assertEqual(
            {(f["category"], f["signals"][0]) for f in filtered["findings"]},
            {("remove-candidate", "section-banner")},
        )
        # Summary and density still describe the full audit, not the filter.
        full = self.run_audit()
        self.assertEqual(filtered["summary"], full["summary"])
        self.assertEqual(filtered["density"], full["density"])

    def test_summary_only_output_drops_findings_and_density(self) -> None:
        self.write("src/app.ts", "// ---- banner ----\nexport const a = 1;\n")
        report = self.run_audit("--summary")
        self.assertEqual(set(report), {"summary"})
        self.assertEqual(report["summary"]["remove_candidates"], 1)

    def test_unknown_category_is_rejected(self) -> None:
        self.write("src/app.ts", "export const a = 1;\n")
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            code = audit.main(["--categories", "bogus"])
        self.assertEqual(code, 2)
        self.assertIn("invalid --categories", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
