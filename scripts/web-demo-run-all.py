#!/usr/bin/env python3
"""
Discovery + fail-stop auto-advance + reporting helper for batch Demo E2E runs.

The batch loop lives in the `run` subcommand: it advances file by file
(checkpoint -> fast full-file run -> record), stops at the first failing file
so the main session can take over the repair, and resumes from the next file
once the repaired result is recorded via `record`. It never skips past a
failure and never spawns nested AI CLI subprocesses; the diagnose -> fix ->
rerun repair cycle and the demo-environment restart stay in the main session,
driven by the `/t-tool t-web-demo-run-all` skill.

Batch state transitions and persistence are shared with
`flutter-demo-run-all.py` through `lib/batch_state.py`.

Subcommands:
  discover [continue] [--filter-file F] [--report-prefix P]
      Enumerate non-live demo test files. In fresh mode, write the initial
      batch JSON payload. In continue mode, read the latest batch JSON and
      compute the resume index. Prints a single JSON line on stdout that the
      skill consumes (discovered_files, batch_run_id, json_report, md_report,
      resume_index, resumed_from).

  run [--json <path>] [--cleanup-hook <path>] [--runner-arg <arg>]... [--verbose]
      Fail-stop auto-advance over the discovered files of a running batch
      (default: the latest one for --report-prefix). Each file is checkpointed,
      run once in fast mode via web-demo-test-runner.py, and recorded as
      passed. On the first test failure the checkpoint is kept and the script
      exits 3 after printing a stop JSON line (test_file/run_id/logs/error);
      repair in the main session, `record` the outcome, then re-run `run` to
      continue. Runner startup errors and cleanup-hook failures block (exit 4,
      last_error recorded). When every file is recorded, the batch is
      finalized automatically (exit 0 all passed, 1 with failures).

  finalize --json <path>
      Read the batch JSON written/updated by the skill, render the Markdown
      report from its entries, set batch_status=completed, and write both
      files back.

  checkpoint --json <path> --index N
      Mark one discovered file as current without rewriting JSON in the main
      session.

  record --json <path> --status passed|failed [...]
      Append the current file's compact result and advance the checkpoint.

  block --json <path> --error <message>
      Preserve the current checkpoint and record a blocking environment error.

  (no subcommand)
      Print guidance. Direct batch execution must go through a Demo run-all skill.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from lib.batch_state import (
    QUALITY_DIR,
    BatchError,
    complete,
    discovered_files,
    display_now,
    ensure_quality_dir,
    latest_report,
    latest_running_report,
    load_report,
    record_result,
    resolve_report_path,
    save_report,
    start_file,
    tally,
    total_duration,
)
from lib.paths import REPO_ROOT, SCRIPTS_DIR

# Configure UTF-8 encoding for Windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

E2E_DIR = REPO_ROOT / "demo" / "e2e"
EXCLUDED_DIR_NAMES = {"fixtures", "templates", "verification", "live"}


@dataclass
class RunEntry:
    test_file: str
    status: str
    exit_code: int
    duration: float
    run_id: str
    logs: str
    summary: dict[str, object]
    error: str = ""
    fixed: bool = False


def parse_boolish(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() == "true"
    return False


def discover_test_files(*, filter_file: Path | None = None) -> list[Path]:
    all_files: list[Path] = []
    for path in sorted(E2E_DIR.rglob("*.e2e.ts")):
        rel = path.relative_to(E2E_DIR)
        if any(part in EXCLUDED_DIR_NAMES for part in rel.parts):
            continue
        if "test-" in path.name:
            continue
        all_files.append(path)

    if filter_file is None:
        return all_files

    filter_path = filter_file if filter_file.is_absolute() else REPO_ROOT / filter_file
    if not filter_path.exists():
        raise FileNotFoundError(f"Filter file not found: {filter_path}")

    wanted: set[str] = set()
    for line in filter_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        wanted.add(stripped)

    return [
        path
        for path in all_files
        if path.relative_to(E2E_DIR).as_posix() in wanted
    ]


def determine_resume_index(payload: dict[str, object]) -> int:
    discovered = discovered_files(payload)
    entries = payload.get("entries")
    if not isinstance(entries, list):
        raise ValueError("Latest batch report does not contain entries")

    if payload.get("batch_status") != "running":
        raise ValueError("Latest batch is not running and cannot be continued")

    completed_files: list[str] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Latest batch report contains a non-object entry")
        test_file = str(entry.get("test_file", ""))
        if not test_file:
            raise ValueError("Latest batch report contains an entry without test_file")
        completed_files.append(test_file)

    expected_prefix = discovered[:len(completed_files)]
    if completed_files != expected_prefix:
        raise ValueError("Latest batch entries are not a completed prefix of discovered_files")

    current_file = payload.get("current_file")
    if isinstance(current_file, str) and current_file:
        try:
            resume_index = discovered.index(current_file)
        except ValueError as exc:
            raise ValueError(f"current_file not found in discovered_files: {current_file}") from exc
        if resume_index != len(entries):
            raise ValueError("current_file does not immediately follow the completed entries")
        return resume_index

    current_index = payload.get("current_index", len(entries))
    if not isinstance(current_index, int) or isinstance(current_index, bool):
        raise ValueError("Latest batch report contains an invalid current_index")
    if current_index != len(entries):
        raise ValueError("current_index does not match the completed entry count")
    return current_index


def build_fresh_payload(
    *,
    report_prefix: str,
    test_files: list[Path],
    json_report_path: Path,
    md_report_path: Path,
) -> dict[str, object]:
    return {
        "generated_at": display_now(),
        "updated_at": display_now(),
        "report_prefix": report_prefix,
        "batch_status": "running",
        "invocation": "fresh",
        "total_duration": 0.0,
        "total_files": len(test_files),
        "passed_files": 0,
        "failed_files": 0,
        "current_index": 0,
        "current_file": "",
        "discovered_files": [path.relative_to(REPO_ROOT).as_posix() for path in test_files],
        "entries": [],
        "json_report": json_report_path.relative_to(REPO_ROOT).as_posix(),
        "markdown_report": md_report_path.relative_to(REPO_ROOT).as_posix(),
        "started_at": display_now(),
    }


def restore_payload_for_continue(
    *,
    report_prefix: str,
) -> tuple[dict[str, object], Path, Path, list[Path], int]:
    json_report_path = latest_report(report_prefix)
    if json_report_path is None:
        raise ValueError(f"No previous {report_prefix} JSON report found")

    payload = load_report(json_report_path)
    discovered = discovered_files(payload)
    resume_index = determine_resume_index(payload)

    if resume_index >= len(discovered):
        raise ValueError("Latest batch has nothing left to continue")

    md_value = payload.get("markdown_report")
    if not isinstance(md_value, str) or not md_value:
        md_report_path = json_report_path.with_suffix(".md")
    else:
        md_report_path = REPO_ROOT / md_value.replace("/", "\\")

    test_files = [REPO_ROOT / rel_path.replace("/", "\\") for rel_path in discovered]
    missing = [path.relative_to(REPO_ROOT).as_posix() for path in test_files if not path.exists()]
    if missing:
        raise ValueError(f"Cannot continue because test files no longer exist: {', '.join(missing)}")

    entries = payload.get("entries")
    if not isinstance(entries, list):
        raise ValueError("Latest batch report does not contain entries")

    payload["entries"] = entries
    payload["batch_status"] = "running"
    payload["invocation"] = "continue"
    payload["current_index"] = resume_index
    payload["current_file"] = discovered[resume_index]
    payload["total_files"] = len(discovered)
    payload["passed_files"], payload["failed_files"] = tally(entries)
    return payload, json_report_path, md_report_path, test_files, resume_index


def build_markdown_report(
    *,
    generated_at: str,
    total_duration: float,
    entries: list[RunEntry],
    json_report_path: Path,
) -> str:
    total = len(entries)
    passed = sum(1 for entry in entries if entry.status == "passed" and not entry.fixed)
    fixed = sum(1 for entry in entries if entry.fixed)
    failed = sum(1 for entry in entries if entry.status == "failed" and not entry.fixed)
    pass_rate = 0.0 if total == 0 else round(((passed + fixed) / total) * 100, 1)

    lines = [
        "# Web Demo Run All Report",
        "",
        f"- Generated at: {generated_at}",
        f"- Total files: {total}",
        f"- Passed: {passed}",
        f"- Fixed: {fixed}",
        f"- Failed: {failed}",
        f"- Pass rate: {pass_rate}%",
        f"- Total duration: {round(total_duration, 1)}s",
        f"- JSON summary: `{json_report_path.relative_to(REPO_ROOT).as_posix()}`",
        "",
        "## File Results",
        "",
        "| File | Status | Duration | Exit Code | Logs |",
        "| --- | --- | ---: | ---: | --- |",
    ]

    for entry in entries:
        if entry.status == "passed" and not entry.fixed:
            status_icon = "PASS"
        elif entry.fixed:
            status_icon = "FIXED"
        else:
            status_icon = "FAIL"
        logs = f"`{entry.logs}`" if entry.logs else "-"
        lines.append(
            f"| `{entry.test_file}` | {status_icon} | {entry.duration}s | {entry.exit_code} | {logs} |"
        )

    fixed_entries = [entry for entry in entries if entry.fixed]
    if fixed_entries:
        lines.extend(["", "## Fixed Files", ""])
        lines.append("The following files initially failed but were successfully fixed:")
        lines.append("")
        for entry in fixed_entries:
            lines.append(f"- `{entry.test_file}`")
            if entry.logs:
                lines.append(f"  - logs: `{entry.logs}`")

    failed_entries = [entry for entry in entries if entry.status == "failed" and not entry.fixed]
    lines.extend(["", "## Unfixed Files", ""])
    if not failed_entries:
        lines.append("None. All tests passed or were successfully fixed.")
    else:
        for entry in failed_entries:
            lines.append(f"- `{entry.test_file}`")
            if entry.error:
                lines.append(f"  - error: {entry.error}")
            if entry.logs:
                lines.append(f"  - logs: `{entry.logs}`")

    lines.extend([
        "",
        "## Suggested Next Step",
        "",
    ])

    if failed_entries:
        lines.extend([
            "For unfixed files, review the error details above. Consider:",
            "1. Running individual tests with verbose logging: `/t-tool t-web-demo-run [file]`",
            "2. Checking the logs for specific failure patterns",
            "3. Manual investigation or targeted fixes based on error messages",
        ])
    else:
        lines.append("All tests passed or were automatically fixed. No manual intervention needed.")

    return "\n".join(lines) + "\n"


def print_json_stdout(payload: dict[str, object]) -> None:
    """Print a single JSON line on stdout for the skill to parse."""
    print(json.dumps(payload, ensure_ascii=False))


# --------------------------------------------------------------------------- #
# Subcommand: discover
# --------------------------------------------------------------------------- #

def cmd_discover(args: argparse.Namespace) -> int:
    try:
        test_files = discover_test_files(filter_file=args.filter_file)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}")
        return 1
    if not test_files:
        print("ERROR: No demo test files found")
        return 1

    ensure_quality_dir()
    is_continue = args.continue_flag

    if is_continue:
        try:
            payload, json_report_path, md_report_path, test_files, resume_index = restore_payload_for_continue(
                report_prefix=args.report_prefix,
            )
        except ValueError as exc:
            print(f"ERROR: {exc}")
            return 1
        save_report(json_report_path, payload)
        batch_run_id = Path(str(json_report_path.stem)).name
        resumed_from = test_files[resume_index].relative_to(REPO_ROOT).as_posix()
    else:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        json_report_path = QUALITY_DIR / f"{args.report_prefix}-{timestamp}.json"
        md_report_path = QUALITY_DIR / f"{args.report_prefix}-{timestamp}.md"
        payload = build_fresh_payload(
            report_prefix=args.report_prefix,
            test_files=test_files,
            json_report_path=json_report_path,
            md_report_path=md_report_path,
        )
        save_report(json_report_path, payload)
        batch_run_id = f"run-all-{timestamp}"
        resume_index = 0
        resumed_from = ""

    discovered_rel = [path.relative_to(REPO_ROOT).as_posix() for path in test_files]
    print_json_stdout({
        "discovered_files": discovered_rel,
        "batch_run_id": batch_run_id,
        "json_report": json_report_path.relative_to(REPO_ROOT).as_posix(),
        "md_report": md_report_path.relative_to(REPO_ROOT).as_posix(),
        "resume_index": resume_index,
        "resumed_from": resumed_from,
        "invocation": "continue" if is_continue else "fresh",
        "total_files": len(discovered_rel),
    })
    return 0


def cmd_checkpoint(args: argparse.Namespace) -> int:
    report_path = resolve_report_path(args.json)
    try:
        payload = load_report(report_path)
        start_file(payload, args.index)
        save_report(report_path, payload)
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


def cmd_record(args: argparse.Namespace) -> int:
    report_path = resolve_report_path(args.json)
    try:
        payload = load_report(report_path)
        record_result(
            payload,
            status=args.status,
            exit_code=args.exit_code,
            duration=args.duration,
            run_id=args.run_id,
            logs=args.logs,
            error=args.error,
            fixed=args.fixed,
        )
        entries = payload["entries"]
        payload["passed_files"], payload["failed_files"] = tally(entries)
        payload["total_duration"] = total_duration(entries)
        save_report(report_path, payload)
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


def cmd_block(args: argparse.Namespace) -> int:
    report_path = resolve_report_path(args.json)
    try:
        payload = load_report(report_path)
        if payload.get("batch_status") != "running" or not payload.get("current_file"):
            raise BatchError("Batch has no active file checkpoint")
        payload["last_error"] = args.error
        save_report(report_path, payload)
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


# --------------------------------------------------------------------------- #
# Subcommand: run (fail-stop auto-advance)
#
# The loop runs tests via web-demo-test-runner.py but never spawns an AI CLI
# and never advances past a failure: the first failing file keeps its
# checkpoint so the main session can repair it (demo-run-repair-contract.md),
# `record` the outcome, and re-run `run` to continue from the next file.
# --------------------------------------------------------------------------- #

EXIT_TEST_FAILURE = 3  # stopped at a failing file; repair handoff
EXIT_BLOCKED = 4       # runner produced no Result line / cleanup hook failed

TEST_RUNNER_NAME = "web-demo-test-runner.py"
RESULT_LINE_PREFIX = "Result:"


def file_slug(rel_path: str) -> str:
    """Stable run-ID slug derived from the full file path (never just the stem)."""
    slug = re.sub(r"[^A-Za-z0-9]+", "-", rel_path.replace("\\", "/"))
    return slug.strip("-").lower()


def resolve_test_runner() -> Path:
    """Script Entry Rules: prefer the project-local runner, else the source one."""
    local_runner = REPO_ROOT / "scripts" / TEST_RUNNER_NAME
    if local_runner.is_file():
        return local_runner
    return SCRIPTS_DIR / TEST_RUNNER_NAME


def parse_result_line(output: str) -> dict[str, object] | None:
    """Return the last `Result: {json}` line of a runner output, or None."""
    for raw_line in reversed(output.splitlines()):
        line = raw_line.strip()
        if not line.startswith(RESULT_LINE_PREFIX):
            continue
        try:
            parsed = json.loads(line[len(RESULT_LINE_PREFIX):].strip())
        except json.JSONDecodeError:
            return None
        if isinstance(parsed, dict):
            return parsed
        return None
    return None


def normalize_result_logs(logs: str) -> str:
    """Runner `logs` is demo/-relative; batch entries need the repo-relative path."""
    logs = logs.replace("\\", "/").strip()
    if logs and not logs.startswith("demo/"):
        return f"demo/{logs}"
    return logs


def execute_test_file(
    test_file: str,
    run_id: str,
    runner_args: list[str],
    verbose: bool,
) -> dict[str, object]:
    """Run one file via the resolved test runner and parse its Result contract.

    Returns {parsed, success, exit_code, duration, run_id, logs, error,
    output_tail}. `parsed=False` means the runner produced no valid Result
    line (startup/crash) and the caller must block instead of judging.
    """
    command = [
        sys.executable,
        str(resolve_test_runner()),
        test_file,
        "--run-id",
        run_id,
        "--mode",
        "fast",
        *runner_args,
    ]
    output_lines: list[str] = []
    try:
        proc = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            output_lines.append(line)
            if verbose:
                print(line, end="")
        exit_code = proc.wait()
    except OSError as exc:
        return {
            "parsed": False,
            "success": False,
            "exit_code": -1,
            "duration": 0.0,
            "run_id": run_id,
            "logs": "",
            "error": f"failed to start test runner: {exc}",
            "output_tail": "",
        }

    output = "".join(output_lines)
    tail = " | ".join(
        stripped for stripped in (line.strip() for line in output_lines[-5:]) if stripped
    )
    result = parse_result_line(output)
    if result is None:
        return {
            "parsed": False,
            "success": False,
            "exit_code": exit_code,
            "duration": 0.0,
            "run_id": run_id,
            "logs": "",
            "error": f"test runner produced no valid Result line (exit {exit_code})",
            "output_tail": tail,
        }

    return {
        "parsed": True,
        "success": str(result.get("success", "false")).lower() == "true",
        "exit_code": int(result.get("exitCode", exit_code)),
        "duration": float(result.get("duration", 0.0) or 0.0),
        "run_id": str(result.get("runId", run_id) or run_id),
        "logs": normalize_result_logs(str(result.get("logs", "") or "")),
        "error": str(result.get("error", "") or ""),
        "output_tail": tail,
    }


def run_cleanup_hook(hook_path: Path) -> tuple[bool, str]:
    """Execute the project-declared between-file cleanup entry (exit 0 = clean)."""
    try:
        result = subprocess.run(
            [sys.executable, str(hook_path)],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    if result.returncode == 0:
        return True, ""
    detail = (result.stderr or result.stdout or "").strip().splitlines()
    tail = " | ".join(detail[-3:])
    return False, f"exit {result.returncode}: {tail}" if tail else f"exit {result.returncode}"


def print_stop_payload(payload: dict[str, object]) -> None:
    """One machine-parsable JSON line on stdout as the run's last output."""
    print_json_stdout(payload)


def cmd_run(args: argparse.Namespace) -> int:
    if args.json is not None:
        report_path = resolve_report_path(args.json)
        if not report_path.exists():
            print(f"ERROR: batch JSON not found: {report_path}")
            return 1
    else:
        report_path = latest_running_report(args.report_prefix)
        if report_path is None:
            print(
                "ERROR: no running batch for prefix "
                f"'{args.report_prefix}'; run `discover` (fresh) or `discover continue` first"
            )
            return 1

    try:
        payload = load_report(report_path)
        discovered = discovered_files(payload)
        entries = payload["entries"]
        if not isinstance(entries, list):
            raise BatchError("batch report does not contain entries")
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1

    if payload.get("batch_status") != "running":
        print(f"ERROR: batch is not running (status: {payload.get('batch_status')})")
        return 1

    total = len(discovered)
    if len(entries) == total:
        print(f"Batch {report_path.stem}: all {total} files recorded; finalizing")
        return finalize_report(report_path)

    try:
        index = determine_resume_index(payload)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1

    cleanup_hook: Path | None = None
    if args.cleanup_hook is not None:
        cleanup_hook = (
            args.cleanup_hook
            if args.cleanup_hook.is_absolute()
            else REPO_ROOT / args.cleanup_hook
        )
        if not cleanup_hook.is_file():
            print(f"ERROR: cleanup hook not found: {cleanup_hook}")
            return 1

    batch_run_id = report_path.stem
    remaining = total - index
    print(
        f"Batch {batch_run_id}: {remaining}/{total} files to run"
        + (f"; cleanup hook: {cleanup_hook.name}" if cleanup_hook else "; cleanup hook: none")
    )

    while index < total:
        test_file = discovered[index]
        start_file(payload, index)
        save_report(report_path, payload)

        run_id = f"{batch_run_id}-{file_slug(test_file)}-initial"
        outcome = execute_test_file(test_file, run_id, list(args.runner_arg or []), args.verbose)

        if not outcome["parsed"]:
            error = str(outcome["error"])
            tail = str(outcome["output_tail"])
            payload["last_error"] = error
            save_report(report_path, payload)
            print(f"[{index + 1}/{total}] BLOCKED {test_file}: {error}")
            if tail:
                print(f"  Runner output tail: {tail}")
            print("  Next: resolve the runner/environment issue, then re-run `run`.")
            print_stop_payload({
                "stopped": True,
                "reason": "runner_error",
                "test_file": test_file,
                "run_id": outcome["run_id"],
                "error": error,
                "json_report": report_path.as_posix(),
                "next": "fix runner startup, then re-run `run`",
            })
            return EXIT_BLOCKED

        if outcome["success"]:
            record_result(
                payload,
                status="passed",
                exit_code=int(outcome["exit_code"]),
                duration=float(outcome["duration"]),
                run_id=str(outcome["run_id"]),
                logs=str(outcome["logs"]),
            )
            payload["passed_files"], payload["failed_files"] = tally(payload["entries"])
            payload["total_duration"] = total_duration(payload["entries"])
            save_report(report_path, payload)
            print(f"[{index + 1}/{total}] PASS {test_file} ({outcome['duration']}s)")
            index += 1

            if index < total and cleanup_hook is not None:
                ok, detail = run_cleanup_hook(cleanup_hook)
                if not ok:
                    error = f"cleanup hook failed ({cleanup_hook.as_posix()}): {detail}"
                    payload["last_error"] = error
                    save_report(report_path, payload)
                    print(f"[{index}/{total}] BLOCKED before {discovered[index]}: {error}")
                    print("  Next: clean per the project entry, then re-run `run`.")
                    print_stop_payload({
                        "stopped": True,
                        "reason": "cleanup_failed",
                        "test_file": discovered[index],
                        "cleanup_hook": cleanup_hook.as_posix(),
                        "error": detail,
                        "json_report": report_path.as_posix(),
                        "next": "clean leftover data per project entry, then re-run `run`",
                    })
                    return EXIT_BLOCKED
            continue

        error = str(outcome["error"]) or f"exit {outcome['exit_code']}"
        print(f"[{index + 1}/{total}] FAIL {test_file} ({outcome['duration']}s): {error}")
        if outcome["logs"]:
            print(f"  Playwright log: {outcome['logs']}/playwright-output.log")
        print(
            "  Next: repair per demo-run-repair-contract.md, then `record` the outcome "
            "and re-run `run`."
        )
        print_stop_payload({
            "stopped": True,
            "reason": "test_failure",
            "test_file": test_file,
            "run_id": outcome["run_id"],
            "logs": outcome["logs"],
            "exit_code": int(outcome["exit_code"]),
            "error": error,
            "json_report": report_path.as_posix(),
            "next": "repair, record --status passed --fixed (or --status failed), re-run `run`",
        })
        return EXIT_TEST_FAILURE

    return finalize_report(report_path)


# --------------------------------------------------------------------------- #
# Subcommand: scan / scan-record / cluster (shared-root-cause optimization)
#
# These stay side-effect-free re: test execution and never spawn an AI CLI.
# The skill `/t-tool t-web-demo-run-all scan` drives `web-demo-test-runner.py`
# via Bash and calls `scan` to initialize `scan_results[]`, `scan --file ...`
# to record each file's outcome, then `cluster` to read the failing runs'
# Playwright logs and group them by normalized error fingerprint.
# --------------------------------------------------------------------------- #

def build_scan_entry(test_file: str) -> dict[str, object]:
    return {
        "test_file": test_file,
        "status": "pending",
        "exit_code": None,
        "duration": 0.0,
        "run_id": "",
        "logs": "",
    }


def _has_scan_results(payload: dict[str, object]) -> bool:
    results = payload.get("scan_results")
    return isinstance(results, list) and len(results) > 0


def cmd_scan(args: argparse.Namespace) -> int:
    report_path = resolve_report_path(args.json)
    try:
        payload = load_report(report_path)
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1

    # Record mode: a specific file was supplied.
    if args.file:
        try:
            discovered = discovered_files(payload)
            results = payload.get("scan_results")
            if not isinstance(results, list) or not results:
                raise ValueError("scan_results is empty; run `scan` without --file first")
            target = next(
                (entry for entry in results
                 if isinstance(entry, dict) and str(entry.get("test_file", "")) == args.file),
                None,
            )
            if target is None:
                raise ValueError(f"{args.file} not found in scan_results")
            if args.status not in {"passed", "failed"}:
                raise ValueError("status must be passed or failed")
            target["status"] = args.status
            target["exit_code"] = args.exit_code
            target["duration"] = args.duration
            target["run_id"] = args.run_id
            target["logs"] = args.logs
            save_report(report_path, payload)
        except ValueError as exc:
            print(f"ERROR: {exc}")
            return 1
        print_json_stdout({
            "recorded": args.file,
            "status": args.status,
            "pending": sum(
                1 for entry in payload.get("scan_results", [])
                if isinstance(entry, dict) and entry.get("status") == "pending"
            ),
        })
        return 0

    # Init mode: (re)build scan_results[] for every discovered file.
    try:
        discovered = discovered_files(payload)
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1

    if _has_scan_results(payload) and not args.force:
        results = payload.get("scan_results")
        pending = sum(
            1 for entry in results
            if isinstance(entry, dict) and entry.get("status") == "pending"
        )
        print_json_stdout({
            "scan_run_id": payload.get("scan_run_id", ""),
            "already_initialized": True,
            "total": len(results) if isinstance(results, list) else 0,
            "pending": pending,
        })
        return 0

    scan_run_id = args.scan_run_id or f"run-all-scan-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    payload["scan_run_id"] = scan_run_id
    payload["scan_results"] = [build_scan_entry(file_path) for file_path in discovered]
    save_report(report_path, payload)
    print_json_stdout({
        "scan_run_id": scan_run_id,
        "already_initialized": False,
        "total": len(discovered),
        "pending": len(discovered),
        "files": discovered,
    })
    return 0


# Failure extraction + clustering for the `cluster` subcommand. Kept tolerant:
# Playwright output formats vary across versions; when in doubt a failure
# becomes its own single-member cluster rather than silently merging.

_FAILURE_TITLE = re.compile(r"\s*[✗×✘]\s*\d+.*?›\s*(.+?)\s*(?:\([\d.]+s\))?\s*$")
_ERROR_LINE = re.compile(
    r"^\s*(Error:|TimeoutError|expect\(|AssertionError|locator\.|page\.|"
    r"\b[45]\d{2}\b|ECONNREFUSED|net::ERR)"
)
_SELECTOR = re.compile(r"(\[data-testid=[^\]]+\]|getByRole\([^)]+\)|page\.\w+\([^)]+\)|/api/[^\s\"']+)")
_STATUS_CODE = re.compile(r"\b([45]\d{2})\b")


def _read_log_safely(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _normalize_fingerprint(error_line: str, selector: str) -> str:
    family = "unknown"
    lower = error_line.lower()
    if "timeout" in lower:
        family = "timeout"
    elif "expect(" in lower or "assertionerror" in lower:
        family = "assertion"
    elif "selector" in lower or "locator" in lower or "not found" in lower:
        family = "selector"
    elif "/api/" in lower:
        family = "api"
    elif "econnrefused" in lower or "net::err" in lower:
        family = "network"
    else:
        match = _STATUS_CODE.search(error_line)
        if match:
            family = f"http-{match.group(1)}"

    token = selector.strip().replace("\n", " ")
    token = re.sub(r"\s+", " ", token)
    if not token:
        return family
    return f"{family}|{token}"


def parse_playwright_failures(log_text: str) -> list[dict[str, str]]:
    """Extract failure cases from a Playwright output log.

    Returns a list of dicts with keys: case_title, error_line, selector.
    Robust to missing sections: an empty log yields an empty list.
    """
    failures: list[dict[str, str]] = []
    current_title: str | None = None
    first_error: str = ""
    first_selector: str = ""

    for raw_line in log_text.splitlines():
        title_match = _FAILURE_TITLE.match(raw_line)
        if title_match:
            if current_title is not None:
                failures.append({
                    "case_title": current_title,
                    "error_line": first_error,
                    "selector": first_selector,
                })
            current_title = title_match.group(1).strip()
            first_error = ""
            first_selector = ""
            continue

        if current_title is not None:
            if not first_error and _ERROR_LINE.match(raw_line):
                first_error = raw_line.strip()
            if not first_selector:
                selector_match = _SELECTOR.search(raw_line)
                if selector_match:
                    first_selector = selector_match.group(1)

    if current_title is not None:
        failures.append({
            "case_title": current_title,
            "error_line": first_error,
            "selector": first_selector,
        })

    return failures


def build_clusters(
    failed_results: list[dict[str, object]],
    log_root: Path,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Group failed scan results by normalized error fingerprint.

    Returns (clusters, unclusterable). Each cluster dict has: fingerprint,
    representative_error, affected_files[], affected_cases[]. Unclusterable
    entries (no run_id, unreadable log, or no parseable failures) are returned
    separately so the caller can surface them rather than drop them silently.
    """
    buckets: dict[str, dict[str, object]] = {}
    unclusterable: list[dict[str, object]] = []

    for result in failed_results:
        test_file = str(result.get("test_file", ""))
        run_id = str(result.get("run_id", "") or "")
        if not run_id:
            unclusterable.append({"test_file": test_file, "reason": "missing run_id"})
            continue

        log_path = log_root / run_id / "playwright-output.log"
        if not log_path.exists():
            unclusterable.append({
                "test_file": test_file,
                "run_id": run_id,
                "reason": "log not found",
            })
            continue

        failures = parse_playwright_failures(_read_log_safely(log_path))
        if not failures:
            unclusterable.append({
                "test_file": test_file,
                "run_id": run_id,
                "reason": "no parseable failures",
            })
            continue

        for failure in failures:
            fingerprint = _normalize_fingerprint(failure["error_line"], failure["selector"])
            bucket = buckets.setdefault(fingerprint, {
                "fingerprint": fingerprint,
                "representative_error": failure["error_line"] or failure["case_title"],
                "affected_files": [],
                "affected_cases": [],
            })
            if test_file not in bucket["affected_files"]:
                bucket["affected_files"].append(test_file)
            bucket["affected_cases"].append({
                "test_file": test_file,
                "case_title": failure["case_title"],
            })

    clusters = sorted(buckets.values(), key=lambda bucket: len(bucket["affected_files"]), reverse=True)
    return clusters, unclusterable


def cmd_cluster(args: argparse.Namespace) -> int:
    report_path = resolve_report_path(args.json)
    try:
        payload = load_report(report_path)
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1

    results = payload.get("scan_results")
    source = "scan_results"
    if not isinstance(results, list) or not results:
        results = payload.get("entries")
        source = "entries"
        if not isinstance(results, list) or not results:
            print("ERROR: batch JSON has no scan_results or entries to cluster")
            return 1

    failed_results = [
        entry for entry in results
        if isinstance(entry, dict) and str(entry.get("status", "")) == "failed"
    ]
    passed_count = sum(
        1 for entry in results
        if isinstance(entry, dict) and str(entry.get("status", "")) == "passed"
    )

    log_root = REPO_ROOT / "demo" / "test-results" / "runs"
    clusters, unclusterable = build_clusters(failed_results, log_root)

    print_json_stdout({
        "source": source,
        "total_files": len(results),
        "passed": passed_count,
        "failed": len(failed_results),
        "unique_clusters": len(clusters),
        "clusters": clusters,
        "unclusterable": unclusterable,
    })
    return 0


# --------------------------------------------------------------------------- #
# Subcommand: finalize
# --------------------------------------------------------------------------- #

def cmd_finalize(args: argparse.Namespace) -> int:
    return finalize_report(resolve_report_path(args.json))


def finalize_report(json_report_path: Path) -> int:
    """Validate entries, render the Markdown report and complete the batch."""
    if not json_report_path.exists():
        print(f"ERROR: batch JSON not found: {json_report_path}")
        return 1

    try:
        payload = load_report(json_report_path)
        raw_entries = payload.get("entries")
        if not isinstance(raw_entries, list):
            raise BatchError("batch JSON does not contain entries")
        discovered = discovered_files(payload)
    except BatchError as exc:
        print(f"ERROR: {exc}")
        return 1

    if len(raw_entries) != len(discovered):
        print(
            "ERROR: batch is incomplete: "
            f"expected {len(discovered)} entries, found {len(raw_entries)}"
        )
        return 1

    entries: list[RunEntry] = []
    for index, entry in enumerate(raw_entries):
        if not isinstance(entry, dict):
            print(f"ERROR: entry {index} is not an object")
            return 1
        expected_file = discovered[index]
        actual_file = str(entry.get("test_file", ""))
        if actual_file != expected_file:
            print(
                f"ERROR: entry {index} test_file mismatch: "
                f"expected {expected_file}, found {actual_file or '<empty>'}"
            )
            return 1
        status = str(entry.get("status", ""))
        if status not in {"passed", "failed"}:
            print(f"ERROR: entry {index} has invalid status: {status or '<empty>'}")
            return 1
        fixed = parse_boolish(entry.get("fixed", False))
        if fixed and status != "passed":
            print(f"ERROR: entry {index} cannot be fixed unless status is passed")
            return 1
        entries.append(
            RunEntry(
                test_file=actual_file,
                status=status,
                exit_code=int(entry.get("exit_code", 0) or 0),
                duration=float(entry.get("duration", 0.0) or 0.0),
                run_id=str(entry.get("run_id", "")),
                logs=str(entry.get("logs", "")),
                summary=entry.get("summary", {}) if isinstance(entry.get("summary", {}), dict) else {},
                error=str(entry.get("error", "")),
                fixed=fixed,
            )
        )

    total_duration_value = float(payload.get("total_duration", 0.0) or 0.0)

    md_value = payload.get("markdown_report")
    if isinstance(md_value, str) and md_value:
        md_report_path = REPO_ROOT / md_value.replace("/", "\\")
    else:
        md_report_path = json_report_path.with_suffix(".md")

    generated_at = display_now()
    payload["generated_at"] = payload.get("generated_at", generated_at)
    payload["total_duration"] = total_duration_value
    payload["entries"] = [asdict(entry) for entry in entries]
    complete(payload)
    payload["total_files"] = len(discovered)
    passed_count = int(payload["passed_files"])
    failed_count = int(payload["failed_files"])
    save_report(json_report_path, payload)
    md_report_path.write_text(
        build_markdown_report(
            generated_at=generated_at,
            total_duration=total_duration_value,
            entries=entries,
            json_report_path=json_report_path,
        ),
        encoding="utf-8",
    )

    print(f"Markdown: {md_report_path.relative_to(REPO_ROOT).as_posix()}")
    print(f"JSON: {json_report_path.relative_to(REPO_ROOT).as_posix()}")
    print(f"Passed: {passed_count}  Failed: {failed_count}")
    return 0 if failed_count == 0 else 1


# --------------------------------------------------------------------------- #
# Argument parsing
# --------------------------------------------------------------------------- #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Discovery + reporting helper for batch Demo E2E runs. "
            "Test execution is driven by a Demo run-all skill in the main session."
        )
    )
    sub = parser.add_subparsers(dest="command")

    p_discover = sub.add_parser(
        "discover",
        help="Enumerate non-live demo files; write/resume batch JSON; print plan JSON.",
    )
    p_discover.add_argument(
        "continue_flag",
        nargs="?",
        choices=["continue"],
        help="Resume the latest running batch from its first unfinished file",
    )
    p_discover.add_argument(
        "--report-prefix",
        default="web-demo-run-all",
        help="Report filename prefix (default: web-demo-run-all)",
    )
    p_discover.add_argument(
        "--filter-file",
        type=Path,
        default=None,
        help=(
            "Path to a file listing test files relative to demo/e2e/, one per line. "
            "Blank lines and lines starting with # are skipped."
        ),
    )
    p_discover.set_defaults(func=cmd_discover)

    p_checkpoint = sub.add_parser(
        "checkpoint",
        help="Mark the next file as current in the batch JSON.",
    )
    p_checkpoint.add_argument("--json", type=Path, required=True)
    p_checkpoint.add_argument("--index", type=int, required=True)
    p_checkpoint.set_defaults(func=cmd_checkpoint)

    p_record = sub.add_parser(
        "record",
        help="Append the current file result and advance the checkpoint.",
    )
    p_record.add_argument("--json", type=Path, required=True)
    p_record.add_argument("--status", choices=["passed", "failed"], required=True)
    p_record.add_argument("--exit-code", type=int, default=0)
    p_record.add_argument("--duration", type=float, default=0.0)
    p_record.add_argument("--run-id", default="")
    p_record.add_argument("--logs", default="")
    p_record.add_argument("--error", default="")
    p_record.add_argument("--fixed", action="store_true")
    p_record.set_defaults(func=cmd_record)

    p_block = sub.add_parser(
        "block",
        help="Record a blocking error without advancing the current file.",
    )
    p_block.add_argument("--json", type=Path, required=True)
    p_block.add_argument("--error", required=True)
    p_block.set_defaults(func=cmd_block)

    p_run = sub.add_parser(
        "run",
        help=(
            "Fail-stop auto-advance: run each remaining file once in fast mode, "
            "record passes, stop at the first failure for repair handoff, and "
            "auto-finalize when every file is recorded. Exit codes: 0 all passed, "
            "1 completed with failures, 3 stopped at a failing file, 4 blocked "
            "(runner error / cleanup hook failure)."
        ),
    )
    p_run.add_argument(
        "--json",
        type=Path,
        default=None,
        help="Batch JSON path (default: latest running batch for --report-prefix).",
    )
    p_run.add_argument(
        "--report-prefix",
        default="web-demo-run-all",
        help="Report prefix used to auto-locate the running batch (default: web-demo-run-all).",
    )
    p_run.add_argument(
        "--cleanup-hook",
        type=Path,
        default=None,
        help=(
            "Project cleanup entry executed between files (exit 0 = clean). "
            "Explicit only; the script never guesses a cleanup script by name."
        ),
    )
    p_run.add_argument(
        "--runner-arg",
        action="append",
        default=[],
        dest="runner_arg",
        help=(
            "Extra argument forwarded to web-demo-test-runner.py (repeatable, "
            "e.g. --runner-arg --no-auto-env for fixture/external environments)."
        ),
    )
    p_run.add_argument(
        "--verbose",
        action="store_true",
        help="Forward the full test-runner output instead of one line per file.",
    )
    p_run.set_defaults(func=cmd_run)

    p_scan = sub.add_parser(
        "scan",
        help=(
            "Manage the scan_results[] phase used by /t-tool t-web-demo-run-all scan. "
            "Without --file, (re)initialize scan_results for every discovered "
            "file. With --file, record one file's fast-mode outcome."
        ),
    )
    p_scan.add_argument("--json", type=Path, required=True)
    p_scan.add_argument(
        "--file",
        default="",
        help="Test file to record (repo-relative posix). Omit to initialize.",
    )
    p_scan.add_argument("--status", choices=["passed", "failed"], default="passed")
    p_scan.add_argument("--exit-code", type=int, default=0)
    p_scan.add_argument("--duration", type=float, default=0.0)
    p_scan.add_argument("--run-id", default="")
    p_scan.add_argument("--logs", default="")
    p_scan.add_argument(
        "--force",
        action="store_true",
        help="Reinitialize scan_results even when already populated.",
    )
    p_scan.add_argument(
        "--scan-run-id",
        default="",
        help="Optional explicit scan run ID (default: run-all-scan-<ts>).",
    )
    p_scan.set_defaults(func=cmd_scan)

    p_cluster = sub.add_parser(
        "cluster",
        help=(
            "Read failing runs' Playwright logs and group failures by "
            "normalized error fingerprint. Operates on scan_results, falling "
            "back to entries. Prints one JSON line on stdout."
        ),
    )
    p_cluster.add_argument("--json", type=Path, required=True)
    p_cluster.set_defaults(func=cmd_cluster)

    p_finalize = sub.add_parser(
        "finalize",
        help="Render Markdown report from batch JSON and mark batch completed.",
    )
    p_finalize.add_argument(
        "--json",
        type=Path,
        required=True,
        help="Path to the batch JSON report (absolute or relative to repo root).",
    )
    p_finalize.set_defaults(func=cmd_finalize)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if not getattr(args, "command", None):
        # No subcommand: do NOT execute any batch here. The old default mode
        # spawned nested AI CLI subprocesses and locked the parent session for
        # up to hours; batch execution must stay inside a Demo run-all skill,
        # which drives the fail-stop `run` loop and handles repairs.
        parser.print_help()
        print("")
        print("Batch execution is driven by /t-tool t-web-demo-run-all")
        print("in the main session: `run` auto-advances and stops at the first")
        print("failure; repairs and `record` happen in the main session, then")
        print("`run` is re-invoked to continue. Use `discover continue` first")
        print("to resume an interrupted batch. This entry never spawns AI CLIs.")
        return 1

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
