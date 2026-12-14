from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

import torch


WORKING = Path("/kaggle/working")
PROJECT = WORKING / "project"
EXPORT = WORKING / "p3_transfer_stage1_export_v1"
OUTPUT_RELATIVE = Path(
    "results/conference_ready_20261207/P3/transfer_stage1_execution_v2"
)
OUTPUT = PROJECT / OUTPUT_RELATIVE

# Explicitly authorized on 2026-12-13 after the P3 v2 protocol metadata was
# published and the scientific runner passed local and hosted verification.
EXPECTED_COMMIT = "4f0607c0432c073cea28d1242666713453378291"
SLOT_ID = "outer-0-frozen-pre-101-forecast-11"
INPUT_ROOT = Path("/kaggle/input")
FROZEN_DATASET_SLUG = "ca-jepa-p1-frozen-processed-cache-20261213"
EXPECTED_MANIFEST_SHA256 = (
    "16530910cbb13f56058034486c518cc7dd3c3de25a230a074fd76b91038d165a"
)
EXPECTED_RECORD_COUNT = 31
EXPECTED_PROTOCOL_SHA256 = (
    "9487d9dd1edfc694c12dd1cb1c852be2f5e6fcc944b0a4d646167bd51b085539"
)
EXPECTED_RUNNER_SHA256 = (
    "331c5be14bdde10345f2109fb694ad6f708327964c4d0f2fcffc018afe02a805"
)
PROTOCOL_RELATIVE = Path(
    "results/conference_ready_20261207/P3/transfer_stage1_v2/p3_transfer_stage1.json"
)
RUNNER_RELATIVE = Path("scripts/run_p3_transfer_stage1.py")


def command_output(command: list[str]) -> str:
    return subprocess.run(command, check=True, text=True, capture_output=True).stdout


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_expected_commit() -> str:
    if not re.fullmatch(r"[0-9a-f]{40}", EXPECTED_COMMIT):
        raise RuntimeError(
            "P3 external dispatch is not authorized: EXPECTED_COMMIT remains unset"
        )
    return EXPECTED_COMMIT


def kaggle_input_inventory(root: Path) -> dict[str, object]:
    directories = sorted(path.name for path in root.iterdir() if path.is_dir())
    manifests = sorted(str(path.relative_to(root)) for path in root.rglob("manifest.json"))
    return {
        "schema_version": 1,
        "input_root": str(root),
        "top_level_directories": directories,
        "manifest_candidates": manifests,
    }


def discover_bound_dataset(root: Path) -> Path:
    preferred = root / FROZEN_DATASET_SLUG
    candidates = []
    for manifest in sorted(root.rglob("manifest.json")):
        if file_sha256(manifest) == EXPECTED_MANIFEST_SHA256:
            candidates.append(manifest.parent)
    if preferred in candidates:
        return preferred
    if len(candidates) != 1:
        raise FileNotFoundError(
            "Expected exactly one mounted frozen dataset with manifest "
            f"{EXPECTED_MANIFEST_SHA256}; observed {[str(path) for path in candidates]}"
        )
    return candidates[0]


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
        "mounted_directory": str(directory),
        "manifest_sha256": observed_manifest_sha256,
        "verified_record_count": len(records),
        "all_manifest_file_hashes_match": True,
    }


def expected_checkpoint_bindings(protocol: dict[str, object]) -> dict[str, str]:
    bindings: dict[str, str] = {}
    slots = protocol.get("slots")
    if not isinstance(slots, list):
        raise RuntimeError("P3 protocol has no slot list")
    for value in slots:
        if not isinstance(value, dict):
            raise RuntimeError("P3 protocol contains a malformed slot")
        path = value.get("encoder_checkpoint")
        digest = value.get("encoder_checkpoint_sha256")
        if path is None:
            continue
        if not isinstance(path, str) or not isinstance(digest, str):
            raise RuntimeError("P3 checkpoint binding is malformed")
        prior = bindings.setdefault(digest, path)
        if prior != path:
            raise RuntimeError("One P3 checkpoint digest maps to multiple paths")
    if len(bindings) != 5:
        raise RuntimeError(f"Expected five unique P3 checkpoints, observed {len(bindings)}")
    return bindings


def discover_checkpoint_sources(
    root: Path, expected_digests: set[str]
) -> dict[str, Path]:
    matches: dict[str, list[Path]] = {digest: [] for digest in expected_digests}
    for candidate in sorted(root.rglob("best.pt")):
        digest = file_sha256(candidate)
        if digest in matches:
            matches[digest].append(candidate)
    missing = sorted(digest for digest, paths in matches.items() if not paths)
    ambiguous = {
        digest: [str(path) for path in paths]
        for digest, paths in matches.items()
        if len(paths) > 1
    }
    if missing or ambiguous:
        raise RuntimeError(
            f"P3 checkpoint discovery failed: missing={missing}, ambiguous={ambiguous}"
        )
    return {digest: paths[0] for digest, paths in matches.items()}


def install_bound_checkpoints(project: Path, input_root: Path) -> dict[str, object]:
    protocol_path = project / PROTOCOL_RELATIVE
    runner_path = project / RUNNER_RELATIVE
    if file_sha256(protocol_path) != EXPECTED_PROTOCOL_SHA256:
        raise RuntimeError("Published P3 protocol bytes do not match the authorized binding")
    if file_sha256(runner_path) != EXPECTED_RUNNER_SHA256:
        raise RuntimeError("Published P3 runner bytes do not match the authorized binding")
    protocol = json.loads(protocol_path.read_text())
    bindings = expected_checkpoint_bindings(protocol)
    sources = discover_checkpoint_sources(input_root, set(bindings))
    installed = []
    for digest, relative in sorted(bindings.items()):
        destination = project / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sources[digest], destination)
        if file_sha256(destination) != digest:
            raise RuntimeError(f"Installed P3 checkpoint digest changed: {relative}")
        installed.append(
            {
                "path": relative,
                "sha256": digest,
                "source": str(sources[digest]),
            }
        )
    return {
        "schema_version": 1,
        "protocol_sha256": EXPECTED_PROTOCOL_SHA256,
        "runner_sha256": EXPECTED_RUNNER_SHA256,
        "installed_checkpoint_count": len(installed),
        "installed": installed,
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


def observed_outer_test_state(output: Path, stage: str) -> bool | None:
    if stage != "p3_transfer_slot" or not output.exists():
        return False
    values = []
    for path in output.rglob("*.json"):
        try:
            value = json.loads(path.read_text()).get("outer_test_outcomes_opened")
        except (json.JSONDecodeError, OSError):
            continue
        if isinstance(value, bool):
            values.append(value)
    if any(values):
        return True
    return False if values else None


if PROJECT.exists() or EXPORT.exists():
    raise FileExistsError("Working output already exists")
EXPORT.mkdir()
environment = {
    "observed_at_utc": datetime.now(timezone.utc).isoformat(),
    "kernel_source_sha256": file_sha256(Path(__file__)),
    "python": sys.version,
    "platform": platform.platform(),
    "torch": torch.__version__,
    "cuda_available": torch.cuda.is_available(),
    "cuda_device_count": torch.cuda.device_count(),
    "cuda_device_names": [
        torch.cuda.get_device_name(index) for index in range(torch.cuda.device_count())
    ],
    "bf16_reported_supported": (
        torch.cuda.is_bf16_supported() if torch.cuda.is_available() else False
    ),
    "nvidia_smi": command_output(["nvidia-smi"]),
}
write_json(EXPORT / "p3_kaggle_environment.json", environment)
stage = "inventory_kaggle_inputs"
observed_commit: str | None = None
runner_stdout = ""
try:
    write_json(EXPORT / "kaggle_input_inventory.json", kaggle_input_inventory(INPUT_ROOT))
    stage = "authorization_gate"
    expected_commit = validate_expected_commit()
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
        ["git", "-C", str(PROJECT), "fetch", "--depth", "1", "origin", expected_commit],
    )
    run_stage(
        "git_checkout", ["git", "-C", str(PROJECT), "checkout", "--detach", "FETCH_HEAD"]
    )
    observed_commit = command_output(["git", "-C", str(PROJECT), "rev-parse", "HEAD"]).strip()
    if observed_commit != expected_commit:
        raise RuntimeError(f"Unexpected source commit: {observed_commit}")

    stage = "discover_frozen_dataset"
    frozen_dataset = discover_bound_dataset(INPUT_ROOT)
    stage = "verify_frozen_dataset"
    input_verification = verify_bound_dataset(frozen_dataset)
    write_json(EXPORT / "p1_bound_input_verification.json", input_verification)
    processed_data = PROJECT / "data/public/processed_index_256"
    processed_data.parent.mkdir(parents=True, exist_ok=True)
    processed_data.symlink_to(frozen_dataset, target_is_directory=True)

    stage = "install_pretraining_checkpoints"
    checkpoint_verification = install_bound_checkpoints(PROJECT, Path("/kaggle/input"))
    write_json(EXPORT / "p3_checkpoint_verification.json", checkpoint_verification)

    run_environment = os.environ.copy()
    run_environment["PYTHONPATH"] = str(PROJECT / "src")
    stage = "p3_transfer_slot"
    runner_stdout = run_stage(
        "p3_transfer_slot",
        [
            sys.executable,
            str(PROJECT / RUNNER_RELATIVE),
            "--output",
            str(OUTPUT),
            "--slot-id",
            SLOT_ID,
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
            "slot_id": SLOT_ID,
            "input_verification": input_verification,
            "checkpoint_verification": checkpoint_verification,
            "completed_final_slots": 1,
            "completed_shadow_fits": 3,
            "outer_test_outcomes_opened": True,
            "policy_selection_completed": False,
        },
    )
except Exception as error:
    write_json(
        EXPORT / "kernel_failure.json",
        {
            "schema_version": 1,
            "status": "failed_attempt_retained",
            "stage": stage,
            "source_commit": observed_commit,
            "kernel_source_sha256": environment["kernel_source_sha256"],
            "slot_id": SLOT_ID,
            "error_type": type(error).__name__,
            "error": str(error),
            "outer_test_outcomes_opened": observed_outer_test_state(OUTPUT, stage),
            "policy_selection_completed": False,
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

print(runner_stdout)
