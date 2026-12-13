#!/usr/bin/env python3
"""Freeze P5's 75-fit architecture benchmark without reading outcomes."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SOURCE_UNITS = ROOT / "data_registry/huvec_skov3_v3_physical_units_20261212.json"
QUALIFICATION = ROOT / "results/conference_ready_20261207/P5/architecture_qualification_v1/receipt.json"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P5/architecture_protocol_v1"
SEEDS = [11, 23, 37, 51, 71]
ARCHITECTURES = ["compact_unet_8", "unet_gn16", "deeplabv3plus_r18_os16"]
FOLD_SALT = "ca-jepa-p5-source-physical-units-v1"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def allocate_folds(units: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_partition: dict[str, list[str]] = defaultdict(list)
    for unit in units:
        by_partition[unit["source_partition"]].append(unit["unit_id"])
    assigned: list[list[str]] = [[] for _ in range(5)]
    offset = 0
    for partition in sorted(by_partition):
        ordered = sorted(
            by_partition[partition],
            key=lambda unit: hashlib.sha256(f"{FOLD_SALT}|{unit}".encode()).hexdigest(),
        )
        for index, unit in enumerate(ordered):
            assigned[(offset + index) % 5].append(unit)
        offset = (offset + len(ordered)) % 5
    all_units = {unit["unit_id"] for unit in units}
    folds = []
    seen = []
    for fold_id, test_units in enumerate(assigned):
        test = sorted(test_units)
        train = sorted(all_units.difference(test))
        if not test or set(train) & set(test):
            raise ValueError(f"Invalid P5 source fold {fold_id}")
        seen.extend(test)
        folds.append(
            {
                "outer_fold": fold_id,
                "train_physical_unit_ids": train,
                "test_physical_unit_ids": test,
            }
        )
    if len(seen) != len(set(seen)) or set(seen) != all_units:
        raise ValueError("Each P5 source physical unit must appear in one outer test fold")
    return folds


def freeze(output: Path) -> dict[str, Any]:
    registry = json.loads(SOURCE_UNITS.read_text())
    qualification = json.loads(QUALIFICATION.read_text())
    counts = registry.get("counts", {})
    if registry.get("status") != "verified_physical_unit_registry":
        raise ValueError("P5 physical-unit registry is not verified")
    if counts.get("active_rows") != 1363 or counts.get("active_physical_units") != 152:
        raise ValueError("P5 physical-unit registry counts changed")
    if qualification.get("status") != "passed" or len(qualification.get("architectures", [])) != 3:
        raise ValueError("P5 architecture qualification is not passed")
    source_units = [unit for unit in registry["units"] if unit["cell_line_label"] == "HUVEC"]
    stress_units = [unit for unit in registry["units"] if unit["cell_line_label"] == "SKOV"]
    if len(source_units) != 128 or len(stress_units) != 24:
        raise ValueError("P5 source/stress physical-unit counts changed")
    folds = allocate_folds(source_units)
    parameters = {
        row["architecture"]: {
            "parameters": row["parameters"],
            "trainable_parameters": row["trainable_parameters"],
        }
        for row in qualification["architectures"]
    }
    if set(parameters) != set(ARCHITECTURES):
        raise ValueError("P5 architecture identities changed")
    slots = [
        {
            "slot_id": f"outer-{fold['outer_fold']}-{architecture}-seed-{seed}",
            "outer_fold": fold["outer_fold"],
            "architecture": architecture,
            "seed": seed,
            **parameters[architecture],
        }
        for fold in folds
        for architecture in ARCHITECTURES
        for seed in SEEDS
    ]
    if len(slots) != 75 or len({slot["slot_id"] for slot in slots}) != 75:
        raise ValueError("P5 architecture benchmark must contain 75 unique slots")
    protocol: dict[str, Any] = {
        "schema_version": 1,
        "project": "P5",
        "task": "P5.05",
        "status": "frozen_not_dispatched",
        "frozen_date": "2026-12-12",
        "designation": "exposed physical-unit segmentation development",
        "research_question": (
            "Which predeclared raw-image segmenter provides the strongest acquisition-balanced "
            "source performance under a common schedule without target-domain tuning?"
        ),
        "claim_boundary": (
            "Physical units are not verified biological preparations. SKOV-3 and BBBC019 remain "
            "locked segmentation stress data and cannot establish forecasting or confirmation efficacy."
        ),
        "bindings": {
            "source_unit_registry_sha256": sha256(SOURCE_UNITS),
            "architecture_qualification_sha256": sha256(QUALIFICATION),
            "segmentation_source_sha256": sha256(ROOT / "src/ca_jepa/segmentation.py"),
            "robust_segmentation_source_sha256": sha256(
                ROOT / "src/ca_jepa/robust_segmentation.py"
            ),
            "freeze_script_sha256": sha256(Path(__file__)),
        },
        "data": {
            "dataset_id": "huvec_skov3_23453791_v3",
            "source_label": "HUVEC",
            "source_physical_units": len(source_units),
            "locked_skov3_stress_physical_units": len(stress_units),
            "fold_allocation": (
                "outcome-blind SHA-256 order within each original v3 source partition, then "
                "deterministic rotating five-fold allocation"
            ),
            "fold_salt": FOLD_SALT,
            "source_caveats": registry["source_caveats"],
        },
        "outer_folds": folds,
        "stress_unit_ids": sorted(unit["unit_id"] for unit in stress_units),
        "stress_outcomes_opened_during_freeze": False,
        "architectures": {
            "compact_unet_8": {
                **parameters["compact_unet_8"],
                "initialization": "scratch",
            },
            "unet_gn16": {
                **parameters["unet_gn16"],
                "initialization": "scratch",
            },
            "deeplabv3plus_r18_os16": {
                **parameters["deeplabv3plus_r18_os16"],
                "initialization": "torchvision ResNet18_Weights.DEFAULT / IMAGENET1K_V1",
                "single_channel_stem": "mean of pretrained RGB stem weights",
                "weights_digest_required_before_dispatch": True,
                "optional_scratch_controls": 25,
                "scratch_controls_admitted": False,
            },
        },
        "seeds": SEEDS,
        "optimization": {
            "optimizer": "AdamW",
            "learning_rate": 0.002,
            "weight_decay": 0.0001,
            "batch_size": 24,
            "gradient_clip": 1.0,
            "maximum_epochs": 72,
            "checkpoint_epochs": [12, 24, 48, 72],
            "loss": "binary cross entropy plus soft Dice",
            "area_loss_weight": "source-selected by P5.03 before dispatch; no stress outcomes",
            "training_weighting": "equal total weight per source physical unit",
            "selection": "lowest physical-unit-balanced source validation objective",
        },
        "augmentation": {
            "geometric": "shared D4",
            "planar_illumination_amplitude": [0.0, 0.2],
            "gamma": [0.8, 1.25],
            "gaussian_blur_sigma": [0.0, 1.0],
            "shared_resolution_factor": [0.5, 1.0],
            "factor_policy": "source-selected by P5.03 before dispatch",
        },
        "primary_endpoint": "physical-unit-balanced source Dice",
        "secondary_endpoints": [
            "IoU",
            "area MAE and bias",
            "closed-gap specificity",
            "calibration error",
            "annotation sensitivity",
            "failure and completeness",
            "parameter count",
            "peak memory and wall time",
        ],
        "execution": {
            "canonical": "admitted CUDA after Stage A and P0 baseline freeze",
            "kaggle_replay": ["compact_unet_8", "unet_gn16"],
            "dispatch_admitted": False,
            "dispatch_blockers": ["P0.12", "P5.03", "DeepLab weight digest"],
        },
        "declared_final_slots": len(slots),
        "optional_deeplab_scratch_slots": 25,
        "slots": slots,
    }
    protocol["protocol_content_sha256"] = canonical_sha256(protocol)
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite P5 protocol: {output}")
    output.mkdir(parents=True)
    protocol_path = output / "p5_architecture_protocol.json"
    protocol_path.write_text(
        json.dumps(protocol, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    receipt = {
        "schema_version": 1,
        "task": "P5.05",
        "status": "passed",
        "protocol": str(protocol_path.relative_to(ROOT)),
        "protocol_file_sha256": sha256(protocol_path),
        "protocol_content_sha256": protocol["protocol_content_sha256"],
        "source_physical_units": len(source_units),
        "outer_folds": len(folds),
        "declared_final_slots": len(slots),
        "optional_deeplab_scratch_slots": 25,
        "stress_outcomes_opened": False,
        "dispatch_admitted": False,
    }
    (output / "receipt.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    )
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(freeze(args.output.resolve()), indent=2))


if __name__ == "__main__":
    main()
