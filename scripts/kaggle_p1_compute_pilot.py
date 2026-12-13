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
import torch


WORKING = Path("/kaggle/working")
PROJECT = WORKING / "project"
EXPORT = WORKING / "p1_pilot_export_v1"
OUTPUT_RELATIVE = Path(
    "results/conference_ready_20261207/P1/compute_pilot_cuda_kaggle_v1"
)
OUTPUT = PROJECT / OUTPUT_RELATIVE
EXPECTED_COMMIT = "fed3c1a5a96ba568d6e8a9dca3d3c11767a83983"
FROZEN_DATASET = Path(
    "/kaggle/input/ca-jepa-p1-frozen-processed-cache-20261213"
)
EXPECTED_MANIFEST_SHA256 = (
    "16530910cbb13f56058034486c518cc7dd3c3de25a230a074fd76b91038d165a"
)
EXPECTED_RECORD_COUNT = 31


def command_output(command: list[str]) -> str:
    return subprocess.run(command, check=True, text=True, capture_output=True).stdout


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_bound_dataset(directory: Path) -> dict[str, object]:
    if not directory.is_dir():
        raise FileNotFoundError(f"Missing frozen Kaggle dataset: {directory}")
    manifest_path = directory / "manifest.json"
    observed_manifest_sha256 = file_sha256(manifest_path)
    if observed_manifest_sha256 != EXPECTED_MANIFEST_SHA256:
        raise RuntimeError(
            "Frozen dataset manifest mismatch: "
            f"expected {EXPECTED_MANIFEST_SHA256}, observed {observed_manifest_sha256}"
        )
    manifest = json.loads(manifest_path.read_text())
    records = manifest.get("records", [])
    if len(records) != EXPECTED_RECORD_COUNT:
        raise RuntimeError(
            f"Expected {EXPECTED_RECORD_COUNT} frozen records, observed {len(records)}"
        )
    mismatches = []
    for record in records:
        path = directory / str(record["file"])
        observed = file_sha256(path) if path.is_file() else None
        expected = str(record["sha256"])
        if observed != expected:
            mismatches.append(
                {
                    "file": str(record["file"]),
                    "expected_sha256": expected,
                    "observed_sha256": observed,
                }
            )
    if mismatches:
        raise RuntimeError(f"Frozen dataset file mismatches: {mismatches}")
    return {
        "schema_version": 1,
        "dataset": "ryangomez010/ca-jepa-p1-frozen-processed-cache-20261213",
        "dataset_version": 1,
        "mount": str(directory),
        "manifest_sha256": observed_manifest_sha256,
        "verified_record_count": len(records),
        "all_manifest_file_hashes_match": True,
        "outer_test_outcomes_opened": False,
    }


def canonical_dataset_digest(directory: Path) -> dict[str, object]:
    """Hash semantic array contents independently of NPZ compression bytes."""
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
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
        with np.load(directory / record["file"], allow_pickle=False) as arrays:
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
                "npz_sha256": hashlib.sha256(
                    (directory / record["file"]).read_bytes()
                ).hexdigest(),
                "semantic_sha256": digest,
                "arrays": array_records,
            }
        )
    return {
        "schema_version": 1,
        "records": records,
        "record_count": len(records),
        "manifest_file_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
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
    (EXPORT / f"{name}_stdout.log").write_text(completed.stdout)
    (EXPORT / f"{name}_stderr.log").write_text(completed.stderr)
    if completed.returncode:
        raise RuntimeError(f"{name} failed with exit code {completed.returncode}")
    return completed.stdout


if PROJECT.exists() or EXPORT.exists():
    raise FileExistsError("Working output already exists")
EXPORT.mkdir()
environment = {
    "observed_at_utc": datetime.now(timezone.utc).isoformat(),
    "kernel_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "python": sys.version,
    "platform": platform.platform(),
    "torch": torch.__version__,
    "numpy": np.__version__,
    "scipy": scipy.__version__,
    "pillow": PIL.__version__,
    "tifffile": tifffile.__version__,
    "zlib": zlib.ZLIB_VERSION,
    "cuda_available": torch.cuda.is_available(),
    "cuda_device_count": torch.cuda.device_count(),
    "cuda_device_names": [torch.cuda.get_device_name(index) for index in range(torch.cuda.device_count())],
    "cuda_capabilities": [list(torch.cuda.get_device_capability(index)) for index in range(torch.cuda.device_count())],
    "bf16_reported_supported": torch.cuda.is_bf16_supported() if torch.cuda.is_available() else False,
    "nvidia_smi": command_output(["nvidia-smi"]),
}
write_json(EXPORT / "p1_kaggle_environment.json", environment)
stage = "cuda_admission"
observed_commit: str | None = None
pilot_stdout = ""
try:
    if not torch.cuda.is_available():
        raise RuntimeError("Kaggle did not allocate CUDA; refusing CPU fallback")
    PROJECT.mkdir()
    stage = "git_init"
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
    run_stage("git_checkout", ["git", "-C", str(PROJECT), "checkout", "--detach", "FETCH_HEAD"])
    observed_commit = command_output(["git", "-C", str(PROJECT), "rev-parse", "HEAD"]).strip()
    if observed_commit != EXPECTED_COMMIT:
        raise RuntimeError(f"Unexpected source commit: {observed_commit}")
    run_environment = os.environ.copy()
    run_environment["PYTHONPATH"] = str(PROJECT / "src")
    stage = "verify_frozen_dataset"
    input_verification = verify_bound_dataset(FROZEN_DATASET)
    write_json(EXPORT / "p1_bound_input_verification.json", input_verification)
    processed_data = PROJECT / "data/public/processed_index_256"
    processed_data.parent.mkdir(parents=True, exist_ok=True)
    processed_data.symlink_to(FROZEN_DATASET, target_is_directory=True)
    stage = "p1_compute_pilot"
    pilot_stdout = run_stage(
        "p1_compute_pilot",
        [
            sys.executable,
            str(PROJECT / "scripts/run_p1_compute_pilot.py"),
            "--output",
            str(OUTPUT),
            "--device",
            "cuda",
            "--precision",
            "bf16",
        ],
        cwd=PROJECT,
        env=run_environment,
    )
    write_json(
        EXPORT / "kernel_execution.json",
        {
            "schema_version": 1,
            "status": "completed",
            "source_commit": observed_commit,
            "kernel_source_sha256": environment["kernel_source_sha256"],
            "input_verification": input_verification,
            "outer_test_outcomes_opened": False,
        },
    )
except Exception as error:
    write_json(
        EXPORT / "kernel_failure.json",
        {
            "schema_version": 1,
            "status": "failed_infrastructure",
            "stage": stage,
            "source_commit": observed_commit,
            "kernel_source_sha256": environment["kernel_source_sha256"],
            "error_type": type(error).__name__,
            "error": str(error),
            "outer_test_outcomes_opened": False,
        },
    )
    raise
finally:
    if OUTPUT.exists():
        exported_output = EXPORT / OUTPUT_RELATIVE
        exported_output.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(OUTPUT), str(exported_output))
    if PROJECT.exists():
        shutil.rmtree(PROJECT)

print(pilot_stdout)
