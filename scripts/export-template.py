#!/usr/bin/env python3
"""Export an optional, local domain template as a resource directory."""

from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path, PurePosixPath


REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG = Path("templates/project-profiles")
ORIGIN_FILE = ".t-tools-template.json"


def safe_name(name: str) -> str:
    path = PurePosixPath(name)
    if (name in {"", ".", ".."} or path.is_absolute() or "\\" in name or ":" in name
            or any(part in {"..", ".git"} for part in path.parts)
            or path.as_posix() != name):
        raise ValueError(f"Unsafe template path: {name}")
    return name


def source_file(root: Path, directory: Path, name: str, shared: bool) -> Path:
    safe_name(name)
    if shared:
        base = root / "templates/shared"
        if name.startswith("scripts/lib/") and name != "scripts/lib/paths.py":
            base = root
    else:
        base = directory / "files"
    source = base / name
    if not source.is_file() or source.is_symlink() or source.resolve() != source.absolute():
        raise ValueError(f"Missing or unsafe template source: {name}")
    return source


def load_manifest(root: Path, profile_id: str) -> tuple[Path, dict]:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", profile_id):
        raise ValueError("Invalid template ID")
    directory = root / CATALOG / profile_id
    path = directory / "template.json"
    if not path.is_file() or path.resolve() != path.absolute():
        raise ValueError(f"Unknown template: {profile_id}; use the list command")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 2 or manifest.get("id") != profile_id:
        raise ValueError(f"Invalid template manifest: {path}")
    paths = manifest.get("source_paths")
    if not isinstance(paths, list) or not paths or not all(isinstance(x, str) for x in paths):
        raise ValueError("source_paths must be a nonempty list of paths")
    shared = manifest.get("shared_paths", [])
    if not isinstance(shared, list) or not all(isinstance(x, str) for x in shared):
        raise ValueError("shared_paths must be a list of paths")
    names = paths + shared
    if len({name.casefold() for name in names + [ORIGIN_FILE, "README.md"]}) != len(names) + 2:
        raise ValueError("Duplicate or reserved template path")
    for name in names:
        source_file(root, directory, name, name in shared)
    return directory, manifest


def export_template(root: Path, profile_id: str, output: Path, *, dry_run: bool = False) -> dict:
    root = root.resolve()
    directory, manifest = load_manifest(root, profile_id)
    output = output.expanduser().resolve()
    if output.is_relative_to(root) or root.is_relative_to(output):
        raise ValueError("Output must be outside the source repository and cannot contain it")
    if output.exists() and not output.is_dir():
        raise ValueError("Output is not a directory")
    files = {}
    for key in ("source_paths", "shared_paths"):
        for name in manifest.get(key, []):
            files[name] = source_file(root, directory, name, key == "shared_paths").read_bytes()
    lines = [f"# {profile_id}", "", manifest.get("description", ""), "",
             "先读 [领域任务契约](protocols/domain.md)，按任务选择角色和指南。" if "protocols/domain.md" in files
             else "按任务选择资源。",
             "文档引用相对于所在文件。命令从目标项目根运行，先核对项目实际脚本与依赖。", ""]
    for name in sorted(files):
        lines.append(f"- [{name}]({name})")
    files["README.md"] = ("\n".join(lines) + "\n").encode("utf-8")
    origin = {"template": profile_id, "schema_version": manifest["schema_version"]}
    files[ORIGIN_FILE] = (json.dumps(origin, indent=2) + "\n").encode("utf-8")
    summary = {**origin, "output": str(output), "file_count": len(files)}
    if output.exists() and any(output.iterdir()):
        unchanged = all((output / name).is_file() and not (output / name).is_symlink()
                        and (output / name).resolve().is_relative_to(output)
                        and (output / name).read_bytes() == data for name, data in files.items())
        if unchanged:
            return {**summary, "status": "unchanged"}
        raise ValueError("Output contains different files; export to a new directory. Existing files were preserved")
    if dry_run:
        return {**summary, "status": "planned"}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".t-tools-export-", dir=output.parent) as temporary:
        stage = Path(temporary) / "resources"
        stage.mkdir()
        for name, data in files.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        # The destination is never populated incrementally. A failed write leaves it intact.
        if output.exists():
            output.rmdir()
        stage.replace(output)
    return {**summary, "status": "exported"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List optional templates")
    export = commands.add_parser("export", help="Create a resource directory from local files")
    export.add_argument("template")
    export.add_argument("--output", type=Path, required=True)
    export.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "list":
            profiles = []
            for path in sorted((REPO_ROOT / CATALOG).glob("*/template.json")):
                _, manifest = load_manifest(REPO_ROOT, path.parent.name)
                entry = {key: manifest[key] for key in ("id", "category", "description") if key in manifest}
                profiles.append(entry)
            print(json.dumps(profiles, ensure_ascii=False, indent=2))
        else:
            print(json.dumps(export_template(REPO_ROOT, args.template, args.output, dry_run=args.dry_run), ensure_ascii=False))
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
