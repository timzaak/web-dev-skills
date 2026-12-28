#!/usr/bin/env python3
"""Report how each optional template payload differs from its own files in HEAD."""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
STATUSES = ("same", "modified", "added", "unlisted")
IGNORED_DIRECTORIES = {"__pycache__"}


def load_exporter():
    spec = importlib.util.spec_from_file_location("t_tools_export_template", REPO_ROOT / "scripts" / "export-template.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


exporter = load_exporter()


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")


def blob_bytes(root: Path, blob_id: str) -> bytes:
    return subprocess.run(["git", "cat-file", "blob", blob_id], cwd=root, capture_output=True, check=True).stdout


def normalize(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def unlisted_files(directory: Path, listed: set[str]) -> list[str]:
    found = []
    for path in sorted(directory.rglob("*")):
        relative = path.relative_to(directory)
        if path.is_file() and not IGNORED_DIRECTORIES.intersection(relative.parts) and relative.as_posix() not in listed:
            found.append(relative.as_posix())
    return found


def classify(root: Path, source: Path, name: str, blob: str | None) -> dict:
    if blob is None:
        return {"path": name, "status": "added", "eol_only": False}
    hashed = git(root, "hash-object", "--path", source.relative_to(root).as_posix(), str(source))
    if hashed.returncode:
        raise ValueError(f"Cannot read template source: {name}. {hashed.stderr.strip()}")
    if hashed.stdout.strip() == blob:
        return {"path": name, "status": "same", "eol_only": False}
    eol_only = normalize(blob_bytes(root, blob)) == normalize(source.read_bytes())
    return {"path": name, "status": "modified", "eol_only": eol_only}


def unified_diff(baseline: bytes | None, current: bytes) -> list[str]:
    def lines(data: bytes) -> list[str]:
        return data.decode("utf-8", errors="replace").replace("\r\n", "\n").splitlines(keepends=True)

    before = [] if baseline is None else lines(baseline)
    return list(difflib.unified_diff(before, lines(current), fromfile="HEAD" if baseline is not None else "/dev/null", tofile="template"))


def collect(root: Path, profile_id: str, *, show_diff: bool = False) -> dict:
    directory, manifest = exporter.load_manifest(root, profile_id)
    payload = directory / "files"
    prefix = payload.relative_to(root).as_posix() + "/"
    tree = git(root, "ls-tree", "-rz", "HEAD", "--", prefix)
    if tree.returncode:
        raise ValueError("Cannot compare template changes. Check the source worktree and HEAD.")
    blobs = {}
    for entry in tree.stdout.split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            blobs[path.removeprefix(prefix)] = meta.split()[2]
    files = [classify(root, payload / name, name, blobs.get(name)) for name in manifest["source_paths"]]
    files += [{"path": name, "status": "unlisted", "eol_only": False}
              for name in unlisted_files(directory / "files", set(manifest["source_paths"]))]
    if show_diff:
        for item in files:
            if item["status"] in {"modified", "added"}:
                item["diff"] = unified_diff(blob_bytes(root, blobs[item["path"]]) if item["path"] in blobs else None,
                                           (directory / "files" / item["path"]).read_bytes())
    return {"template": profile_id, "baseline": "HEAD",
            "summary": {status: sum(1 for item in files if item["status"] == status) for status in STATUSES},
            "files": files}


def render(result: dict) -> str:
    summary = result["summary"]
    lines = [f"{result['template']}  vs HEAD"]
    lines += [f"  {status:<9} {summary[status]}" for status in STATUSES]
    for item in result["files"]:
        if item["status"] != "same":
            note = "  (line endings only)" if item["eol_only"] else ""
            lines.append(f"  {item['status']:<9} {item['path']}{note}")
    if summary["modified"] or summary["added"]:
        lines.append("  Review local changes before editing this template.")
    if summary["unlisted"]:
        lines.append("  unlisted files are absent from source_paths and are not exported.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template", nargs="?", help="Template ID; omit to check every template")
    parser.add_argument("--json", action="store_true", help="Print machine-readable results")
    parser.add_argument("--diff", action="store_true", dest="show_diff", help="Attach a unified diff for modified and added files")
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="Repository holding templates/project-profiles; defaults to the one containing this script")
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve()
        catalog = root / exporter.CATALOG
        profile_ids = [args.template] if args.template else [path.parent.name for path in sorted(catalog.glob("*/template.json"))]
        results = [collect(root, profile_id, show_diff=args.show_diff) for profile_id in profile_ids]
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}")
        return 1
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for result in results:
            print(render(result))
            if args.show_diff:
                for item in result["files"]:
                    if item.get("diff"):
                        print("\n".join(item["diff"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
