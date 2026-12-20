#!/usr/bin/env python3
"""Run and reconcile P1's frozen post-matrix image interventions.

The six transforms are inference-only and deterministic.  This runner refuses
to evaluate them until the complete P1.05 matrix reconciles, and it never
refits, selects, or modifies a checkpoint from an intervention outcome.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Sequence, cast

import numpy as np
import torch
import torch.nn.functional as F

from ca_jepa.biological import BiologicalUnit, bind_parents, read_units
from ca_jepa.data import load_trajectories, make_batch, select_groups
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import evaluate, move_batch, summarize_rows
from ca_jepa.vision_baselines import ConvLSTMForecaster

if __package__:
    from scripts import run_p1_matrix as matrix_runner
else:
    import run_p1_matrix as matrix_runner


ROOT = Path(__file__).resolve().parents[1]
INTERVENTION_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/intervention_protocol_v1/p1_interventions.json"
INTERVENTION_RECEIPT = ROOT / "results/conference_ready_20261207/P1/intervention_protocol_v1/receipt.json"
FREEZE_SCRIPT = ROOT / "scripts/freeze_p1_interventions.py"
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
P1_UNITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/biological_units.json"
DATASET = ROOT / "data/public/processed_index_256"
MATRIX_OUTPUT = ROOT / "results/conference_ready_20261207/P1/matrix_execution_v1"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/intervention_execution_v1"
INTERVENTION_SEED = 90210


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def clone_batch(batch: dict[str, Any]) -> dict[str, Any]:
    return {
        key: (value.clone() if torch.is_tensor(value) else list(value) if isinstance(value, list) else value)
        for key, value in batch.items()
    }


def _stable_parent_seed(parent: str) -> int:
    digest = hashlib.sha256(f"{INTERVENTION_SEED}:{parent}".encode()).digest()
    return int.from_bytes(digest[:8], "big") % (2**31)


def apply_intervention(batch: dict[str, Any], name: str) -> dict[str, Any]:
    """Apply one frozen image-only transform without changing targets or roles."""
    out = clone_batch(batch)
    images = out["images"]
    mask = out["image_mask"]
    if name == "image_shuffled":
        groups = list(out["group_ids"])
        if len(groups) != len(set(groups)) or len(groups) < 2:
            raise ValueError("Image shuffle requires one row per at least two held-out parents")
        ordered = sorted(groups)
        row_for = {group: groups.index(group) for group in groups}
        donor_for = {group: ordered[(index + 1) % len(ordered)] for index, group in enumerate(ordered)}
        donor_rows = [row_for[donor_for[group]] for group in groups]
        out["images"] = images[donor_rows].clone()
        out["images"] *= mask[..., None, None, None]
    elif name == "mean_image":
        for row in range(len(images)):
            observed = torch.where(mask[row])[0]
            if len(observed):
                mean = images[row, observed].mean(dim=0)
                out["images"][row, observed] = mean
    elif name == "blurred_image":
        out["images"] = F.avg_pool2d(images.flatten(0, 1), 3, stride=1, padding=1).reshape_as(images)
        out["images"] *= mask[..., None, None, None]
    elif name == "missing_image":
        out["image_mask"].zero_()
        out["images"].zero_()
        out["context"][..., 0].zero_()
        out["numerical"][..., 3].zero_()
    elif name == "repeated_first_frame":
        for row in range(len(images)):
            observed = torch.where(mask[row])[0]
            if len(observed):
                out["images"][row, observed] = images[row, observed[0]].clone()
    elif name == "time_permuted":
        for row, parent in enumerate(out["group_ids"]):
            observed = torch.where(mask[row])[0]
            if len(observed) > 1:
                generator = torch.Generator(device="cpu").manual_seed(_stable_parent_seed(str(parent)))
                order = torch.randperm(len(observed), generator=generator)
                donor = observed[order.to(observed.device)]
                out["images"][row, observed] = images[row, donor].clone()
    else:
        raise ValueError(f"Unknown frozen P1 intervention: {name}")
    out["images"] *= out["image_mask"][..., None, None, None]
    return out


def verify_intervention_protocol(*, require_matrix: bool) -> dict[str, Any]:
    protocol = read_json(INTERVENTION_PROTOCOL)
    receipt = read_json(INTERVENTION_RECEIPT)
    if protocol.get("status") != "frozen_not_dispatched":
        raise ValueError("P1.06 intervention protocol is not frozen and undispatched")
    if receipt.get("status") != "passed" or receipt.get("dispatch_started") is not False:
        raise ValueError("P1.06 intervention receipt is not passed and undispatched")
    if receipt.get("protocol_file_sha256") != sha256(INTERVENTION_PROTOCOL):
        raise ValueError("P1.06 receipt does not bind the protocol bytes")
    if receipt.get("protocol_content_sha256") != protocol.get("protocol_content_sha256"):
        raise ValueError("P1.06 content binding changed")
    unhashed = dict(protocol)
    unhashed.pop("protocol_content_sha256", None)
    if protocol.get("protocol_content_sha256") != canonical_sha256(unhashed):
        raise ValueError("P1.06 canonical protocol content changed")
    bindings = protocol.get("bindings", {})
    expected = {
        "p1_protocol_sha256": P1_PROTOCOL,
        "p1_matrix_runner_sha256": Path(matrix_runner.__file__),
        "p1_splits_sha256": P1_SPLITS,
        "data_manifest_sha256": DATASET / "manifest.json",
        "intervention_runner_sha256": Path(__file__),
        "freeze_script_sha256": FREEZE_SCRIPT,
    }
    for key, path in expected.items():
        if bindings.get(key) != sha256(path):
            raise ValueError(f"Frozen P1.06 binding changed: {key}")
    expected_names = read_json(P1_PROTOCOL)["post_matrix_interventions"]
    if protocol.get("interventions") != expected_names:
        raise ValueError("P1.06 intervention order changed from P1 protocol v8")
    if protocol.get("seed") != INTERVENTION_SEED:
        raise ValueError("P1.06 intervention seed changed")
    if protocol.get("declared_slots") != 125 or protocol.get("declared_intervention_evaluations") != 750:
        raise ValueError("P1.06 declared execution size changed")
    if receipt.get("declared_slots") != 125 or receipt.get("declared_intervention_evaluations") != 750:
        raise ValueError("P1.06 receipt execution size changed")
    if require_matrix:
        completion = matrix_runner.reconcile(MATRIX_OUTPUT)
        if completion.get("status") != "passed" or completion.get("completed_final_slots") != 125:
            raise ValueError("P1.05 matrix did not reconcile all 125 final slots")
    return protocol


def _model_from_checkpoint(checkpoint: dict[str, Any], device: torch.device) -> Any:
    config = ModelConfig(**checkpoint["model_config"])
    method = checkpoint["method"]
    if method == "convlstm":
        model: Any = ConvLSTMForecaster(config.metadata_dim, hurdle=config.hurdle)
        model.config = config
    else:
        model = CAJEPA(config)
    model.load_state_dict(checkpoint["model_state"])
    return model.to(device).eval()


def _prediction_identity(rows: Sequence[dict[str, Any]]) -> list[tuple[Any, ...]]:
    keys = ("group", "specimen", "field", "cutoff", "target_time", "eligible", "target")
    return [tuple(row[key] for key in keys) for row in rows]


def verify_clean_replay(reference: Sequence[dict[str, Any]], replay: Sequence[dict[str, Any]]) -> dict[str, Any]:
    if _prediction_identity(reference) != _prediction_identity(replay):
        raise ValueError("Clean replay prediction identities changed")
    if [row["failure"] for row in reference] != [row["failure"] for row in replay]:
        raise ValueError("Clean replay failure flags changed")
    deltas = [
        abs(float(left["prediction"]) - float(right["prediction"]))
        for left, right in zip(reference, replay, strict=True)
        if left["eligible"] and not left["failure"]
    ]
    if not deltas:
        raise ValueError("Clean replay produced no eligible predictions")
    maximum = max(deltas)
    if not math.isfinite(maximum) or maximum > 2e-5:
        raise ValueError(f"Clean replay exceeded tolerance: {maximum}")
    return {
        "status": "passed",
        "eligible_predictions": len(deltas),
        "max_absolute_prediction_difference": maximum,
        "fixed_tolerance": 2e-5,
    }


def _retained_distribution(model: Any, raw_output: dict[str, torch.Tensor]) -> dict[str, np.ndarray]:
    names = ["mu", "sigma", "weights", "zero_logit", "failure"]
    if getattr(model.config, "safe_residual_gate", False):
        names += [
            "correction_gate",
            "support_score",
            "baseline_point",
            "proposed_correction",
            "safe_point",
        ]
    return {name: raw_output[name].detach().cpu().numpy() for name in names}


def validate_slot_receipt(receipt: dict[str, Any], slot: dict[str, Any], output: Path) -> dict[str, Any]:
    expected = {
        "status": "completed",
        "slot_id": slot["slot_id"],
        "outer_fold": slot["outer_fold"],
        "arm": slot["arm"],
        "seed": slot["seed"],
        "intervention_protocol_sha256": sha256(INTERVENTION_PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "checkpoint_refit_performed": False,
        "model_selection_performed": False,
    }
    for key, value in expected.items():
        if receipt.get(key) != value:
            raise ValueError(f"Cached P1.06 receipt has invalid {key}")
    slot_output = (output / "slots" / slot["slot_id"]).resolve()
    matrix_receipt_value = receipt.get("matrix_receipt")
    if not isinstance(matrix_receipt_value, str):
        raise ValueError("Cached P1.06 receipt has no bound P1.05 receipt")
    matrix_receipt_relative = Path(matrix_receipt_value)
    if matrix_receipt_relative.is_absolute():
        raise ValueError("Cached P1.06 matrix receipt path must be repository-relative")
    matrix_receipt = (ROOT / matrix_receipt_relative).resolve()
    expected_matrix_parent = (MATRIX_OUTPUT / "slots" / slot["slot_id"] / "final_refit/attempt-001").resolve()
    try:
        matrix_receipt.relative_to(expected_matrix_parent)
    except ValueError as error:
        raise ValueError("Cached P1.06 matrix receipt path is invalid") from error
    if not matrix_receipt.is_file() or sha256(matrix_receipt) != receipt.get("matrix_receipt_sha256"):
        raise ValueError("Cached P1.06 matrix receipt digest changed")
    matrix_payload = cast(dict[str, Any], read_json(matrix_receipt))
    checkpoint_value = matrix_payload.get("checkpoint")
    if not isinstance(checkpoint_value, str) or Path(checkpoint_value).is_absolute():
        raise ValueError("Cached P1.06 matrix checkpoint path is invalid")
    checkpoint = (ROOT / checkpoint_value).resolve()
    try:
        checkpoint.relative_to(expected_matrix_parent)
    except ValueError as error:
        raise ValueError("Cached P1.06 matrix checkpoint escapes its slot") from error
    if (
        not checkpoint.is_file()
        or sha256(checkpoint) != matrix_payload.get("checkpoint_sha256")
        or receipt.get("checkpoint_sha256") != matrix_payload.get("checkpoint_sha256")
    ):
        raise ValueError("Cached P1.06 matrix checkpoint digest changed")
    clean_replay = receipt.get("clean_replay")
    if not isinstance(clean_replay, dict) or clean_replay.get("status") != "passed":
        raise ValueError("Cached P1.06 clean replay is not passed")
    for condition in read_json(INTERVENTION_PROTOCOL)["interventions"]:
        artifact = receipt.get("artifacts", {}).get(condition)
        if not isinstance(artifact, dict):
            raise ValueError(f"Cached P1.06 receipt is missing {condition}")
        for key in ("predictions", "distribution"):
            value = artifact.get(key)
            if not isinstance(value, str) or Path(value).is_absolute():
                raise ValueError(f"Cached P1.06 {condition} {key} path is invalid")
            path = (ROOT / value).resolve()
            if not path.is_relative_to(slot_output) or not path.is_file():
                raise ValueError(f"Cached P1.06 {condition} {key} path is invalid")
            if sha256(path) != artifact[f"{key}_sha256"]:
                raise ValueError(f"Cached P1.06 {condition} {key} digest changed")
    return receipt


def run_slot(
    protocol: dict[str, Any],
    slot: dict[str, Any],
    output: Path,
    trajectories: Sequence[Any],
    units: Sequence[BiologicalUnit],
    *,
    device: str,
    precision: str,
) -> dict[str, Any]:
    if device != "cuda" or precision != "bf16":
        raise ValueError("Canonical P1.06 execution requires CUDA BF16")
    slot_output = output / "slots" / slot["slot_id"]
    receipt_path = slot_output / "receipt.json"
    if receipt_path.exists():
        return validate_slot_receipt(read_json(receipt_path), slot, output)
    if slot_output.exists():
        raise FileExistsError("Incomplete P1.06 slot output exists; never overwrite it")
    slot_output.mkdir(parents=True)

    matrix_refit = MATRIX_OUTPUT / "slots" / slot["slot_id"] / "final_refit/attempt-001"
    matrix_receipt_path = matrix_refit / "receipt.json"
    matrix_receipt = read_json(matrix_receipt_path)
    checkpoint_path = (ROOT / matrix_receipt["checkpoint"]).resolve()
    if sha256(checkpoint_path) != matrix_receipt["checkpoint_sha256"]:
        raise ValueError("P1.05 final checkpoint digest changed")

    torch_device = torch.device(device)
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but no CUDA device is available")
    checkpoint = cast(
        dict[str, Any],
        torch.load(checkpoint_path, map_location="cpu", weights_only=True),
    )
    model = _model_from_checkpoint(checkpoint, torch_device)
    scaler = Standardizer(**checkpoint["preprocessing"])
    _, test = matrix_runner.parent_role_blocks(int(slot["outer_fold"]), units)
    raw = make_batch(select_groups(trajectories, test), cutoff=12.0, future_times=[24.0, 36.0])
    batch = scaler.transform(raw)
    clean_batch = move_batch(batch, torch_device)
    with torch.autocast(device_type="cuda", dtype=torch.bfloat16, enabled=True):
        clean_rows, _, _ = evaluate(model, clean_batch)
    clean_replay = verify_clean_replay(read_json(matrix_refit / "predictions_test_clean.json"), clean_rows)

    artifacts: dict[str, Any] = {}
    for condition in protocol["interventions"]:
        transformed = move_batch(apply_intervention(batch, condition), torch_device)
        with torch.autocast(device_type="cuda", dtype=torch.bfloat16, enabled=True):
            rows, diagnostics, raw_output = evaluate(model, transformed)
        predictions = slot_output / f"predictions_{condition}.json"
        distribution = slot_output / f"distribution_{condition}.npz"
        write_json(predictions, rows)
        np.savez_compressed(distribution, **_retained_distribution(model, raw_output))
        artifacts[condition] = {
            "predictions": str(predictions.relative_to(ROOT)),
            "predictions_sha256": sha256(predictions),
            "distribution": str(distribution.relative_to(ROOT)),
            "distribution_sha256": sha256(distribution),
            "summary": summarize_rows(rows),
            "diagnostics": diagnostics,
        }
    torch.cuda.synchronize(torch_device)
    receipt = {
        "schema_version": 1,
        "task": "P1.06",
        "status": "completed",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "slot_id": slot["slot_id"],
        "outer_fold": slot["outer_fold"],
        "arm": slot["arm"],
        "seed": slot["seed"],
        "intervention_protocol_sha256": sha256(INTERVENTION_PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "matrix_receipt": str(matrix_receipt_path.relative_to(ROOT)),
        "matrix_receipt_sha256": sha256(matrix_receipt_path),
        "checkpoint_sha256": matrix_receipt["checkpoint_sha256"],
        "clean_replay": clean_replay,
        "artifacts": artifacts,
        "device": device,
        "precision": precision,
        "checkpoint_refit_performed": False,
        "model_selection_performed": False,
        "outer_test_outcomes_opened": True,
    }
    write_json(receipt_path, receipt)
    return receipt


def reconcile(output: Path) -> dict[str, Any]:
    protocol = verify_intervention_protocol(require_matrix=True)
    p1 = read_json(P1_PROTOCOL)
    missing = []
    receipts = []
    for slot in p1["slots"]:
        path = output / "slots" / slot["slot_id"] / "receipt.json"
        if not path.is_file():
            missing.append(slot["slot_id"])
            continue
        receipts.append(validate_slot_receipt(read_json(path), slot, output))
    if missing:
        raise ValueError(f"P1.06 is incomplete; missing {len(missing)} slot receipts")
    result = {
        "schema_version": 1,
        "task": "P1.06",
        "status": "passed",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "intervention_protocol": str(INTERVENTION_PROTOCOL.relative_to(ROOT)),
        "intervention_protocol_sha256": sha256(INTERVENTION_PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "declared_slots": 125,
        "completed_slots": len(receipts),
        "conditions_per_slot": len(protocol["interventions"]),
        "completed_intervention_evaluations": len(receipts) * len(protocol["interventions"]),
        "checkpoint_refits": 0,
        "model_selection_performed": False,
        "effect_analysis_completed": False,
    }
    write_json(output / "p1_intervention_completion.json", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--slot-id")
    parser.add_argument("--device", choices=("cuda",), default="cuda")
    parser.add_argument("--precision", choices=("bf16",), default="bf16")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--reconcile-only", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    try:
        output.relative_to(ROOT)
    except ValueError as error:
        raise SystemExit("P1.06 output must remain under the repository root") from error
    if args.verify_only:
        protocol = verify_intervention_protocol(require_matrix=False)
        print(
            json.dumps(
                {
                    "status": "frozen_waiting_for_p1_05",
                    "protocol_sha256": sha256(INTERVENTION_PROTOCOL),
                    "runner_sha256": sha256(Path(__file__)),
                    "interventions": protocol["interventions"],
                    "completed_slots": 0,
                },
                indent=2,
            )
        )
        return
    if args.reconcile_only:
        print(json.dumps(reconcile(output), indent=2))
        return
    if not args.slot_id:
        raise SystemExit("--slot-id is required unless a verification mode is used")
    protocol = verify_intervention_protocol(require_matrix=True)
    p1 = read_json(P1_PROTOCOL)
    slot = next((item for item in p1["slots"] if item["slot_id"] == args.slot_id), None)
    if slot is None:
        raise SystemExit(f"Unknown frozen P1 slot: {args.slot_id}")
    units = read_units(P1_UNITS)
    trajectories = bind_parents(load_trajectories(DATASET, verify=True), units)
    result = run_slot(
        protocol,
        slot,
        output,
        trajectories,
        units,
        device=args.device,
        precision=args.precision,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
