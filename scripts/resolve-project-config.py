#!/usr/bin/env python3
"""Validate and resolve a target project's .agents/t-tools.json mapping config."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path, PurePosixPath
from typing import Any

SUPPORTED_SCHEMA_VERSION = 1
TOP_LEVEL_KEYS = {
    "$schema_version",
    "domains",
    "supported_phases",
    "guides",
    "protocols",
    "custom",
}
PHASE_NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")
LEGACY_RELATIVE_PATHS = (
    ".agents/skills/t-tool/SKILL.md",
    ".claude/skills/t-tool/SKILL.md",
    ".agents/guides/index.md",
)
WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")


def is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def resolve_source_root(project_root: Path, explicit_source: Path | None) -> tuple[Path | None, str | None, str | None]:
    """Resolve <SOURCE_ROOT> in contract order. Returns (root, source_from, error)."""
    candidates: list[tuple[str, str]] = []
    if explicit_source is not None:
        candidates.append(("arg:--source", str(explicit_source)))
    else:
        for env_name in ("CLAUDE_PLUGIN_ROOT", "T_TOOLS_ROOT"):
            env_val = os.environ.get(env_name, "").strip()
            if env_val:
                candidates.append((f"env:{env_name}", env_val))
        source_file = project_root / ".agents" / "t-tools-source.json"
        if source_file.is_file():
            try:
                data = json.loads(source_file.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                return None, "file:.agents/t-tools-source.json", f"unreadable .agents/t-tools-source.json: {exc}"
            if not isinstance(data, dict):
                return None, "file:.agents/t-tools-source.json", ".agents/t-tools-source.json root must be a JSON object"
            root_val = data.get("root")
            if isinstance(root_val, str) and root_val.strip():
                candidates.append(("file:.agents/t-tools-source.json", root_val.strip()))

    if not candidates:
        return (
            None,
            None,
            "unable to resolve <SOURCE_ROOT>: set CLAUDE_PLUGIN_ROOT, T_TOOLS_ROOT, --source, or .agents/t-tools-source.json",
        )

    source_from, raw_path = candidates[0]
    candidate_path = Path(raw_path).expanduser()
    if not candidate_path.is_dir():
        return None, source_from, f"resolved source root does not exist or is not a directory ({source_from}): {raw_path}"
    return candidate_path.resolve(), source_from, None


def parse_prefixed_path(
    ref: Any,
    *,
    allowed_prefixes: set[str],
    field_label: str,
) -> tuple[str | None, str | None, str | None]:
    """Validate and split '<prefix>:<relative-posix-path>'."""
    if not isinstance(ref, str) or not ref.strip():
        return None, None, f"{field_label}: path must be a non-empty string"
    if ":" not in ref:
        return None, None, f"{field_label}: path '{ref}' must start with one of {sorted(allowed_prefixes)} followed by ':'"
    prefix, rel = ref.split(":", 1)
    if prefix not in allowed_prefixes:
        return None, None, f"{field_label}: prefix '{prefix}:' is not allowed (expected {sorted(allowed_prefixes)})"
    if not rel or "\\" in rel:
        return None, None, f"{field_label}: relative path in '{ref}' must be non-empty and use forward slashes '/'"
    if rel.startswith("/") or WINDOWS_DRIVE_RE.match(rel):
        return None, None, f"{field_label}: absolute path is forbidden in '{ref}'"
    parts = PurePosixPath(rel).parts
    if not parts or any(part in ("", ".", "..") for part in parts) or "//" in rel:
        return None, None, f"{field_label}: path traversal or non-normalized segment is forbidden in '{ref}'"
    return prefix, rel, None


def resolve_ref_file(
    prefix: str,
    rel: str,
    *,
    source_root: Path | None,
    project_root: Path,
    field_label: str,
) -> tuple[Path | None, str | None]:
    if prefix == "source":
        if source_root is None:
            return None, None
        base_root = source_root
    else:
        base_root = project_root

    candidate = (base_root / Path(*PurePosixPath(rel).parts)).resolve()
    try:
        candidate.relative_to(base_root.resolve())
    except ValueError:
        return None, f"{field_label}: resolved path escapes {prefix} root: {prefix}:{rel}"
    if not candidate.is_file():
        return None, f"{field_label}: target file does not exist: {prefix}:{rel} ({candidate.as_posix()})"
    return candidate, None


def validate_entries(
    raw_entries: Any,
    *,
    allowed_prefixes: set[str],
    field_label: str,
    errors: list[str],
) -> list[dict[str, str]]:
    if not isinstance(raw_entries, list):
        errors.append(f"{field_label}: must be a list of entry objects")
        return []
    parsed: list[dict[str, str]] = []
    for idx, item in enumerate(raw_entries):
        item_label = f"{field_label}[{idx}]"
        if not isinstance(item, dict):
            errors.append(f"{item_label}: must be an object with 'path' and 'when'")
            continue
        unknown = set(item.keys()) - {"path", "when"}
        if unknown:
            errors.append(f"{item_label}: unsupported keys {sorted(unknown)}")
        raw_path = item.get("path")
        raw_when = item.get("when")
        prefix, rel, path_err = parse_prefixed_path(
            raw_path, allowed_prefixes=allowed_prefixes, field_label=f"{item_label}.path"
        )
        if path_err:
            errors.append(path_err)
        if not isinstance(raw_when, str) or not raw_when.strip():
            errors.append(f"{item_label}.when: must be a non-empty string")
        if path_err is None and isinstance(raw_when, str) and raw_when.strip():
            assert prefix is not None and rel is not None
            parsed.append({"ref": raw_path, "prefix": prefix, "rel": rel, "when": raw_when.strip()})
    return parsed


def validate_section_map(
    raw_map: Any,
    *,
    allowed_prefixes: set[str],
    section_label: str,
    errors: list[str],
) -> dict[str, list[dict[str, str]]]:
    if not isinstance(raw_map, dict):
        errors.append(f"{section_label}: must be a JSON object")
        return {}
    result: dict[str, list[dict[str, str]]] = {}
    for topic, raw_entries in raw_map.items():
        if not isinstance(topic, str) or not topic.strip():
            errors.append(f"{section_label}: topic keys must be non-empty strings")
            continue
        result[topic] = validate_entries(
            raw_entries,
            allowed_prefixes=allowed_prefixes,
            field_label=f"{section_label}.{topic}",
            errors=errors,
        )
    return result


def detect_legacy_artifacts(project_root: Path) -> list[str]:
    return [rel for rel in LEGACY_RELATIVE_PATHS if (project_root / Path(*rel.split("/"))).exists()]


def resolve_project_config(
    project_root: Path,
    *,
    explicit_source: Path | None = None,
    config_path: Path | None = None,
    kind: str = "all",
    topics: list[str] | None = None,
) -> dict[str, Any]:
    project_root = project_root.resolve()
    cfg_path = (config_path if config_path is not None else project_root / ".agents" / "t-tools.json").resolve()
    errors: list[str] = []
    warnings: list[str] = []
    legacy_artifacts = detect_legacy_artifacts(project_root)

    source_root, source_from, source_err = resolve_source_root(project_root, explicit_source)
    if source_err:
        errors.append(source_err)

    if not cfg_path.is_file():
        errors.append(f"config file not found: {cfg_path.as_posix()}")
        return {
            "status": "error",
            "source_root": source_root.as_posix() if source_root else None,
            "source_from": source_from,
            "config_path": cfg_path.as_posix(),
            "domains": [],
            "supported_phases": [],
            "resolved": {"guides": {}, "protocols": {}},
            "errors": errors,
            "warnings": warnings,
            "legacy_artifacts": legacy_artifacts,
        }

    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        errors.append(f"unreadable or invalid JSON in {cfg_path.as_posix()}: {exc}")
        return {
            "status": "error",
            "source_root": source_root.as_posix() if source_root else None,
            "source_from": source_from,
            "config_path": cfg_path.as_posix(),
            "domains": [],
            "supported_phases": [],
            "resolved": {"guides": {}, "protocols": {}},
            "errors": errors,
            "warnings": warnings,
            "legacy_artifacts": legacy_artifacts,
        }

    if not isinstance(data, dict):
        errors.append("config root must be a JSON object")
        return {
            "status": "error",
            "source_root": source_root.as_posix() if source_root else None,
            "source_from": source_from,
            "config_path": cfg_path.as_posix(),
            "domains": [],
            "supported_phases": [],
            "resolved": {"guides": {}, "protocols": {}},
            "errors": errors,
            "warnings": warnings,
            "legacy_artifacts": legacy_artifacts,
        }

    unknown_top = set(data.keys()) - TOP_LEVEL_KEYS
    if unknown_top:
        errors.append(f"unsupported top-level keys: {sorted(unknown_top)}")

    schema_ver = data.get("$schema_version")
    if not is_strict_int(schema_ver) or schema_ver != SUPPORTED_SCHEMA_VERSION:
        errors.append(f"$schema_version must be integer {SUPPORTED_SCHEMA_VERSION}, got {schema_ver!r}")

    raw_domains = data.get("domains")
    domains: list[str] = []
    if not isinstance(raw_domains, list) or not raw_domains or not all(
        isinstance(d, str) and d.strip() for d in raw_domains
    ):
        errors.append("domains must be a non-empty list of strings")
    else:
        domains = list(raw_domains)

    supported_phases: list[str] = []
    raw_phases = data.get("supported_phases")
    if not isinstance(raw_phases, list) or not raw_phases:
        errors.append("supported_phases must be a non-empty list of kebab-case strings")
    else:
        seen_phases: set[str] = set()
        valid_phases: list[str] = []
        for idx, phase in enumerate(raw_phases):
            if not isinstance(phase, str) or not PHASE_NAME_RE.match(phase):
                errors.append(
                    f"supported_phases[{idx}]: phase name {phase!r} must match ^[a-z][a-z0-9-]*$"
                )
                continue
            if phase in seen_phases:
                errors.append(f"supported_phases[{idx}]: duplicate phase name '{phase}'")
                continue
            seen_phases.add(phase)
            valid_phases.append(phase)
        if len(valid_phases) == len(raw_phases):
            supported_phases = valid_phases

    guides_raw = validate_section_map(
        data.get("guides", {}),
        allowed_prefixes={"source"},
        section_label="guides",
        errors=errors,
    )
    protocols_raw = validate_section_map(
        data.get("protocols", {}),
        allowed_prefixes={"source"},
        section_label="protocols",
        errors=errors,
    )

    guide_overrides: dict[str, tuple[str, str]] = {}
    guide_append: dict[str, list[dict[str, str]]] = {}
    protocol_append: dict[str, list[dict[str, str]]] = {}

    custom = data.get("custom")
    if custom is not None:
        if not isinstance(custom, dict):
            errors.append("custom: must be a JSON object")
        else:
            unknown_custom = set(custom.keys()) - {"guides", "protocols"}
            if unknown_custom:
                errors.append(f"custom: unsupported keys {sorted(unknown_custom)}")

            custom_guides = custom.get("guides")
            if custom_guides is not None:
                if not isinstance(custom_guides, dict):
                    errors.append("custom.guides: must be a JSON object")
                else:
                    unknown_cg = set(custom_guides.keys()) - {"overrides", "append"}
                    if unknown_cg:
                        errors.append(f"custom.guides: unsupported keys {sorted(unknown_cg)}")

                    raw_overrides = custom_guides.get("overrides")
                    if raw_overrides is not None:
                        if not isinstance(raw_overrides, dict):
                            errors.append("custom.guides.overrides: must be a JSON object")
                        else:
                            for src_ref, local_ref in raw_overrides.items():
                                _, _, k_err = parse_prefixed_path(
                                    src_ref,
                                    allowed_prefixes={"source"},
                                    field_label="custom.guides.overrides key",
                                )
                                l_prefix, l_rel, v_err = parse_prefixed_path(
                                    local_ref,
                                    allowed_prefixes={"local"},
                                    field_label=f"custom.guides.overrides['{src_ref}']",
                                )
                                if k_err:
                                    errors.append(k_err)
                                if v_err:
                                    errors.append(v_err)
                                if k_err is None and v_err is None:
                                    assert l_prefix is not None and l_rel is not None
                                    guide_overrides[src_ref] = (l_prefix, l_rel)

                    raw_g_append = custom_guides.get("append")
                    if raw_g_append is not None:
                        guide_append = validate_section_map(
                            raw_g_append,
                            allowed_prefixes={"local", "source"},
                            section_label="custom.guides.append",
                            errors=errors,
                        )

            custom_protocols = custom.get("protocols")
            if custom_protocols is not None:
                if not isinstance(custom_protocols, dict):
                    errors.append("custom.protocols: must be a JSON object")
                else:
                    if "overrides" in custom_protocols:
                        errors.append(
                            "custom.protocols.overrides is forbidden: shared protocols cannot be overridden; use custom.protocols.append instead"
                        )
                    unknown_cp = set(custom_protocols.keys()) - {"append", "overrides"}
                    if unknown_cp:
                        errors.append(f"custom.protocols: unsupported keys {sorted(unknown_cp)}")
                    raw_p_append = custom_protocols.get("append")
                    if raw_p_append is not None:
                        protocol_append = validate_section_map(
                            raw_p_append,
                            allowed_prefixes={"local", "source"},
                            section_label="custom.protocols.append",
                            errors=errors,
                        )

    used_overrides: set[str] = set()
    resolved_guides: dict[str, list[dict[str, str]]] = {}
    all_guide_topics = list(dict.fromkeys([*guides_raw.keys(), *guide_append.keys()]))
    for topic in all_guide_topics:
        resolved_list: list[dict[str, str]] = []
        for idx, entry in enumerate(guides_raw.get(topic, [])):
            ref = entry["ref"]
            if ref in guide_overrides:
                used_overrides.add(ref)
                ov_prefix, ov_rel = guide_overrides[ref]
                ov_ref = f"{ov_prefix}:{ov_rel}"
                target, file_err = resolve_ref_file(
                    ov_prefix,
                    ov_rel,
                    source_root=source_root,
                    project_root=project_root,
                    field_label=f"custom.guides.overrides['{ref}']",
                )
                if file_err:
                    errors.append(file_err)
                elif target is not None:
                    resolved_list.append(
                        {
                            "ref": ov_ref,
                            "replaces": ref,
                            "origin": "override",
                            "when": entry["when"],
                            "resolved_path": target.as_posix(),
                        }
                    )
            else:
                target, file_err = resolve_ref_file(
                    entry["prefix"],
                    entry["rel"],
                    source_root=source_root,
                    project_root=project_root,
                    field_label=f"guides.{topic}[{idx}]",
                )
                if file_err:
                    errors.append(file_err)
                elif target is not None:
                    resolved_list.append(
                        {
                            "ref": ref,
                            "origin": "source",
                            "when": entry["when"],
                            "resolved_path": target.as_posix(),
                        }
                    )
        for idx, entry in enumerate(guide_append.get(topic, [])):
            target, file_err = resolve_ref_file(
                entry["prefix"],
                entry["rel"],
                source_root=source_root,
                project_root=project_root,
                field_label=f"custom.guides.append.{topic}[{idx}]",
            )
            if file_err:
                errors.append(file_err)
            elif target is not None:
                resolved_list.append(
                    {
                        "ref": entry["ref"],
                        "origin": "append",
                        "when": entry["when"],
                        "resolved_path": target.as_posix(),
                    }
                )
        resolved_guides[topic] = resolved_list

    for src_ref, (ov_prefix, ov_rel) in guide_overrides.items():
        if src_ref not in used_overrides:
            warnings.append(f"unused guide override (not present in guides): {src_ref}")
            _, file_err = resolve_ref_file(
                ov_prefix,
                ov_rel,
                source_root=source_root,
                project_root=project_root,
                field_label=f"custom.guides.overrides['{src_ref}']",
            )
            if file_err:
                errors.append(file_err)

    resolved_protocols: dict[str, list[dict[str, str]]] = {}
    all_protocol_topics = list(dict.fromkeys([*protocols_raw.keys(), *protocol_append.keys()]))
    for stage in all_protocol_topics:
        resolved_list = []
        for idx, entry in enumerate(protocols_raw.get(stage, [])):
            target, file_err = resolve_ref_file(
                entry["prefix"],
                entry["rel"],
                source_root=source_root,
                project_root=project_root,
                field_label=f"protocols.{stage}[{idx}]",
            )
            if file_err:
                errors.append(file_err)
            elif target is not None:
                resolved_list.append(
                    {
                        "ref": entry["ref"],
                        "origin": "source",
                        "when": entry["when"],
                        "resolved_path": target.as_posix(),
                    }
                )
        for idx, entry in enumerate(protocol_append.get(stage, [])):
            target, file_err = resolve_ref_file(
                entry["prefix"],
                entry["rel"],
                source_root=source_root,
                project_root=project_root,
                field_label=f"custom.protocols.append.{stage}[{idx}]",
            )
            if file_err:
                errors.append(file_err)
            elif target is not None:
                resolved_list.append(
                    {
                        "ref": entry["ref"],
                        "origin": "append",
                        "when": entry["when"],
                        "resolved_path": target.as_posix(),
                    }
                )
        resolved_protocols[stage] = resolved_list

    topic_filter = set(topics) if topics else None
    if topic_filter is not None:
        resolved_guides = {k: v for k, v in resolved_guides.items() if k in topic_filter}
        resolved_protocols = {k: v for k, v in resolved_protocols.items() if k in topic_filter}

    resolved_output: dict[str, Any] = {}
    if kind in ("all", "guides"):
        resolved_output["guides"] = resolved_guides
    if kind in ("all", "protocols"):
        resolved_output["protocols"] = resolved_protocols

    return {
        "status": "error" if errors else "ok",
        "source_root": source_root.as_posix() if source_root else None,
        "source_from": source_from,
        "config_path": cfg_path.as_posix(),
        "domains": domains,
        "supported_phases": supported_phases,
        "resolved": resolved_output,
        "errors": errors,
        "warnings": warnings,
        "legacy_artifacts": legacy_artifacts,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="Target project root directory")
    parser.add_argument("--source", type=Path, default=None, help="Explicit t-tools source root directory")
    parser.add_argument("--config", type=Path, default=None, help="Override path to .agents/t-tools.json")
    parser.add_argument("--kind", choices=("all", "guides", "protocols"), default="all", help="Filter output section")
    parser.add_argument("--topic", action="append", default=None, help="Filter by topic/stage (repeatable)")
    parser.add_argument("--check", action="store_true", help="Return summary counts instead of full resolved list")
    args = parser.parse_args(argv)

    result = resolve_project_config(
        args.project,
        explicit_source=args.source,
        config_path=args.config,
        kind=args.kind,
        topics=args.topic,
    )
    if args.check:
        resolved = result.pop("resolved")
        result["counts"] = {
            section: sum(len(entries) for entries in groups.values())
            for section, groups in resolved.items()
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
