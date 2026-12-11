from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("check_design", Path(__file__).resolve().parents[1] / "check-design.py")
checker = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = checker
SPEC.loader.exec_module(checker)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


class DesignValidationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "src").mkdir()
        self.main = self.root / ".ai/design/sample.md"
        self.content = "\n".join(checker.MAIN_HEADINGS)
        self.content = self.content.replace("### 2.5 设计覆盖矩阵", """### 2.5 设计覆盖矩阵
| Requirement | Design | Contract | Validation | Impact |
| --- | --- | --- | --- | --- |
| REQ-1 | §4 | none | actual project command | src/job.py |
""")
        self.content = self.content.replace("### 4.2 交付端范围", """### 4.2 交付端范围
| 模块 ID | 文档 | 状态 |
| --- | --- | --- |
| processor | processor.md | 适用 |
""")
        self.content = self.content.replace("### 4.3 跨端契约", "### 4.3 跨端契约\n不适用：独立处理器，不消费公共契约。")
        self.content += """
| 文件 | 操作 | 说明 | 来源 |
| --- | --- | --- | --- |
| src/job.py | CREATE | existing src | processor |
"""
        write(self.main, self.content)
        self.module = self.main.with_suffix("") / "processor.md"
        write(self.module, """# Processor
## 8. 文件影响范围
| 文件 | 操作 | 说明 |
| --- | --- | --- |
| src/job.py | CREATE | existing src |
""")
        self.state = self.module.parent / ".state.json"
        self.valid_state = dict(status="complete", applicable_stacks=["processor"], completed_stacks=["processor"], failed_stack=None)
        write(self.state, json.dumps(self.valid_state))

    def codes(self, complete=False):
        return {f.code for f in checker.validate(self.main, self.root, complete)}

    def test_custom_module_and_complete_state(self):
        self.assertEqual(self.codes(True), set())
        self.assertEqual(checker.design_documents(self.main), [self.main, self.module])

    def test_module_named_main_still_aggregates_separate_document(self):
        write(self.main, self.content.replace("processor", "main"))
        write(self.module.parent / "main.md", self.module.read_text(encoding="utf-8").replace("src/job.py", "src/other.py"))
        self.assertIn("IMPACT_NOT_AGGREGATED", self.codes())

    def test_small_project_can_keep_design_in_main(self):
        write(self.main, self.content.replace("processor.md", "main"))
        self.assertEqual(self.codes(True), set())
        self.assertEqual(checker.design_documents(self.main), [self.main])

    def test_missing_module_and_unaggregated_impacts(self):
        self.module.unlink()
        self.assertIn("MODULE_DOC_MISSING", self.codes())
        write(self.module, """## 8. 文件影响范围
| 文件 | 操作 |
| --- | --- |
| src/other.py | CREATE |
""")
        self.assertIn("IMPACT_NOT_AGGREGATED", self.codes())

    def test_invalid_scope_is_rejected(self):
        for row in ("| ../escape | ../escape.md | 适用 |", "| processor | processor.md | 待定 |",
                    "| processor | processor.md | 适用 |\n| processor | main | 适用 |"):
            with self.subTest(row=row):
                write(self.main, self.content.replace("| processor | processor.md | 适用 |", row))
                self.assertIn("DELIVERY_SCOPE_INVALID", self.codes())

    def test_state_mismatch_and_malformed_json_are_rejected(self):
        for state in ([], {}, dict(self.valid_state, completed_stacks=[]), dict(self.valid_state, applicable_stacks=[False]),
                      dict(self.valid_state, failed_stack="processor"), dict(self.valid_state, status="in_progress")):
            with self.subTest(state=state):
                write(self.state, json.dumps(state))
                self.assertTrue(self.codes(True))
        write(self.state, "{broken")
        self.assertIn("DESIGN_STATE_INVALID", self.codes(True))

    def test_paths_and_skill_directory_exception(self):
        self.assertTrue(checker.validate_path(self.root, self.main, "../outside.py", "CREATE"))
        self.assertTrue(checker.validate_path(self.root, self.main, "absent/job.py", "CREATE"))
        self.assertTrue(checker.validate_path(self.root, self.main, "src/missing.py", "DELETE"))
        self.assertEqual(checker.validate_path(self.root, self.main, ".claude/skills/new/SKILL.md", "CREATE"), [])

    def test_cli_json_and_missing_source_failure(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = checker.main([str(self.main), "--repo-root", str(self.root), "--require-complete", "--json"])
        result = json.loads(output.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(len(result["design_documents"]), 2)
        self.main.unlink()
        self.assertIn("DESIGN_DOC_MISSING", self.codes(True))



BACKEND = """
# Backend
## 4. API 接口设计
### 4.1 接口清单
| Operation ID | 方法 | 路径 | 用途 | 权限/身份 | 调用方 |
|---|---|---|---|---|---|
| createExport | POST | /api/exports | create | user | frontend |
## 9. 详细设计
## 12. 文件影响范围（后端文件）
| 文件 | 操作 | 说明 |
|---|---|---|
| src/new.rs | CREATE | adjacent to src/lib.rs |
"""

PI_MAIN = """
# Sample pi 技术设计（主文档）
## 1. 需求概述
## 2. 需求来源
### 2.4 决策追踪
### 2.5 设计覆盖矩阵
| Requirement / Story ID | 设计落点 | 契约/组件 | 测试与验收 | 文件影响 |
|---|---|---|---|---|
| REQ-001 | pi §4 | summarize_tests | npm run test:run | extensions/summarize-tests.ts |
## 3. 现有实现分析
## 4. 总体方案
### 4.2 交付端范围
| 端 | 分端设计文档 | 状态 |
|---|---|---|
| backend | backend.md | 不适用（无后端） |
| pi | pi.md | 适用 |
### 4.3 跨端契约（API 契约摘要）
- 契约源: 不适用：pi 扩展不消费后端 API
## 6. 测试与验收策略
## 7. 风险与验证动作
## 8. 文件影响范围（全量汇总）
| 文件 | 操作 | 说明 | 来源分端 |
|---|---|---|---|
| extensions/summarize-tests.ts | CREATE | 汇总测试结果的工具 | pi |
"""

PI_STACK = """
# pi 分端设计
## 1. 目标与范围
## 2. 需求来源与决策追踪
## 3. 现有实现分析
## 4. 扩展入口与工具契约
## 5. 命令、事件钩子与阻塞语义
## 6. 状态与持久化
## 7. UI 与运行模式
## 8. Provider、MCP、依赖与清单
### 8.1 API 依赖
- 契约源：不适用：无后端
## 9. Skills 交付（适用时）
## 10. 测试与验收
## 11. 风险与验证动作
## 12. 文件影响范围（pi 文件）
| 文件 | 操作 | 说明 |
|---|---|---|
| extensions/summarize-tests.ts | CREATE | 汇总测试结果的工具 |
"""


class PiDesignTests(unittest.TestCase):
    def make_pi_design(self, root: Path, stack_content: str = PI_STACK) -> Path:
        (root / "extensions").mkdir(parents=True, exist_ok=True)
        main = root / ".ai/design/sample.md"
        write(main, PI_MAIN)
        write(main.with_suffix("") / "pi.md", stack_content)
        return main

    def test_pi_only_design_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            main = self.make_pi_design(root)
            self.assertEqual(checker.validate(main, root), [])
            self.assertIn(main.with_suffix("") / "pi.md", checker.design_documents(main))

    def test_first_project_skill_can_create_its_directory_without_a_package(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            main = self.make_pi_design(root)
            path = ".pi/skills/review/SKILL.md"
            write(main, PI_MAIN.replace("extensions/summarize-tests.ts", path))
            write(main.with_suffix("") / "pi.md", PI_STACK.replace("extensions/summarize-tests.ts", path))
            self.assertFalse((root / "package.json").exists())
            self.assertFalse((root / ".pi").exists())
            self.assertEqual(checker.validate(main, root), [])

    def test_pi_skill_directory_exception_does_not_allow_other_paths_or_escape(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertEqual(checker.validate_path(root, root / "pi.md", ".pi/skills/review/scripts/run.py", "CREATE"), [])
            for path, code in ((".pi/extensions/new/tool.ts", "CREATE_PARENT_MISSING"), (".pi/skills/../extensions/new.ts", "CREATE_PARENT_MISSING"), (".pi/skills/../../../outside/SKILL.md", "IMPACT_PATH_OUTSIDE_REPO")):
                self.assertIn(code, {f.code for f in checker.validate_path(root, root / "pi.md", path, "CREATE")})

    def test_pi_missing_heading_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            broken = PI_STACK.replace("## 4. 扩展入口与工具契约", "## 4. 工具")
            main = self.make_pi_design(root, broken)
            self.assertIn("STACK_HEADING_MISSING", {f.code for f in checker.validate(main, root)})

    def test_pi_impact_rows_must_aggregate_into_main(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            main = self.make_pi_design(root, PI_STACK.replace("extensions/summarize-tests.ts", "extensions/other.ts"))
            self.assertIn("IMPACT_NOT_AGGREGATED", {f.code for f in checker.validate(main, root)})

    def test_pi_api_dependency_is_checked_against_backend_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "src").mkdir()
            (root / "src/lib.rs").write_text("", encoding="utf-8")
            main = self.make_pi_design(root)
            write(
                main,
                PI_MAIN.replace("| backend | backend.md | 不适用（无后端） |", "| backend | backend.md | 适用 |")
                .replace(
                    "- 契约源: 不适用：pi 扩展不消费后端 API",
                    "| Operation ID | 方法 | 路径 | 用途 | 调用方 |\n|---|---|---|---|---|\n| createExport | POST | /api/exports | create | pi |",
                )
                + "| src/new.rs | CREATE | adjacent to src/lib.rs | backend |\n",
            )
            write(main.with_suffix("") / "backend.md", BACKEND)
            dependency = (
                "| Operation ID | 方法 | 路径 | 使用的请求字段 | 使用的响应字段 | 用途 |\n"
                "|---|---|---|---|---|---|\n"
                "| createExport | POST | /api/exports | format | id | 汇总导出 |"
            )
            stack = PI_STACK.replace("- 契约源：不适用：无后端", dependency)
            write(main.with_suffix("") / "pi.md", stack)
            self.assertEqual(checker.validate(main, root), [])
            write(main.with_suffix("") / "pi.md", stack.replace("/api/exports | format", "/api/wrong | format"))
            self.assertIn("CONTRACT_SIGNATURE_MISMATCH", {f.code for f in checker.validate(main, root)})


if __name__ == "__main__":
    unittest.main()
