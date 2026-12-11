#!/usr/bin/env python3
"""Report how each optional template payload differs from its pinned upstream commit."""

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


def pinned_blob_id(root: Path, revision: str, name: str) -> str | None:
    """Return the blob ID of a source path at the pinned revision, or None when absent."""
    result = git(root, "rev-parse", "--verify", "--quiet", f"{revision}:{name}")
    return result.stdout.strip() if not result.returncode else None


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


def classify(root: Path, directory: Path, revision: str, name: str) -> dict:
    pinned = pinned_blob_id(root, revision, name)
    if pinned is None:
        return {"path": name, "status": "added", "eol_only": False}
    source = directory / "files" / name
    # --path applies the same clean filters as git add, so a CRLF checkout still matches an LF blob.
    hashed = git(root, "hash-object", "--path", name, str(source))
    if hashed.returncode:
        raise ValueError(f"Cannot read template source: {name}. {hashed.stderr.strip()}")
    if hashed.stdout.strip() == pinned:
        return {"path": name, "status": "same", "eol_only": False}
    eol_only = normalize(blob_bytes(root, pinned)) == normalize(source.read_bytes())
    return {"path": name, "status": "modified", "eol_only": eol_only}


def upstream_blob(root: Path, revision: str, name: str) -> bytes | None:
    pinned = pinned_blob_id(root, revision, name)
    return None if pinned is None else blob_bytes(root, pinned)


def unified_diff(upstream: bytes | None, current: bytes) -> list[str]:
    def lines(data: bytes) -> list[str]:
        return data.decode("utf-8", errors="replace").replace("\r\n", "\n").splitlines(keepends=True)

    before = [] if upstream is None else lines(upstream)
    return list(difflib.unified_diff(before, lines(current), fromfile="upstream" if upstream is not None else "/dev/null", tofile="template"))


def collect(root: Path, profile_id: str, *, show_diff: bool = False) -> dict:
    directory, manifest = exporter.load_manifest(root, profile_id)
    revision = manifest["upstream_revision"]
    if git(root, "cat-file", "-e", f"{revision}^{{commit}}").returncode:
        raise ValueError(f"Template baseline unavailable: {profile_id} {revision}. Fetch its Git history before checking drift")
    files = [classify(root, directory, revision, name) for name in manifest["source_paths"]]
    files += [{"path": name, "status": "unlisted", "eol_only": False}
              for name in unlisted_files(directory / "files", set(manifest["source_paths"]))]
    if show_diff:
        for item in files:
            if item["status"] in {"modified", "added"}:
                item["diff"] = unified_diff(upstream_blob(root, revision, item["path"]),
                                           (directory / "files" / item["path"]).read_bytes())
    return {"template": profile_id, "upstream_revision": revision,
            "summary": {status: sum(1 for item in files if item["status"] == status) for status in STATUSES},
            "files": files}


def render(result: dict) -> str:
    summary = result["summary"]
    lines = [f"{result['template']}  upstream {result['upstream_revision']}"]
    lines += [f"  {status:<9} {summary[status]}" for status in STATUSES]
    for item in result["files"]:
        if item["status"] != "same":
            note = "  (line endings only)" if item["eol_only"] else ""
            lines.append(f"  {item['status']:<9} {item['path']}{note}")
    if summary["modified"] or summary["added"]:
        lines.append("  modified/added are independent revisions; preserve them by hand when advancing the baseline (human/merge-main.md, section 5).")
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
