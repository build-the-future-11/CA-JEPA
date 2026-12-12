"""Immutable, receipt-first execution support for declared research matrices."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]


SCHEMA_VERSION = 1
_LEDGER_LOCK = threading.Lock()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_json(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp-{os.getpid()}-{threading.get_ident()}")
    try:
        with temporary.open("xb") as handle:
            handle.write(_canonical_json(value))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def append_ledger(study: Path, event: dict[str, Any]) -> None:
    record = {"created_utc": utc_now(), **event}
    payload = json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
    with _LEDGER_LOCK:
        with (study / "ledger.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())


def load_document(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError("Study specification must be a mapping")
    return value


def _safe_relative_path(root: Path, raw: str, *, must_exist: bool = True) -> Path:
    if not isinstance(raw, str) or not raw or Path(raw).is_absolute():
        raise ValueError(f"Expected a nonempty repository-relative path, received {raw!r}")
    resolved = (root / raw).resolve()
    try:
        resolved.relative_to(root)
    except ValueError as error:
        raise ValueError(f"Path leaves repository root: {raw}") from error
    if must_exist and not resolved.exists():
        raise FileNotFoundError(raw)
    return resolved


def _path_manifest(root: Path, entries: list[str]) -> dict[str, str]:
    manifest: dict[str, str] = {}
    for raw in entries:
        resolved = _safe_relative_path(root, raw)
        paths = [resolved] if resolved.is_file() else sorted(path for path in resolved.rglob("*") if path.is_file())
        if not paths:
            raise ValueError(f"Declared path contains no files: {raw}")
        for path in paths:
            relative = path.relative_to(root).as_posix()
            if relative in manifest:
                raise ValueError(f"Duplicate declared file: {relative}")
            manifest[relative] = sha256_file(path)
    return manifest


def _environment() -> dict[str, Any]:
    packages: dict[str, str | None] = {}
    for name in ("numpy", "PyYAML", "torch"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    return {
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "packages": packages,
    }


def validate_specification(spec: dict[str, Any]) -> None:
    allowed = {"schema_version", "study_id", "project", "protocol", "sources", "data", "matrix"}
    unknown = sorted(set(spec) - allowed)
    if unknown:
        raise ValueError(f"Unknown study specification keys: {unknown}")
    if spec.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"schema_version must equal {SCHEMA_VERSION}")
    for key in ("study_id", "project"):
        if not isinstance(spec.get(key), str) or not spec[key].strip():
            raise ValueError(f"{key} must be a nonempty string")
    if not isinstance(spec.get("protocol"), dict):
        raise ValueError("protocol must be a mapping")
    for key in ("sources", "data", "matrix"):
        if not isinstance(spec.get(key), list):
            raise ValueError(f"{key} must be a list")
    for key in ("sources", "data"):
        if any(not isinstance(item, str) or not item for item in spec[key]):
            raise ValueError(f"{key} entries must be nonempty paths")
    seen: set[str] = set()
    for slot in spec["matrix"]:
        if not isinstance(slot, dict):
            raise ValueError("Each matrix entry must be a mapping")
        unknown_slot = sorted(set(slot) - {"slot_id", "command", "env", "accepted_exit_codes"})
        if unknown_slot:
            raise ValueError(f"Unknown matrix keys: {unknown_slot}")
        slot_id = slot.get("slot_id")
        if not isinstance(slot_id, str) or not slot_id or "/" in slot_id or slot_id in {".", ".."}:
            raise ValueError("slot_id must be a safe nonempty path component")
        if slot_id in seen:
            raise ValueError(f"Duplicate slot_id: {slot_id}")
        seen.add(slot_id)
        command = slot.get("command")
        if not isinstance(command, list) or not command or any(not isinstance(arg, str) or not arg for arg in command):
            raise ValueError(f"Slot {slot_id} command must be a nonempty string list")
        env = slot.get("env", {})
        if not isinstance(env, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in env.items()):
            raise ValueError(f"Slot {slot_id} env must map strings to strings")
        exit_codes = slot.get("accepted_exit_codes", [0])
        if (
            not isinstance(exit_codes, list)
            or not exit_codes
            or any(isinstance(code, bool) or not isinstance(code, int) for code in exit_codes)
        ):
            raise ValueError(f"Slot {slot_id} accepted_exit_codes must be a nonempty integer list")


def freeze_study(specification: Path, output: Path, repository_root: Path) -> dict[str, Any]:
    root = repository_root.resolve()
    spec = load_document(specification)
    validate_specification(spec)
    source_manifest = _path_manifest(root, spec["sources"])
    data_manifest = _path_manifest(root, spec["data"])
    if output.exists():
        raise FileExistsError(f"Study output already exists: {output}")
    output.mkdir(parents=True, exist_ok=False)
    try:
        protocol = {
            "schema_version": SCHEMA_VERSION,
            "study_id": spec["study_id"],
            "project": spec["project"],
            "frozen_utc": utc_now(),
            **spec["protocol"],
        }
        matrix = {"schema_version": SCHEMA_VERSION, "slots": spec["matrix"]}
        atomic_json(output / "protocol.json", protocol)
        atomic_json(output / "source_manifest.json", source_manifest)
        atomic_json(output / "data_manifest.json", data_manifest)
        atomic_json(output / "environment.json", _environment())
        atomic_json(output / "matrix.json", matrix)
        (output / "runs").mkdir()
        (output / "ledger.jsonl").touch(exist_ok=False)
        append_ledger(
            output,
            {
                "event": "study_frozen",
                "study_id": spec["study_id"],
                "project": spec["project"],
                "declared_slots": len(spec["matrix"]),
            },
        )
        receipt = {
            "status": "frozen",
            "schema_version": SCHEMA_VERSION,
            "specification_sha256": sha256_file(specification),
            "artifacts": {
                name: sha256_file(output / name)
                for name in (
                    "protocol.json",
                    "source_manifest.json",
                    "data_manifest.json",
                    "environment.json",
                    "matrix.json",
                )
            },
        }
        atomic_json(output / "freeze_receipt.json", receipt)
        return receipt
    except BaseException:
        shutil.rmtree(output)
        raise


def _read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def verify_frozen_inputs(study: Path, repository_root: Path) -> list[str]:
    root = repository_root.resolve()
    problems = []
    for manifest_name in ("source_manifest.json", "data_manifest.json"):
        manifest = _read_json(study / manifest_name)
        if not isinstance(manifest, dict):
            problems.append(f"{manifest_name}: not a mapping")
            continue
        for raw, expected in manifest.items():
            try:
                path = _safe_relative_path(root, raw)
            except (ValueError, FileNotFoundError) as error:
                problems.append(f"{raw}: {error}")
                continue
            observed = sha256_file(path)
            if observed != expected:
                problems.append(f"{raw}: sha256 {observed} != {expected}")
    return problems


def _format_mapping(value: str, mapping: dict[str, str]) -> str:
    try:
        return value.format_map(mapping)
    except KeyError as error:
        raise ValueError(f"Unknown command placeholder: {error.args[0]}") from error


def _run_slot(
    study: Path,
    root: Path,
    slot: dict[str, Any],
    retry_failed: bool,
) -> dict[str, Any]:
    slot_id = slot["slot_id"]
    slot_dir = study / "runs" / slot_id
    slot_dir.mkdir(parents=True, exist_ok=True)
    completion = slot_dir / "completion.json"
    if completion.exists():
        return {"slot_id": slot_id, "status": "reused_complete"}
    attempts = sorted(path for path in slot_dir.glob("attempt-*") if path.is_dir())
    if attempts and not retry_failed:
        return {"slot_id": slot_id, "status": "blocked_failed_attempt"}
    attempt_number = len(attempts) + 1
    attempt_dir = slot_dir / f"attempt-{attempt_number:03d}"
    attempt_dir.mkdir(exist_ok=False)
    mapping = {
        "study_dir": str(study.resolve()),
        "slot_dir": str(slot_dir.resolve()),
        "attempt_dir": str(attempt_dir.resolve()),
        "repo_root": str(root.resolve()),
    }
    command = [_format_mapping(arg, mapping) for arg in slot["command"]]
    environment = os.environ.copy()
    environment.update({key: _format_mapping(value, mapping) for key, value in slot.get("env", {}).items()})
    started = utc_now()
    attempt = {
        "slot_id": slot_id,
        "attempt": attempt_number,
        "started_utc": started,
        "command": command,
        "env_overrides": slot.get("env", {}),
        "accepted_exit_codes": slot.get("accepted_exit_codes", [0]),
    }
    atomic_json(attempt_dir / "attempt.json", attempt)
    append_ledger(study, {"event": "slot_started", "slot_id": slot_id, "attempt": attempt_number})
    stdout_path = attempt_dir / "stdout.log"
    stderr_path = attempt_dir / "stderr.log"
    with stdout_path.open("wb") as stdout, stderr_path.open("wb") as stderr:
        process = subprocess.run(command, cwd=root, env=environment, stdout=stdout, stderr=stderr, check=False)
    result = {
        **attempt,
        "completed_utc": utc_now(),
        "returncode": process.returncode,
        "stdout_sha256": sha256_file(stdout_path),
        "stderr_sha256": sha256_file(stderr_path),
    }
    accepted = process.returncode in slot.get("accepted_exit_codes", [0])
    if accepted:
        result["status"] = "passed"
        atomic_json(attempt_dir / "result.json", result)
        atomic_json(
            completion,
            {
                "status": "passed",
                "slot_id": slot_id,
                "selected_attempt": attempt_number,
                "result_sha256": sha256_file(attempt_dir / "result.json"),
            },
        )
        append_ledger(study, {"event": "slot_passed", "slot_id": slot_id, "attempt": attempt_number})
        return {"slot_id": slot_id, "status": "passed", "returncode": process.returncode}
    result["status"] = "failed"
    atomic_json(attempt_dir / "failure.json", result)
    append_ledger(
        study,
        {"event": "slot_failed", "slot_id": slot_id, "attempt": attempt_number, "returncode": process.returncode},
    )
    return {"slot_id": slot_id, "status": "failed", "returncode": process.returncode}


def run_matrix(
    study: Path,
    repository_root: Path,
    *,
    max_workers: int = 1,
    retry_failed: bool = False,
) -> list[dict[str, Any]]:
    if isinstance(max_workers, bool) or max_workers < 1:
        raise ValueError("max_workers must be a positive integer")
    problems = verify_frozen_inputs(study, repository_root)
    if problems:
        raise ValueError("Frozen input verification failed: " + "; ".join(problems))
    matrix = _read_json(study / "matrix.json")
    slots = matrix.get("slots")
    if not isinstance(slots, list):
        raise ValueError("matrix.json does not contain a slot list")
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(_run_slot, study, repository_root.resolve(), slot, retry_failed): slot["slot_id"]
            for slot in slots
        }
        for future in as_completed(futures):
            results.append(future.result())
    results.sort(key=lambda item: item["slot_id"])
    atomic_json(study / "last_dispatch.json", {"completed_utc": utc_now(), "results": results})
    return results


def reconcile_study(study: Path, repository_root: Path) -> dict[str, Any]:
    problems = verify_frozen_inputs(study, repository_root)
    matrix = _read_json(study / "matrix.json")
    slots = matrix.get("slots", [])
    completed: list[str] = []
    incomplete: list[dict[str, Any]] = []
    for slot in slots:
        slot_id = slot["slot_id"]
        slot_dir = study / "runs" / slot_id
        completion_path = slot_dir / "completion.json"
        if not completion_path.exists():
            failures = sorted(path.as_posix() for path in slot_dir.glob("attempt-*/failure.json"))
            incomplete.append({"slot_id": slot_id, "failures": failures})
            continue
        completion = _read_json(completion_path)
        attempt_number = completion.get("selected_attempt")
        if isinstance(attempt_number, bool) or not isinstance(attempt_number, int) or attempt_number < 1:
            incomplete.append({"slot_id": slot_id, "reason": "invalid selected attempt"})
            continue
        result_path = slot_dir / f"attempt-{attempt_number:03d}" / "result.json"
        if completion.get("status") != "passed" or not result_path.is_file():
            incomplete.append({"slot_id": slot_id, "reason": "invalid completion receipt"})
            continue
        if sha256_file(result_path) != completion.get("result_sha256"):
            incomplete.append({"slot_id": slot_id, "reason": "changed result receipt"})
            continue
        attempt_path = result_path.with_name("attempt.json")
        stdout_path = result_path.with_name("stdout.log")
        stderr_path = result_path.with_name("stderr.log")
        if not attempt_path.is_file() or not stdout_path.is_file() or not stderr_path.is_file():
            incomplete.append({"slot_id": slot_id, "reason": "missing attempt transcript"})
            continue
        attempt = _read_json(attempt_path)
        result = _read_json(result_path)
        immutable_attempt_fields = ("slot_id", "attempt", "started_utc", "command", "env_overrides", "accepted_exit_codes")
        if any(result.get(key) != attempt.get(key) for key in immutable_attempt_fields):
            incomplete.append({"slot_id": slot_id, "reason": "attempt and result receipts disagree"})
            continue
        accepted_exit_codes = slot.get("accepted_exit_codes", [0])
        if (
            result.get("status") != "passed"
            or result.get("slot_id") != slot_id
            or result.get("attempt") != attempt_number
            or result.get("returncode") not in accepted_exit_codes
        ):
            incomplete.append({"slot_id": slot_id, "reason": "invalid successful result receipt"})
            continue
        if result.get("stdout_sha256") != sha256_file(stdout_path):
            incomplete.append({"slot_id": slot_id, "reason": "changed stdout transcript"})
            continue
        if result.get("stderr_sha256") != sha256_file(stderr_path):
            incomplete.append({"slot_id": slot_id, "reason": "changed stderr transcript"})
            continue
        completed.append(slot_id)
    status = "complete" if not problems and not incomplete and len(completed) == len(slots) else "incomplete"
    reconciliation = {
        "schema_version": SCHEMA_VERSION,
        "created_utc": utc_now(),
        "status": status,
        "declared_slots": len(slots),
        "completed_slots": len(completed),
        "completed": completed,
        "incomplete": incomplete,
        "input_problems": problems,
    }
    atomic_json(study / "reconciliation.json", reconciliation)
    append_ledger(study, {"event": "study_reconciled", "status": status, "completed_slots": len(completed)})
    return reconciliation


def package_study(study: Path, output: Path, repository_root: Path) -> dict[str, Any]:
    if output.exists() or output.with_suffix(output.suffix + ".receipt.json").exists():
        raise FileExistsError(f"Package output already exists: {output}")
    reconciliation = reconcile_study(study, repository_root)
    if reconciliation["status"] != "complete":
        raise RuntimeError("Refusing to package an incomplete study")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    try:
        with tarfile.open(temporary, "w:gz") as archive:
            archive.add(study, arcname=study.name, recursive=True)
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    receipt = {
        "schema_version": SCHEMA_VERSION,
        "status": "packaged",
        "created_utc": utc_now(),
        "study": study.name,
        "archive": output.name,
        "bytes": output.stat().st_size,
        "sha256": sha256_file(output),
        "reconciliation_sha256": sha256_file(study / "reconciliation.json"),
    }
    receipt_path = output.with_suffix(output.suffix + ".receipt.json")
    atomic_json(receipt_path, receipt)
    append_ledger(study, {"event": "study_packaged", "archive_sha256": receipt["sha256"]})
    return receipt
