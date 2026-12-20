#!/usr/bin/env python3
"""Run P1's frozen deterministic and nested numerical baselines.

No outer baseline outcome can open until all 125 learned P1.05 slots reconcile.
Ridge and RBF hyperparameters use only the three frozen source inner rotations.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np
from ca_jepa.baselines import (
    GaussianProcessBaseline,
    RidgeResidualBaseline,
    constant_rate,
    exponential_decay,
)
from ca_jepa.biological import BiologicalUnit, bind_parents, read_units
from ca_jepa.data import load_trajectories, make_batch, select_groups

if __package__:
    from scripts import run_p1_matrix as matrix_runner
else:
    import run_p1_matrix as matrix_runner


ROOT = Path(__file__).resolve().parents[1]
BASELINE_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/baseline_protocol_v1/p1_baselines.json"
BASELINE_RECEIPT = ROOT / "results/conference_ready_20261207/P1/baseline_protocol_v1/receipt.json"
FREEZE_SCRIPT = ROOT / "scripts/freeze_p1_baselines.py"
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
P1_UNITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/biological_units.json"
MODEL_REGISTRY = ROOT / "configs/conference_ready/p1_model_registry.json"
DATASET = ROOT / "data/public/processed_index_256"
MATRIX_OUTPUT = ROOT / "results/conference_ready_20261207/P1/matrix_execution_v1"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/baseline_execution_v1"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def verify_protocol(*, require_matrix: bool) -> dict[str, Any]:
    protocol = read_json(BASELINE_PROTOCOL)
    receipt = read_json(BASELINE_RECEIPT)
    if protocol.get("status") != "frozen_not_dispatched":
        raise ValueError("P1 baseline protocol is not frozen and undispatched")
    if receipt.get("status") != "passed" or receipt.get("dispatch_started") is not False:
        raise ValueError("P1 baseline freeze receipt is not passed and undispatched")
    if receipt.get("protocol_file_sha256") != sha256(BASELINE_PROTOCOL):
        raise ValueError("P1 baseline receipt does not bind protocol bytes")
    unhashed = dict(protocol)
    content_digest = unhashed.pop("protocol_content_sha256", None)
    if content_digest != canonical_sha256(unhashed) or content_digest != receipt.get("protocol_content_sha256"):
        raise ValueError("P1 baseline canonical content binding changed")
    expected = {
        "p1_protocol_sha256": P1_PROTOCOL,
        "p1_splits_sha256": P1_SPLITS,
        "model_registry_sha256": MODEL_REGISTRY,
        "data_manifest_sha256": DATASET / "manifest.json",
        "matrix_runner_sha256": Path(matrix_runner.__file__),
        "baseline_runner_sha256": Path(__file__),
        "freeze_script_sha256": FREEZE_SCRIPT,
    }
    bindings = protocol.get("bindings", {})
    for key, path in expected.items():
        if bindings.get(key) != sha256(path):
            raise ValueError(f"Frozen P1 baseline binding changed: {key}")
    expected_names = read_json(P1_PROTOCOL)["deterministic_baselines"]
    if protocol.get("baselines") != expected_names:
        raise ValueError("P1 baseline identities changed")
    execution = protocol.get("execution", {})
    if execution.get("declared_outer_folds") != 5 or execution.get("declared_outer_evaluations") != 20:
        raise ValueError("P1 baseline execution size changed")
    if require_matrix:
        completion = matrix_runner.reconcile(MATRIX_OUTPUT)
        if completion.get("status") != "passed" or completion.get("completed_final_slots") != 125:
            raise ValueError("All 125 learned P1.05 slots must reconcile first")
    return protocol


def parent_balanced_mae(batch: dict[str, Any], prediction: np.ndarray) -> float:
    target = batch["target"].detach().cpu().numpy()
    mask = batch["target_mask"].detach().cpu().numpy().astype(bool)
    prediction = np.asarray(prediction)
    if prediction.shape != target.shape:
        raise ValueError("Baseline prediction shape changed")
    parent_errors = []
    for row in range(len(target)):
        eligible = mask[row]
        if not eligible.any() or not np.isfinite(prediction[row, eligible]).all():
            return math.inf
        parent_errors.append(float(np.mean(np.abs(prediction[row, eligible] - target[row, eligible]))))
    if not parent_errors:
        raise ValueError("No eligible parents for baseline scoring")
    return float(np.mean(parent_errors))


def _inner_score(
    trajectories: Sequence[Any],
    blocks: Sequence[Sequence[str]],
    factory: Callable[[], Any],
) -> tuple[float, list[float]]:
    scores = []
    for rotation in range(3):
        fit_groups = [group for index, block in enumerate(blocks) if index != rotation for group in block]
        select_groups_ids = list(blocks[rotation])
        fit = make_batch(select_groups(trajectories, fit_groups), cutoff=12.0, future_times=[24.0, 36.0])
        selection = make_batch(
            select_groups(trajectories, select_groups_ids),
            cutoff=12.0,
            future_times=[24.0, 36.0],
        )
        model = factory().fit(fit)
        scores.append(parent_balanced_mae(selection, model.predict(selection)))
    return float(np.mean(scores)), scores


def select_ridge(
    protocol: dict[str, Any], trajectories: Sequence[Any], blocks: Sequence[Sequence[str]]
) -> dict[str, Any]:
    candidates = []
    for penalty in protocol["methods"]["nested_ridge"]["penalty_grid"]:
        score, rotations = _inner_score(trajectories, blocks, lambda value=float(penalty): RidgeResidualBaseline(value))
        candidates.append({"penalty": float(penalty), "mean_parent_mae": score, "rotation_mae": rotations})
    finite = [item for item in candidates if math.isfinite(item["mean_parent_mae"])]
    if not finite:
        raise ValueError("No finite nested-ridge candidate")
    selected = min(finite, key=lambda item: (item["mean_parent_mae"], -item["penalty"]))
    return {"selected": selected, "candidates": candidates}


def select_rbf(
    protocol: dict[str, Any], trajectories: Sequence[Any], blocks: Sequence[Sequence[str]]
) -> dict[str, Any]:
    method = protocol["methods"]["nested_rbf"]
    candidates = []
    for length_scale in method["length_scale_grid"]:
        for noise in method["noise_grid"]:
            score, rotations = _inner_score(
                trajectories,
                blocks,
                lambda length=float(length_scale), jitter=float(noise): GaussianProcessBaseline(length, jitter),
            )
            candidates.append(
                {
                    "length_scale": float(length_scale),
                    "noise": float(noise),
                    "mean_parent_mae": score,
                    "rotation_mae": rotations,
                }
            )
    finite = [item for item in candidates if math.isfinite(item["mean_parent_mae"])]
    if not finite:
        raise ValueError("No finite nested-RBF candidate")
    selected = min(
        finite,
        key=lambda item: (
            item["mean_parent_mae"],
            -item["length_scale"],
            -item["noise"],
        ),
    )
    return {"selected": selected, "candidates": candidates}


def prediction_rows(batch: dict[str, Any], method: str, prediction: np.ndarray) -> list[dict[str, Any]]:
    values = np.asarray(prediction)
    target = batch["target"].detach().cpu().numpy()
    masks = batch["target_mask"].detach().cpu().numpy().astype(bool)
    rows = []
    for parent_index, group in enumerate(batch["group_ids"]):
        failed = not np.isfinite(values[parent_index]).all()
        for horizon in range(target.shape[1]):
            eligible = bool(masks[parent_index, horizon])
            rows.append(
                {
                    "method": method,
                    "group": group,
                    "specimen": batch["specimen_ids"][parent_index],
                    "field": batch["field_ids"][parent_index],
                    "cutoff": float(batch["cutoff"][parent_index]),
                    "target_time": float(batch["future_times"][parent_index, horizon]),
                    "eligible": eligible,
                    "failure": failed,
                    "target": float(target[parent_index, horizon]) if eligible else None,
                    "prediction": (float(values[parent_index, horizon]) if not failed else None),
                }
            )
    return rows


def summarize_rows(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    by_parent: dict[str, list[float]] = {}
    eligible = 0
    failed = 0
    for row in rows:
        if not row["eligible"]:
            continue
        eligible += 1
        if row["failure"]:
            failed += 1
            continue
        by_parent.setdefault(row["group"], []).append(abs(float(row["target"]) - float(row["prediction"])))
    return {
        "parent_balanced_mae": (
            float(np.mean([np.mean(values) for values in by_parent.values()])) if by_parent else None
        ),
        "parents": len({row["group"] for row in rows if row["eligible"]}),
        "eligible_labels": eligible,
        "failed_labels": failed,
        "all_case_complete": failed == 0 and eligible > 0,
    }


def validate_fold_receipt(receipt: dict[str, Any], outer_fold: int, output: Path) -> dict[str, Any]:
    expected = {
        "status": "completed",
        "outer_fold": outer_fold,
        "protocol_sha256": sha256(BASELINE_PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "outer_test_outcomes_opened": True,
    }
    for key, value in expected.items():
        if receipt.get(key) != value:
            raise ValueError(f"Cached P1 baseline fold has invalid {key}")
    value = receipt.get("predictions")
    if not isinstance(value, str) or Path(value).is_absolute():
        raise ValueError("Cached P1 baseline predictions path is invalid")
    path = (ROOT / value).resolve()
    fold_output = (output / f"outer-{outer_fold}").resolve()
    if not path.is_relative_to(fold_output) or not path.is_file():
        raise ValueError("Cached P1 baseline predictions path escapes its fold")
    if sha256(path) != receipt.get("predictions_sha256"):
        raise ValueError("Cached P1 baseline prediction digest changed")
    rows = read_json(path).get("rows", [])
    if {row.get("method") for row in rows} != set(read_json(BASELINE_PROTOCOL)["baselines"]):
        raise ValueError("Cached P1 baseline methods are incomplete")
    return receipt


def run_fold(
    protocol: dict[str, Any],
    outer_fold: int,
    output: Path,
    trajectories: Sequence[Any],
    units: Sequence[BiologicalUnit],
) -> dict[str, Any]:
    fold_output = output / f"outer-{outer_fold}"
    receipt_path = fold_output / "receipt.json"
    if receipt_path.exists():
        return validate_fold_receipt(read_json(receipt_path), outer_fold, output)
    if fold_output.exists():
        raise FileExistsError("Incomplete P1 baseline fold exists; never overwrite it")
    fold_output.mkdir(parents=True)
    try:
        blocks, test_groups = matrix_runner.parent_role_blocks(outer_fold, units)
        development_groups = [group for block in blocks for group in block]
        development = make_batch(
            select_groups(trajectories, development_groups),
            cutoff=12.0,
            future_times=[24.0, 36.0],
        )
        test = make_batch(select_groups(trajectories, test_groups), cutoff=12.0, future_times=[24.0, 36.0])
        ridge_selection = select_ridge(protocol, trajectories, blocks)
        rbf_selection = select_rbf(protocol, trajectories, blocks)
        ridge = RidgeResidualBaseline(ridge_selection["selected"]["penalty"]).fit(development)
        rbf = GaussianProcessBaseline(
            rbf_selection["selected"]["length_scale"],
            rbf_selection["selected"]["noise"],
        ).fit(development)
        predictions = {
            "constant_rate": constant_rate(test).detach().cpu().numpy(),
            "nonincreasing_rate": exponential_decay(test).detach().cpu().numpy(),
            "nested_ridge": ridge.predict(test),
            "nested_rbf": rbf.predict(test),
        }
        rows = [row for method in protocol["baselines"] for row in prediction_rows(test, method, predictions[method])]
        artifact = fold_output / "predictions.json"
        write_json(
            artifact,
            {
                "schema_version": 1,
                "task": "P1.05",
                "component": "deterministic_and_kernel_baselines",
                "outer_fold": outer_fold,
                "test_parents": sorted(test_groups),
                "selection": {
                    "nested_ridge": ridge_selection,
                    "nested_rbf": rbf_selection,
                },
                "summaries": {
                    method: summarize_rows([row for row in rows if row["method"] == method])
                    for method in protocol["baselines"]
                },
                "rows": rows,
            },
        )
        receipt = {
            "schema_version": 1,
            "task": "P1.05",
            "component": "deterministic_and_kernel_baselines",
            "status": "completed",
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "outer_fold": outer_fold,
            "protocol_sha256": sha256(BASELINE_PROTOCOL),
            "runner_sha256": sha256(Path(__file__)),
            "test_parents": sorted(test_groups),
            "baseline_families": protocol["baselines"],
            "predictions": str(artifact.relative_to(ROOT)),
            "predictions_sha256": sha256(artifact),
            "outer_test_outcomes_opened": True,
            "learned_matrix_completed_before_opening": True,
        }
        write_json(receipt_path, receipt)
        return receipt
    except Exception as error:
        write_json(
            fold_output / "failure.json",
            {
                "schema_version": 1,
                "task": "P1.05",
                "component": "deterministic_and_kernel_baselines",
                "status": "failed_attempt_retained",
                "outer_fold": outer_fold,
                "error_type": type(error).__name__,
                "error": str(error),
                "outer_test_outcomes_opened": None,
            },
        )
        raise


def reconcile(output: Path) -> dict[str, Any]:
    protocol = verify_protocol(require_matrix=True)
    receipts = []
    for outer_fold in range(5):
        path = output / f"outer-{outer_fold}" / "receipt.json"
        if not path.is_file():
            raise ValueError(f"P1 baseline execution is incomplete; missing outer fold {outer_fold}")
        receipts.append(validate_fold_receipt(read_json(path), outer_fold, output))
    parents = [parent for receipt in receipts for parent in receipt["test_parents"]]
    if len(parents) != 31 or len(set(parents)) != 31:
        raise ValueError("P1 baseline outer folds do not cover 31 unique parents exactly once")
    result = {
        "schema_version": 1,
        "task": "P1.05",
        "component": "deterministic_and_kernel_baselines",
        "status": "passed",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_sha256": sha256(BASELINE_PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "completed_outer_folds": 5,
        "completed_baseline_families": len(protocol["baselines"]),
        "completed_outer_evaluations": 20,
        "unique_test_parents": 31,
        "outer_test_outcomes_opened": True,
        "effect_analysis_completed": False,
    }
    write_json(output / "p1_baseline_completion.json", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--outer-fold", type=int, choices=range(5))
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--reconcile-only", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    try:
        output.relative_to(ROOT)
    except ValueError as error:
        raise SystemExit("P1 baseline output must remain under the repository root") from error
    if args.verify_only:
        protocol = verify_protocol(require_matrix=False)
        print(
            json.dumps(
                {
                    "status": "frozen_waiting_for_learned_matrix",
                    "protocol_sha256": sha256(BASELINE_PROTOCOL),
                    "runner_sha256": sha256(Path(__file__)),
                    "baselines": protocol["baselines"],
                    "completed_outer_folds": 0,
                },
                indent=2,
            )
        )
        return
    if args.reconcile_only:
        print(json.dumps(reconcile(output), indent=2))
        return
    if args.outer_fold is None:
        raise SystemExit("--outer-fold is required unless a verification mode is used")
    protocol = verify_protocol(require_matrix=True)
    units = read_units(P1_UNITS)
    trajectories = bind_parents(load_trajectories(DATASET, verify=True), units)
    result = run_fold(protocol, args.outer_fold, output, trajectories, units)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
