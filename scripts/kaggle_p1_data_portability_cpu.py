"""Rebuild and semantically audit the P1 dataset on Kaggle CPU infrastructure."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import zlib

import numpy as np
import PIL
import scipy
import tifffile


WORKING = Path("/kaggle/working")
PROJECT = WORKING / "project"
EXPORT = WORKING / "p1_data_portability_cpu_v1"
EXPECTED_COMMIT = "fed3c1a5a96ba568d6e8a9dca3d3c11767a83983"
EXPECTED_LOCAL_SEMANTIC_SHA256 = (
    "e6083270877bb740c469b3a10ce14f63669397ba47672c1613d3f38d8e6b472a"
)
PREPROCESSING_PINS = {
    "numpy": "2.4.6",
    "scipy": "1.17.1",
    "pillow": "13.0.0",
    "tifffile": "2026.3.3",
}


def command_output(command: list[str]) -> str:
    return subprocess.run(command, check=True, text=True, capture_output=True).stdout


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def canonical_dataset_digest(directory: Path) -> dict[str, object]:
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    overall = hashlib.sha256()
    records = []
    for record in manifest["records"]:
        metadata = {
            key: record[key]
            for key in (
                "experiment_id",
                "specimen_id",
                "field_id",
                "condition",
                "source",
                "file",
            )
        }
        record_digest = hashlib.sha256()
        encoded = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode()
        record_digest.update(len(encoded).to_bytes(8, "big"))
        record_digest.update(encoded)
        npz_path = directory / record["file"]
        with np.load(npz_path, allow_pickle=False) as arrays:
            array_records = []
            for name in sorted(arrays.files):
                array = np.ascontiguousarray(arrays[name])
                header = json.dumps(
                    {
                        "name": name,
                        "dtype": array.dtype.str,
                        "shape": list(array.shape),
                    },
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
                payload = array.tobytes(order="C")
                record_digest.update(len(header).to_bytes(8, "big"))
                record_digest.update(header)
                record_digest.update(len(payload).to_bytes(8, "big"))
                record_digest.update(payload)
                array_records.append(
                    {
                        "name": name,
                        "dtype": array.dtype.str,
                        "shape": list(array.shape),
                        "content_sha256": hashlib.sha256(payload).hexdigest(),
                    }
                )
        digest = record_digest.hexdigest()
        overall.update(bytes.fromhex(digest))
        records.append(
            {
                **metadata,
                "npz_sha256": sha256(npz_path),
                "semantic_sha256": digest,
                "arrays": array_records,
            }
        )
    return {
        "schema_version": 1,
        "records": records,
        "record_count": len(records),
        "manifest_file_sha256": sha256(manifest_path),
        "semantic_dataset_sha256": overall.hexdigest(),
    }


def run_stage(
    name: str,
    command: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> str:
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
    )
    (EXPORT / f"{name}_stdout.log").write_text(
        completed.stdout, encoding="utf-8"
    )
    (EXPORT / f"{name}_stderr.log").write_text(
        completed.stderr, encoding="utf-8"
    )
    if completed.returncode:
        raise RuntimeError(f"{name} failed with exit code {completed.returncode}")
    return completed.stdout


if PROJECT.exists() or EXPORT.exists():
    raise FileExistsError("Working output already exists")
EXPORT.mkdir()
environment = {
    "observed_at_utc": datetime.now(timezone.utc).isoformat(),
    "designation": "processed-data portability diagnostic only",
    "kernel_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "python": sys.version,
    "platform": platform.platform(),
    "numpy": np.__version__,
    "scipy": scipy.__version__,
    "pillow": PIL.__version__,
    "tifffile": tifffile.__version__,
    "zlib": zlib.ZLIB_VERSION,
    "preprocessing_version_request": PREPROCESSING_PINS,
    "scientific_slots_completed": 0,
    "outer_test_outcomes_opened": False,
}
write_json(EXPORT / "environment.json", environment)
stage = "git_init"
observed_commit: str | None = None
try:
    PROJECT.mkdir()
    run_stage("git_init", ["git", "-C", str(PROJECT), "init"])
    run_stage(
        "git_remote",
        [
            "git",
            "-C",
            str(PROJECT),
            "remote",
            "add",
            "origin",
            "https://github.com/build-the-future-11/CA-JEPA.git",
        ],
    )
    stage = "git_fetch"
    run_stage(
        "git_fetch",
        ["git", "-C", str(PROJECT), "fetch", "--depth", "1", "origin", EXPECTED_COMMIT],
    )
    run_stage(
        "git_checkout",
        ["git", "-C", str(PROJECT), "checkout", "--detach", "FETCH_HEAD"],
    )
    observed_commit = command_output(
        ["git", "-C", str(PROJECT), "rev-parse", "HEAD"]
    ).strip()
    if observed_commit != EXPECTED_COMMIT:
        raise RuntimeError(f"Unexpected source commit: {observed_commit}")
    run_environment = os.environ.copy()
    run_environment["PYTHONPATH"] = str(PROJECT / "src")
    stage = "fetch_public_data"
    run_stage(
        "fetch_public_data",
        [
            sys.executable,
            str(PROJECT / "scripts/fetch_public_data.py"),
            "--root",
            str(PROJECT / "data/public/source"),
            "--workers",
            "3",
            "--refresh-metadata",
        ],
        cwd=PROJECT,
        env=run_environment,
    )
    stage = "pin_preprocessing_dependencies"
    run_stage(
        "pin_preprocessing_dependencies",
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--quiet",
            "--upgrade",
            "--only-binary=:all:",
            *(f"{name}=={version}" for name, version in PREPROCESSING_PINS.items()),
        ],
        cwd=PROJECT,
        env=run_environment,
    )
    pinned_versions = json.loads(
        run_stage(
            "pinned_preprocessing_versions",
            [
                sys.executable,
                "-c",
                (
                    "import json,numpy,scipy,PIL,tifffile;"
                    "print(json.dumps({'numpy':numpy.__version__,'scipy':scipy.__version__,"
                    "'pillow':PIL.__version__,'tifffile':tifffile.__version__},sort_keys=True))"
                ),
            ],
            cwd=PROJECT,
            env=run_environment,
        )
    )
    if pinned_versions != PREPROCESSING_PINS:
        raise RuntimeError(f"Pinned preprocessing versions changed: {pinned_versions}")
    stage = "prepare_public_data"
    run_stage(
        "prepare_public_data",
        [
            sys.executable,
            str(PROJECT / "scripts/prepare_public_data.py"),
            "--source",
            str(PROJECT / "data/public/source"),
            "--output",
            str(PROJECT / "data/public/processed_index_256"),
            "--image-size",
            "256",
            "--clock",
            "index",
        ],
        cwd=PROJECT,
        env=run_environment,
    )
    stage = "semantic_audit"
    diagnostic = canonical_dataset_digest(
        PROJECT / "data/public/processed_index_256"
    )
    write_json(EXPORT / "p1_dataset_rebuild_diagnostic.json", diagnostic)
    observed_semantic = str(diagnostic["semantic_dataset_sha256"])
    execution = {
        "schema_version": 1,
        "status": "completed_diagnostic",
        "source_commit": observed_commit,
        "kernel_source_sha256": environment["kernel_source_sha256"],
        "local_semantic_dataset_sha256": EXPECTED_LOCAL_SEMANTIC_SHA256,
        "observed_semantic_dataset_sha256": observed_semantic,
        "semantic_match": observed_semantic == EXPECTED_LOCAL_SEMANTIC_SHA256,
        "pinned_preprocessing_versions": pinned_versions,
        "scientific_slots_completed": 0,
        "outer_test_outcomes_opened": False,
        "truth_boundary": (
            "CPU preprocessing evidence only. This is not CUDA/BF16 admission, "
            "a compute pilot, a scientific refit, or a protocol amendment."
        ),
    }
    write_json(EXPORT / "execution.json", execution)
except Exception as error:
    write_json(
        EXPORT / "failure.json",
        {
            "schema_version": 1,
            "status": "failed_diagnostic",
            "stage": stage,
            "source_commit": observed_commit,
            "kernel_source_sha256": environment["kernel_source_sha256"],
            "error_type": type(error).__name__,
            "error": str(error),
            "scientific_slots_completed": 0,
            "outer_test_outcomes_opened": False,
        },
    )
    raise
finally:
    if PROJECT.exists():
        shutil.rmtree(PROJECT)

print(json.dumps(execution, indent=2, sort_keys=True))
