#!/usr/bin/env python3
"""Scan published PRD markdown for prohibited implementation detail and length overflow.

The mechanical pattern set is derived from the "明确禁止项" section of
guides/product/prd.md and the operational patterns of protocols/prd-check-rubric.md.
Only patterns that can be judged deterministically live here; contextual
violations (table/field names, event enumerations, error-code tables) stay with
LLM-side checks guided by those documents.

Severity:
- hard: structural violations (endpoints, DDL, code blocks, .ai/ paths) that
  must be rewritten before the publish gate passes.
- review: term-based matches that may be false positives and are adjudicated
  by the caller (progress/status vocabulary, historical-change vocabulary,
  length overflow).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_MAX_LINES = 300

# (type, severity, compiled pattern). Line-anchored scanning only; code-block
# detection needs fence state and is handled separately in scan().
LINE_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("endpoint", "hard", re.compile(r"\b(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+/")),
    ("ddl", "hard", re.compile(r"\b(?:CREATE|ALTER|DROP)\s+(?:TABLE|INDEX|COLUMN)\b", re.IGNORECASE)),
    ("ai-path", "hard", re.compile(r"\.ai/[a-z][\w-]*/")),
    ("progress-status", "review", re.compile(r"当前实现状态|完成比例|实现进度|已完成清单|未完成清单|已实现状态")),
    ("history-term", "review", re.compile(r"已废弃|旧系统|重设计前|架构迁移说明|历史版本中|本次改造|本轮交付")),
]

# Fenced code blocks carry implementation detail; diagrams stay allowed.
ALLOWED_FENCE_LANGS = {"mermaid"}
FENCE_OPEN = re.compile(r"^(\s*)```([\w+-]*)")


def scan(source: str, content: str) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    lines = content.splitlines()
    in_fence = False
    for line_number, line in enumerate(lines, start=1):
        fence = FENCE_OPEN.match(line)
        if fence:
            if not in_fence:
                lang = fence.group(2).lower()
                if lang and lang not in ALLOWED_FENCE_LANGS:
                    findings.append(
                        {
                            "source": source,
                            "line": line_number,
                            "type": "code-block",
                            "severity": "hard",
                            "text": line.strip(),
                        }
                    )
                in_fence = True
            else:
                in_fence = False
            continue
        if in_fence:
            continue
        for finding_type, severity, pattern in LINE_PATTERNS:
            if pattern.search(line):
                findings.append(
                    {
                        "source": source,
                        "line": line_number,
                        "type": finding_type,
                        "severity": severity,
                        "text": line.strip(),
                    }
                )
    return findings


def check_length(source: str, content: str, max_lines: int) -> list[dict[str, object]]:
    count = len(content.splitlines())
    if count <= max_lines:
        return []
    return [
        {
            "source": source,
            "line": count,
            "type": "length",
            "severity": "review",
            "text": f"{count} lines exceeds soft limit {max_lines}",
        }
    ]


def read_text(path: str) -> tuple[str, str]:
    if path == "-":
        return "<stdin>", sys.stdin.read()
    artifact = Path(path)
    return str(artifact), artifact.read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Detect prohibited implementation detail and length overflow in published PRDs."
    )
    parser.add_argument("artifacts", nargs="+", help="Markdown paths, or - for stdin")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument(
        "--max-lines",
        type=int,
        default=DEFAULT_MAX_LINES,
        help=f"Soft per-document line limit (default {DEFAULT_MAX_LINES}); 0 disables",
    )
    args = parser.parse_args()

    findings: list[dict[str, object]] = []
    errors: list[dict[str, str]] = []
    for artifact in args.artifacts:
        try:
            source, content = read_text(artifact)
            findings.extend(scan(source, content))
            if args.max_lines > 0:
                findings.extend(check_length(source, content, args.max_lines))
        except (OSError, UnicodeError) as exc:
            errors.append({"source": artifact, "error": str(exc)})

    hard = [f for f in findings if f["severity"] == "hard"]
    status = "blocked" if hard or errors else ("review" if findings else "closed")
    result = {
        "status": status,
        "hard_count": len(hard),
        "review_count": len(findings) - len(hard),
        "findings": findings,
        "errors": errors,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for finding in findings:
            print(
                f"{finding['source']}:{finding['line']}: [{finding['severity']}] "
                f"{finding['type']}: {finding['text']}"
            )
        for error in errors:
            print(f"{error['source']}: {error['error']}", file=sys.stderr)
        if not findings and not errors:
            print("PRD boundary scan passed.")

    return 1 if findings or errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
