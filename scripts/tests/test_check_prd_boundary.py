from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "check_prd_boundary", Path(__file__).resolve().parents[1] / "check-prd-boundary.py"
)
checker = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = checker
SPEC.loader.exec_module(checker)


def write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


CLEAN_PRD = """# 示例 PRD

## 2. 范围界定

- 用户可在个人中心取消订阅，取消结果由支付平台事件驱动
- 商业目录由支付平台拥有，系统只维护权益映射

## 4. 业务规则与状态

- 权益映射按价格粒度配置；禁用后冻结新发放，不放弃已授予权益的回收

## 5. 验收目标

- 禁用存在活跃订阅的映射时，系统整批拒绝并提示数量
"""


class PrdBoundaryScanTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def types_for(self, content: str) -> set[str]:
        return {f["type"] for f in checker.scan("sample.md", content)}

    def test_clean_prd_produces_no_findings(self):
        self.assertEqual(checker.scan("sample.md", CLEAN_PRD), [])

    def test_endpoint_is_hard(self):
        findings = checker.scan("sample.md", "用户使用 `GET /api/bill/my/subscriptions` 查询。")
        self.assertEqual([f["type"] for f in findings], ["endpoint"])
        self.assertEqual(findings[0]["severity"], "hard")

    def test_ddl_and_ai_path_are_hard(self):
        self.assertIn("ddl", self.types_for("系统执行 CREATE TABLE provider_mappings。"))
        self.assertIn("ddl", self.types_for("迁移包含 ALTER TABLE users ADD COLUMN x。"))
        self.assertIn("ai-path", self.types_for("细节见 .ai/design/sample.md。"))

    def test_code_block_flagged_and_mermaid_allowed(self):
        content = "说明：\n\n```rust\nstruct Mapping;\n```\n\n```mermaid\nflowchart TD\n```\n"
        findings = checker.scan("sample.md", content)
        self.assertEqual([f["type"] for f in findings], ["code-block"])
        self.assertEqual(findings[0]["line"], 3)

    def test_fence_state_does_not_leak(self):
        content = "```text\nGET /api/inner\n```\nGET /api/outer\n"
        findings = checker.scan("sample.md", content)
        # fenced endpoint is not scanned line-by-line, but the fence itself is hard
        self.assertEqual([f["type"] for f in findings], ["code-block", "endpoint"])
        self.assertEqual([f["line"] for f in findings], [1, 4])

    def test_progress_and_history_terms_are_review(self):
        self.assertIn("progress-status", self.types_for("当前实现状态：后端已完成清单见任务文档。"))
        self.assertIn("history-term", self.types_for("旧系统的处理方式保持不变。"))
        for content in ("用户完成支付后进入下一状态。", "支付平台负责原有订阅的续费。"):
            self.assertEqual(checker.scan("sample.md", content), [])

    def test_length_check_reports_overflow_only(self):
        self.assertEqual(checker.check_length("a.md", "x\n" * 5, 5), [])
        findings = checker.check_length("a.md", "x\n" * 10, 9)
        self.assertEqual([f["type"] for f in findings], ["length"])
        self.assertEqual(findings[0]["severity"], "review")

    def test_cli_clean_exits_zero(self):
        target = self.root / "docs/prd/core/sample.md"
        write(target, CLEAN_PRD)
        argv_backup = sys.argv
        sys.argv = ["check-prd-boundary.py", str(target), "--json"]
        try:
            with redirect_stdout(io.StringIO()) as out:
                code = checker.main()
        finally:
            sys.argv = argv_backup
        self.assertEqual(code, 0)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload["status"], "closed")

    def test_cli_hard_findings_block(self):
        target = self.root / "docs/prd/core/sample.md"
        write(target, "端点：`POST /api/x`。\n")
        argv_backup = sys.argv
        sys.argv = ["check-prd-boundary.py", str(target), "--json", "--max-lines", "0"]
        try:
            with redirect_stdout(io.StringIO()) as out:
                code = checker.main()
        finally:
            sys.argv = argv_backup
        self.assertEqual(code, 1)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload["status"], "blocked")
        self.assertEqual(payload["hard_count"], 1)

    def test_cli_review_only_status(self):
        target = self.root / "docs/prd/core/sample.md"
        write(target, CLEAN_PRD + "\n旧系统的段落。\n")
        argv_backup = sys.argv
        sys.argv = ["check-prd-boundary.py", str(target), "--json", "--max-lines", "0"]
        try:
            with redirect_stdout(io.StringIO()) as out:
                code = checker.main()
        finally:
            sys.argv = argv_backup
        self.assertEqual(code, 1)
        payload = json.loads(out.getvalue())
        self.assertEqual(payload["status"], "review")
        self.assertEqual(payload["hard_count"], 0)


if __name__ == "__main__":
    unittest.main()
