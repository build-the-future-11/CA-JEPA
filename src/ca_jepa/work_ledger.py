"""Structural/evidence-presence audit; never infers scientific task completion."""
from __future__ import annotations

from collections import Counter
import hashlib
from pathlib import Path
import re


def audit_ledger(payload, root):
    root = Path(root).resolve()
    errors, warnings, hashes = [], [], {}
    if not isinstance(payload, dict):
        payload = {}
        errors.append("Ledger must be an object")
    if not isinstance(payload.get("research_complete"), bool):
        errors.append("research_complete must be an explicit boolean")
    items = payload.get("items", [])
    if not isinstance(items, list) or not items:
        errors.append("Ledger requires a nonempty item list")
        items = []
    if any(not isinstance(row, dict) for row in items):
        errors.append("Every item must be an object")
        items = [row for row in items if isinstance(row, dict)]
    ids = [row.get("id") for row in items]
    if any(not isinstance(identifier, str) or not re.fullmatch(r"[A-Z]\d{2}", identifier) for identifier in ids):
        errors.append("Invalid task ID")
    valid_ids = [identifier for identifier in ids if isinstance(identifier, str)
                 and re.fullmatch(r"[A-Z]\d{2}", identifier)]
    if len(valid_ids) != len(set(valid_ids)):
        errors.append("Duplicate task IDs")
    items = [row for row in items if isinstance(row.get("id"), str)
             and re.fullmatch(r"[A-Z]\d{2}", row["id"])]
    rows = {row["id"]: row for row in items}
    counts = dict(Counter(row.get("status") if isinstance(row.get("status"), str)
                          else "INVALID_STATUS" for row in items))
    if counts != payload.get("counts"):
        errors.append("Stored counts do not match items")
    dependencies = {}
    for row in items:
        identifier = row["id"]
        if not isinstance(row.get("status"), str) or row["status"] not in {"DONE", "OPEN", "EXTERNAL", "RUNNING"}:
            errors.append(f"{identifier}: invalid status")
        for key in ("task", "completion_criterion", "section", "priority"):
            if not row.get(key):
                errors.append(f"{identifier}: missing {key}")
        raw_deps = row.get("depends_on", "")
        if not isinstance(raw_deps, str):
            errors.append(f"{identifier}: dependencies must be a semicolon-separated string")
            raw_deps = ""
        deps = [value.strip() for value in raw_deps.split(";") if value.strip()]
        dependencies[identifier] = deps
        for dep in deps:
            if dep not in rows:
                errors.append(f"{identifier}: unknown dependency {dep}")
            elif row.get("status") == "DONE" and rows[dep].get("status") != "DONE":
                warnings.append(f"{identifier}: completed task retains unfinished dependency {dep}; check phase/scope")
        evidence = row.get("evidence", "")
        if not isinstance(evidence, str):
            errors.append(f"{identifier}: evidence must be a relative path string")
            evidence = ""
        if row.get("status") == "DONE" and not evidence:
            errors.append(f"{identifier}: DONE requires an evidence file")
        if evidence:
            if "\0" in evidence:
                errors.append(f"{identifier}: invalid evidence path")
                continue
            path = (root / evidence).resolve()
            if not path.is_relative_to(root) or Path(evidence).is_absolute():
                errors.append(f"{identifier}: evidence escapes project")
            elif not path.is_file():
                errors.append(f"{identifier}: missing evidence {evidence}")
            elif evidence not in hashes:
                result = hashlib.sha256()
                try:
                    with path.open("rb") as stream:
                        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                            result.update(chunk)
                    hashes[evidence] = result.hexdigest()
                except OSError as exc:
                    errors.append(f"{identifier}: unreadable evidence {evidence}: {type(exc).__name__}")
    visiting, visited = set(), set()

    def visit(identifier):
        if identifier in visiting:
            errors.append(f"Dependency cycle at {identifier}")
            return
        if identifier in visited:
            return
        visiting.add(identifier)
        for dep in dependencies.get(identifier, []):
            visit(dep)
        visiting.remove(identifier)
        visited.add(identifier)

    for identifier in rows:
        visit(identifier)
    unfinished = []
    for row in items:
        if row.get("status") != "DONE":
            unfinished.append({**row, "unresolved_dependencies": [dep for dep in dependencies[row["id"]]
                               if dep not in rows or rows[dep].get("status") != "DONE"]})
    if payload.get("research_complete") is True and unfinished:
        errors.append("Research marked complete with unfinished work")
    return {"status": "passed" if not errors else "failed", "counts": counts,
            "errors": errors, "warnings": warnings, "evidence_sha256": hashes,
            "remaining_work": unfinished,
            "scope": "Structural integrity and evidence-file identity only; claims and external prerequisites need review"}
