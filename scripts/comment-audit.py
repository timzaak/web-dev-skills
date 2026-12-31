#!/usr/bin/env python
"""Pre-screen comments in uncommitted changes for /t-push arbitration.

Read-only. Emits a JSON candidate list; deletion decisions stay with the AI
per protocols/code-comment-contract.md. Every added comment that hits no hard
keep marker surfaces as review-candidate (long, duplicated and doc comments
included) — density only prioritizes, it never gates visibility. Summary and
density counts always describe the full audit; --categories and --summary only
trim what gets printed.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from lib.cli import require_executable, run_cmd
from lib.paths import REPO_ROOT

SLASH_LINE_EXTS = {
    ".rs", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte",
    ".dart", ".kt", ".kts", ".swift", ".go", ".java", ".c", ".h", ".cpp",
    ".hpp", ".cc", ".cs", ".php",
}
HASH_LINE_EXTS = {".py", ".pyi", ".sh", ".bash", ".zsh", ".graphql", ".gql", ".rb", ".toml", ".yaml", ".yml"}
BLOCK_EXTS = {".css", ".scss", ".less"}
JS_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
SOURCE_EXTS = SLASH_LINE_EXTS | HASH_LINE_EXTS | BLOCK_EXTS
MIN_DENSITY_COMMENTS = 3
CATEGORIES = ("remove-candidate", "review-candidate", "likely-keep")

WORKFLOW_REF = re.compile(r"\.ai/(?:design|task|user-stories)")
NARRATION = re.compile(
    r"(?:\bnow (?:uses?|handles?|calls?)\b|\bpreviously\b|\bchanged from\b"
    r"|\bmoved (?:from|to)\b|\brenam(?:e|ed)\b|\bprevious (?:approach|version|implementation)\b"
    r"|\bas requested\b|\bper (?:discussion|design doc|task)\b"
    r"|\bnewly (?:added|created|introduced)\b"
    r"|新增|改为|改用|原先|原来的|重构后|本次(?:变更|修改|新增)|不再使用|暂时|临时)",
    re.IGNORECASE,
)
BANNER = re.compile(r"(?:^[-=]{3,}|[-=]{3,}$|[-=]{4,}|#{4,}|~{3,})")
KEEP_LICENSE = re.compile(r"\b(?:copyright|spdx|@?license)\b", re.IGNORECASE)
KEEP_LINT = re.compile(
    r"(?:prettier-ignore|rustfmt::skip|pragma once|coverage:|cspell:)",
    re.IGNORECASE,
)
SUPPRESSION = re.compile(
    r"(?:eslint-disable|stylelint-disable|@ts-ignore|@ts-expect-error|noinspection|noqa)",
    re.IGNORECASE,
)
KEEP_TODO = re.compile(r"\b(?:TODO|FIXME)\s*\(")
KEEP_TRACE = re.compile(r"\bUS[-_]?\d+\b|\buser[- ]?stor(?:y|ies)\b", re.IGNORECASE)
HUNK_NEW = re.compile(r"\+(\d+)(?:,\d+)? @@")

LONG_BLOCK_LINES = 4
TRACE_KEEP_MAX_BLOCK = 2
DUP_MIN_CHARS = 30
RESTATES_MIN_WORDS = 4
RESTATES_MIN_OVERLAP = 0.5
DOC_RESTATES_PREFIX = re.compile(
    r"^(?:whether|check if|checks if|returns? whether|get|set)\b", re.IGNORECASE
)
STOPWORDS = {
    "the", "a", "an", "of", "for", "to", "in", "on", "at", "by", "as", "is",
    "are", "be", "this", "that", "these", "those", "with", "from", "and",
    "or", "not", "but", "when", "if", "then", "else", "it", "its", "into",
    "over", "under", "out", "up", "down",
}
DECL_KEYWORDS = {
    "export", "function", "const", "let", "var", "return", "interface",
    "type", "class", "def", "fn", "pub", "public", "private", "protected",
    "static", "async", "await", "new", "import", "from", "string", "number",
    "boolean", "void", "true", "false", "null", "undefined",
}


def git(*args: str, capture: bool = False):
    git_bin = require_executable("git")
    return run_cmd([git_bin, *args], cwd=REPO_ROOT, capture=capture)


def ensure_success(result, message: str) -> None:
    if result.returncode != 0:
        raise RuntimeError(message)


def split_z_output(text: str) -> list[str]:
    return [item for item in text.split("\0") if item]


def changed_files() -> tuple[list[str], set[str]]:
    tracked = git("diff", "--name-only", "-z", "HEAD", capture=True)
    ensure_success(tracked, "Unable to inspect tracked git changes.")
    untracked = git("ls-files", "--others", "--exclude-standard", "-z", capture=True)
    ensure_success(untracked, "Unable to inspect untracked git files.")
    tracked_paths = split_z_output(tracked.stdout)
    untracked_paths = set(split_z_output(untracked.stdout))
    files = sorted(set(tracked_paths) | untracked_paths)
    return [path.replace("\\", "/") for path in files], untracked_paths


def added_lines_from_diff(path: str) -> dict[int, str]:
    result = git("diff", "-U0", "HEAD", "--", path, capture=True)
    ensure_success(result, f"Unable to diff: {path}")
    added: dict[int, str] = {}
    new_start = 0
    in_hunk = False
    for line in result.stdout.splitlines():
        if line.startswith("@@"):
            match = HUNK_NEW.search(line)
            new_start = int(match.group(1)) if match else 0
            in_hunk = True
        elif in_hunk and line.startswith("+") and not line.startswith("+++"):
            added[new_start] = line[1:]
            new_start += 1
    return added


def read_file_lines(path: str) -> list[str]:
    target = REPO_ROOT / path
    if not target.is_file():
        return []
    return target.read_text(encoding="utf-8", errors="replace").splitlines()


def comment_kind(ext: str, line: str) -> str | None:
    stripped = line.lstrip()
    if ext in SLASH_LINE_EXTS:
        if stripped.startswith(("///", "//!")):
            return "doc"
        if stripped.startswith("//"):
            return "line"
        if ext in JS_EXTS:
            if stripped.startswith(("/**", "*")):
                return None if stripped in {"/**", "*", "*/"} else "doc"
            if stripped.startswith("/*"):
                return "block"
    elif ext in HASH_LINE_EXTS:
        if stripped.startswith("#"):
            return "line"
    elif ext in BLOCK_EXTS:
        if stripped.startswith("/**"):
            return "doc"
        if stripped.startswith("/*") or stripped.startswith("*"):
            return "block"
    if ext == ".py" and stripped.startswith(('"""', "'''")):
        return "doc"
    return None


def comment_text(kind: str, line: str) -> str:
    stripped = line.lstrip()
    if kind == "line":
        return stripped.lstrip("/#").strip()
    if kind in {"doc", "block"}:
        return stripped.lstrip("/*").rstrip("*/").lstrip("*").strip()
    return stripped


def prohibition_signal(text: str) -> str | None:
    if WORKFLOW_REF.search(text):
        return "workflow-ref"
    if NARRATION.search(text):
        return "change-narration"
    if BANNER.search(text):
        return "section-banner"
    return None


def keep_marker(text: str, line_no: int) -> str | None:
    if line_no <= 10 and KEEP_LICENSE.search(text):
        return "license-header"
    if KEEP_LINT.search(text):
        return "lint-directive"
    if KEEP_TRACE.search(text):
        return "traceability"
    if KEEP_TODO.search(text):
        return "todo"
    return None


def classify(text: str, kind: str, line_no: int, block_len: int) -> tuple[str, list[str]]:
    workflow = WORKFLOW_REF.search(text)
    if SUPPRESSION.search(text) and not workflow:
        return "review-candidate", ["suppression"]
    keep = keep_marker(text, line_no)
    if keep and not workflow:
        if keep == "traceability" and block_len > TRACE_KEEP_MAX_BLOCK:
            return "review-candidate", ["traceability", "long-block"]
        return "likely-keep", [keep]
    prohibition = prohibition_signal(text)
    if prohibition:
        return "remove-candidate", [prohibition]
    signals = []
    if kind == "doc":
        signals.append("doc")
    if block_len >= LONG_BLOCK_LINES:
        signals.append("long-block")
    return "review-candidate", signals


def comment_blocks(added_kinds: dict[int, str]) -> dict[int, list[int]]:
    blocks: dict[int, list[int]] = {}
    current: list[int] = []
    for line_no in sorted(added_kinds):
        if current and line_no == current[-1] + 1:
            current.append(line_no)
        else:
            current = [line_no]
        blocks[line_no] = current
    return blocks


def normalized_text(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def _matches_token(word: str, token: str) -> bool:
    if word == token:
        return True
    return len(word) >= 4 and len(token) >= 4 and (word.startswith(token) or token.startswith(word))


def doc_restates_declaration(text: str, code_line: str) -> bool:
    if DOC_RESTATES_PREFIX.search(text):
        return True
    words = [
        token for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) >= 3 and token not in STOPWORDS
    ]
    if len(words) < RESTATES_MIN_WORDS:
        return False
    tokens = set()
    for identifier in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", code_line):
        for part in re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", identifier).lower().split("_"):
            if len(part) >= 3 and part not in DECL_KEYWORDS:
                tokens.add(part)
    if not tokens:
        return False
    hits = sum(1 for word in words if any(_matches_token(word, token) for token in tokens))
    return hits / len(words) >= RESTATES_MIN_OVERLAP


def audit(density_threshold: float) -> dict:
    files, untracked = changed_files()
    findings: list[dict] = []
    density_report: list[dict] = []
    added_comment_total = 0

    for path in files:
        ext = Path(path).suffix.lower()
        if ext not in SOURCE_EXTS:
            continue
        disk_lines = read_file_lines(path)
        if not disk_lines and path not in untracked:
            continue
        if path in untracked:
            added = {i + 1: text for i, text in enumerate(disk_lines)}
        else:
            added = added_lines_from_diff(path)
        existing = {i + 1: text for i, text in enumerate(disk_lines) if (i + 1) not in added}

        added_kinds: dict[int, str] = {}
        added_code = 0
        for line_no, text in added.items():
            kind = comment_kind(ext, text)
            if kind:
                added_kinds[line_no] = kind
            elif text.strip():
                added_code += 1

        added_comment_total += len(added_kinds)
        blocks = comment_blocks(added_kinds)
        for line_no, text in sorted(added.items()):
            kind = added_kinds.get(line_no)
            if not kind:
                continue
            body = comment_text(kind, text)
            category, signals = classify(body, kind, line_no, len(blocks[line_no]))
            if category == "review-candidate" and kind == "doc" and len(blocks[line_no]) == 1:
                code_after = ""
                for candidate in disk_lines[line_no:line_no + 5]:
                    if comment_kind(ext, candidate):
                        continue
                    if candidate.strip():
                        code_after = candidate
                        break
                if code_after and doc_restates_declaration(body, code_after):
                    signals.append("restates-declaration")
            findings.append(
                {"file": path, "line": line_no, "text": body, "scope": "added",
                 "category": category, "signals": signals}
            )

        comments = len(added_kinds)
        ratio = round(comments / added_code, 2) if added_code else (1.0 if comments else 0.0)
        flagged = comments >= MIN_DENSITY_COMMENTS and ratio >= density_threshold
        if comments:
            density_report.append(
                {"file": path, "added_comments": comments, "added_code": added_code,
                 "ratio": ratio, "flagged": flagged}
            )

        for line_no, text in sorted(existing.items()):
            kind = comment_kind(ext, text)
            if not kind:
                continue
            body = comment_text(kind, text)
            signal = prohibition_signal(body)
            if signal:
                findings.append(
                    {"file": path, "line": line_no, "text": body, "scope": "existing",
                     "category": "remove-candidate", "signals": [signal]}
                )

    seen_norms: set[str] = set()
    for finding in findings:
        if finding["scope"] != "added":
            continue
        norm = normalized_text(finding["text"])
        if len(norm) < DUP_MIN_CHARS:
            continue
        if norm in seen_norms and finding["category"] == "review-candidate":
            finding["signals"].append("duplicated-comment")
        else:
            seen_norms.add(norm)

    remove_candidates = sum(1 for f in findings if f["category"] == "remove-candidate")
    existing_violations = sum(1 for f in findings if f["scope"] == "existing")
    return {
        "summary": {
            "changed_source_files": len(density_report),
            "added_comment_lines": added_comment_total,
            "remove_candidates": remove_candidates,
            "review_candidates": sum(1 for f in findings if f["category"] == "review-candidate"),
            "existing_violations": existing_violations,
            "density_flagged_files": sum(1 for d in density_report if d["flagged"]),
        },
        "findings": findings,
        "density": density_report,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--density-threshold", type=float, default=0.2,
                        help="Flag files whose added-comment/added-code ratio reaches this value.")
    parser.add_argument("--categories", default=None,
                        help="Only emit findings in these categories (comma-separated:"
                             " remove-candidate, review-candidate, likely-keep).")
    parser.add_argument("--summary", action="store_true",
                        help="Only emit the summary counts, not findings or density.")
    args = parser.parse_args(argv)

    categories = None
    if args.categories is not None:
        requested = [item.strip() for item in args.categories.split(",") if item.strip()]
        unknown = [item for item in requested if item not in CATEGORIES]
        if not requested or unknown:
            print(f"comment-audit: invalid --categories '{args.categories}';"
                  f" allowed: {', '.join(CATEGORIES)}", file=sys.stderr)
            return 2
        categories = requested

    try:
        report = audit(args.density_threshold)
    except RuntimeError as error:
        print(f"comment-audit: {error}", file=sys.stderr)
        return 1
    if categories is not None:
        report["findings"] = [finding for finding in report["findings"] if finding["category"] in categories]
    if args.summary:
        report = {"summary": report["summary"]}
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
