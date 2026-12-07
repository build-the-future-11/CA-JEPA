"""Allowlist-based public artifact construction and restricted-content audit."""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import shutil
from pathlib import Path
from typing import Any


TEXT_SUFFIXES = {".cfg", ".csv", ".ini", ".json", ".md", ".py", ".rst", ".toml", ".txt", ".yaml", ".yml"}


def load_policy(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        policy = json.load(handle)
    required = {"schema_version", "include_globs", "deny_globs", "secret_patterns", "required_files"}
    if not isinstance(policy, dict) or set(policy) != required or policy["schema_version"] != 1:
        raise ValueError("Invalid distribution policy")
    for key in required - {"schema_version"}:
        if not isinstance(policy[key], list) or any(not isinstance(item, str) for item in policy[key]):
            raise ValueError(f"{key} must be a string list")
    return policy


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _matches(path: str, patterns: list[str]) -> bool:
    for pattern in patterns:
        if fnmatch.fnmatchcase(path, pattern):
            return True
        # ``fnmatch`` requires at least one slash for a leading ``**/``.
        # Distribution policies use that form to mean "at any depth",
        # including the distribution root.
        if pattern.startswith("**/") and fnmatch.fnmatchcase(path, pattern[3:]):
            return True
    return False


def select_distribution_files(root: Path, policy: dict[str, Any]) -> list[Path]:
    selected = []
    for path in sorted(candidate for candidate in root.rglob("*") if candidate.is_file()):
        relative = path.relative_to(root).as_posix()
        if _matches(relative, policy["deny_globs"]):
            continue
        if _matches(relative, policy["include_globs"]):
            selected.append(path)
    return selected


def audit_distribution(root: Path, policy: dict[str, Any]) -> dict[str, Any]:
    if not root.is_dir():
        raise NotADirectoryError(root)
    problems: list[dict[str, str]] = []
    files = sorted(path for path in root.rglob("*") if path.is_file())
    for required in policy["required_files"]:
        if not (root / required).is_file():
            problems.append({"path": required, "reason": "missing_required_file"})
    compiled = [re.compile(pattern) for pattern in policy["secret_patterns"]]
    hashes: dict[str, str] = {}
    for path in files:
        relative = path.relative_to(root).as_posix()
        hashes[relative] = sha256_file(path)
        if _matches(relative, policy["deny_globs"]):
            problems.append({"path": relative, "reason": "denied_path"})
        if path.suffix.lower() in TEXT_SUFFIXES and path.stat().st_size <= 10 * 1024 * 1024:
            text = path.read_text(encoding="utf-8", errors="replace")
            for pattern in compiled:
                if pattern.search(text):
                    problems.append({"path": relative, "reason": f"secret_pattern:{pattern.pattern}"})
    return {
        "schema_version": 1,
        "status": "passed" if not problems else "failed",
        "files": len(files),
        "bytes": sum(path.stat().st_size for path in files),
        "problems": problems,
        "hashes": hashes,
    }


def build_distribution(source: Path, destination: Path, policy: dict[str, Any]) -> dict[str, Any]:
    if destination.exists():
        raise FileExistsError(destination)
    selected = select_distribution_files(source, policy)
    destination.mkdir(parents=True, exist_ok=False)
    try:
        for path in selected:
            relative = path.relative_to(source)
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        report = audit_distribution(destination, policy)
        if report["status"] != "passed":
            raise ValueError("Constructed distribution failed audit")
        report_without_hashes = {key: value for key, value in report.items() if key != "hashes"}
        temporary = destination / f".distribution_receipt.json.tmp-{os.getpid()}"
        temporary.write_text(json.dumps(report_without_hashes, indent=2, sort_keys=True) + "\n")
        os.replace(temporary, destination / "distribution_receipt.json")
        return report
    except BaseException:
        shutil.rmtree(destination)
        raise
