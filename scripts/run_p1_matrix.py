#!/usr/bin/env python3
"""Execute and reconcile P1's frozen 125-slot development matrix.

This runner stays outside ``src/ca_jepa`` so implementation of the dispatcher
does not change the model-source digest already bound by P1 protocol v8.  Each
declared slot advances three inner shadows synchronously, selects one common
epoch from their equal-weight source-validation curve, performs an
outcome-blind final refit, and opens its outer test fold exactly once.

Partial matrices and retained failures are never promoted to a P1.05 result.
Post-matrix image interventions remain a separate P1.06 task.
"""
from __future__ import annotations

import argparse
from collections.abc import Iterable, Sequence
import dataclasses
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import time
from typing import Any

import numpy as np
import torch

from ca_jepa.biological import BiologicalUnit, read_units
from ca_jepa.data import make_batch, select_groups
from ca_jepa.losses import (
    LossConfig,
    freeze_auxiliary_scales,
    hierarchical_mean,
    loss_bundle,
    primary_components,
)
from ca_jepa.meta import meta_step
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.training import (
    METHODS,
    evaluate,
    move_batch,
    sample_groups,
    seed_all,
    subset_batch,
    summarize_rows,
)
from ca_jepa.vision_baselines import ConvLSTMForecaster


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
PROTOCOL_RECEIPT = ROOT / "results/conference_ready_20261207/P1/protocol_v8/receipt.json"
P1_SPLITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/p1_splits.json"
P1_UNITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/biological_units.json"
P1_PARENT_RECEIPT = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/receipt.json"
P1_REGISTRY = ROOT / "configs/conference_ready/p1_model_registry.json"
P1_MODEL_RECEIPT = ROOT / "results/conference_ready_20261207/P1/model_registry_v3/receipt.json"
P1_PILOT_RECEIPT = ROOT / "results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/attempt_09_exact_cache_pilot_terminal_pass.json"
P1_PILOT_SUMMARY = ROOT / "results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/version_06_exact_cache_pass/results/conference_ready_20261207/P1/compute_pilot_cuda_kaggle_v1/p1_compute_pilot.json"
DATASET = ROOT / "data/public/processed_index_256"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/matrix_execution_v1"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _bound_file(value: object, parent: Path, label: str) -> Path:
    if not isinstance(value, str) or not value:
        raise ValueError(f"Missing {label} path")
    relative = Path(value)
    if relative.is_absolute():
        raise ValueError(f"{label} path must be repository-relative")
    path = (ROOT / relative).resolve()
    try:
        path.relative_to(parent.resolve())
    except ValueError as error:
        raise ValueError(f"{label} path escapes its immutable output directory") from error
    if not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")
    return path


def _require_digest(path: Path, expected: object, label: str) -> None:
    if not isinstance(expected, str) or sha256(path) != expected:
        raise ValueError(f"{label} digest changed")


def source_tree_sha256() -> str:
    digest = hashlib.sha256()
    for path in sorted((ROOT / "src/ca_jepa").glob("*.py")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def verify_protocol() -> dict[str, Any]:
    protocol = read_json(PROTOCOL)
    receipt = read_json(PROTOCOL_RECEIPT)
    if protocol.get("status") != "frozen_not_dispatched":
        raise ValueError("P1.03 protocol is not frozen and undispatched")
    if receipt.get("status") != "passed" or receipt.get("dispatch_started") is not False:
        raise ValueError("P1.03 receipt is not passed and undispatched")
    if receipt.get("protocol_file_sha256") != sha256(PROTOCOL):
        raise ValueError("P1.03 receipt does not bind the protocol bytes")
    if receipt.get("protocol_content_sha256") != protocol.get("protocol_content_sha256"):
        raise ValueError("P1.03 protocol content binding changed")
    if protocol.get("declared_final_slots") != 125:
        raise ValueError("P1.03 declared matrix size changed")
    slots = protocol.get("slots", [])
    if len(slots) != 125 or len({slot.get("slot_id") for slot in slots}) != 125:
        raise ValueError("P1.03 must contain 125 unique slots")
    expected_slots = {
        f"outer-{outer}-{arm}-seed-{seed}"
        for outer in range(5)
        for arm in protocol.get("arms", [])
        for seed in protocol.get("seeds", [])
    }
    if {slot.get("slot_id") for slot in slots} != expected_slots:
        raise ValueError("P1.03 slot identities changed")
    if any(
        slot.get("slot_id")
        != f"outer-{slot.get('outer_fold')}-{slot.get('arm')}-seed-{slot.get('seed')}"
        for slot in slots
    ):
        raise ValueError("P1.03 slot fields no longer match slot IDs")

    bindings = protocol.get("bindings", {})
    expected = {
        "parent_receipt_sha256": P1_PARENT_RECEIPT,
        "splits_sha256": P1_SPLITS,
        "model_registry_sha256": P1_REGISTRY,
        "model_receipt_sha256": P1_MODEL_RECEIPT,
        "data_manifest_sha256": DATASET / "manifest.json",
        "freeze_script_sha256": ROOT / "scripts/freeze_p1_protocol.py",
    }
    for key, path in expected.items():
        if bindings.get(key) != sha256(path):
            raise ValueError(f"Frozen P1 binding changed: {key}")
    if bindings.get("source_tree_sha256") != source_tree_sha256():
        raise ValueError("Frozen P1 source-tree binding changed")

    pilot_receipt = read_json(P1_PILOT_RECEIPT)
    pilot_summary = read_json(P1_PILOT_SUMMARY)
    if pilot_receipt.get("submission_state") != "terminal_complete_reconciled":
        raise ValueError("P1.04 terminal pilot is not reconciled")
    if pilot_receipt.get("completed_pilot_slots") != 2:
        raise ValueError("P1.04 did not complete both declared pilot slots")
    if pilot_summary.get("status") != "passed":
        raise ValueError("P1.04 pilot summary did not pass")
    if pilot_summary.get("protocol_sha256") != sha256(PROTOCOL):
        raise ValueError("P1.04 pilot is not bound to the active P1 protocol")
    if pilot_summary.get("data_manifest_sha256") != sha256(DATASET / "manifest.json"):
        raise ValueError("P1.04 pilot is not bound to the active data manifest")
    if pilot_summary.get("outer_test_outcomes_opened") is not False:
        raise ValueError("P1.04 pilot unexpectedly opened outer-test outcomes")
    pilot_arms = pilot_summary.get("arms", {})
    for arm in ("bounded_numerical", "bounded_temporal_ca_jepa"):
        result = pilot_arms.get(arm, {})
        if result.get("status") != "completed":
            raise ValueError(f"P1.04 pilot arm did not complete: {arm}")
        if result.get("precision_parity", {}).get("status") != "passed":
            raise ValueError(f"P1.04 precision parity did not pass: {arm}")
    return protocol


def validate_shadow_selection(
    selection: dict[str, Any], slot: dict[str, Any], output: Path
) -> dict[str, Any]:
    """Validate a cached source-only selection before it can be resumed."""
    slot_output = output / "slots" / slot["slot_id"]
    expected = {
        "status": "source_shadow_selection_completed",
        "slot_id": slot["slot_id"],
        "outer_fold": slot["outer_fold"],
        "arm": slot["arm"],
        "seed": slot["seed"],
        "protocol_sha256": sha256(PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "outer_test_outcomes_opened": False,
        "final_refit_completed": False,
    }
    for key, value in expected.items():
        if selection.get(key) != value:
            raise ValueError(f"Cached shadow selection has invalid {key}")
    receipts = selection.get("shadow_receipts")
    if not isinstance(receipts, list) or len(receipts) != 3:
        raise ValueError("Cached shadow selection must bind three receipts")
    if {item.get("rotation") for item in receipts if isinstance(item, dict)} != {0, 1, 2}:
        raise ValueError("Cached shadow selection has invalid rotations")
    selected_epoch = selection.get("selected_epoch")
    if not isinstance(selected_epoch, int) or selected_epoch < 0:
        raise ValueError("Cached shadow selection has invalid selected epoch")
    for item in receipts:
        receipt_path = _bound_file(item.get("receipt"), slot_output, "shadow receipt")
        history_path = _bound_file(item.get("history"), slot_output, "shadow history")
        _require_digest(receipt_path, item.get("receipt_sha256"), "Shadow receipt")
        _require_digest(history_path, item.get("history_sha256"), "Shadow history")
        receipt = read_json(receipt_path)
        receipt_expected = {
            "status": "completed",
            "slot_id": slot["slot_id"],
            "rotation": item["rotation"],
            "protocol_sha256": expected["protocol_sha256"],
            "runner_sha256": expected["runner_sha256"],
            "outer_fold": slot["outer_fold"],
            "arm": slot["arm"],
            "seed": slot["seed"],
            "selected_common_epoch": selected_epoch,
            "outer_test_outcomes_opened": False,
        }
        for key, value in receipt_expected.items():
            if receipt.get(key) != value:
                raise ValueError(f"Cached shadow receipt has invalid {key}")
        checkpoint = _bound_file(receipt.get("checkpoint"), slot_output, "shadow checkpoint")
        _require_digest(checkpoint, receipt.get("checkpoint_sha256"), "Shadow checkpoint")
    return selection


def validate_final_receipt(
    receipt: dict[str, Any],
    slot: dict[str, Any],
    output: Path,
    selection: dict[str, Any],
) -> dict[str, Any]:
    """Validate a cached final refit and every artifact it claims."""
    refit_output = output / "slots" / slot["slot_id"] / "final_refit" / "attempt-001"
    expected = {
        "status": "completed",
        "slot_id": slot["slot_id"],
        "protocol_sha256": sha256(PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "outer_fold": slot["outer_fold"],
        "arm": slot["arm"],
        "seed": slot["seed"],
        "selected_common_epoch": selection["selected_epoch"],
        "selected_source_validation_mean_mae": selection["selected_mean_mae"],
        "outer_test_openings": 1,
        "outer_test_outcomes_opened": True,
    }
    for key, value in expected.items():
        if receipt.get(key) != value:
            raise ValueError(f"Cached final-refit receipt has invalid {key}")
    artifacts = (
        ("checkpoint", "checkpoint_sha256", "final checkpoint"),
        ("history", "history_sha256", "final history"),
        ("predictions", "predictions_sha256", "final predictions"),
        ("distribution", "distribution_sha256", "final distribution"),
    )
    for path_key, digest_key, label in artifacts:
        path = _bound_file(receipt.get(path_key), refit_output, label)
        _require_digest(path, receipt.get(digest_key), label.capitalize())
    return receipt


def _parent_map(units: Sequence[BiologicalUnit]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for unit in units:
        if not unit.grouping_verified:
            raise ValueError("P1 matrix requires verified parent bindings")
        if unit.acquisition_id in mapping and mapping[unit.acquisition_id] != unit.parent_key:
            raise ValueError("Acquisition has conflicting parent bindings")
        mapping[unit.acquisition_id] = unit.parent_key
    return mapping


def parent_role_blocks(
    outer_fold: int, units: Sequence[BiologicalUnit]
) -> tuple[list[list[str]], list[str]]:
    mapping = _parent_map(units)

    def bind(values: Sequence[str]) -> list[str]:
        missing = sorted(set(values) - mapping.keys())
        if missing:
            raise ValueError(f"Frozen split contains unmapped acquisitions: {missing[:3]}")
        return [mapping[value] for value in values]

    splits = read_json(P1_SPLITS)
    fold = next(
        (item for item in splits.get("folds", []) if item.get("outer_fold") == outer_fold),
        None,
    )
    if fold is None:
        raise ValueError(f"Missing frozen P1 outer fold: {outer_fold}")
    inner = sorted(fold["inner_folds"], key=lambda item: item["inner_fold"])
    if [item["inner_fold"] for item in inner] != [0, 1, 2]:
        raise ValueError("P1 matrix requires three frozen inner rotations")
    blocks = [bind(item["select_experiment_ids"]) for item in inner]
    test = bind(fold["test_experiment_ids"])
    sets = [set(block) for block in blocks]
    if any(sets[left] & sets[right] for left in range(3) for right in range(left + 1, 3)):
        raise ValueError("Frozen P1 inner role blocks overlap")
    if set(test) & set().union(*sets):
        raise ValueError("Frozen P1 outer-test parents overlap source role blocks")
    return blocks, test


def shadow_splits(blocks: Sequence[Sequence[str]], rotation: int, test: Sequence[str]) -> dict[str, list[str]]:
    if rotation not in {0, 1, 2} or len(blocks) != 3:
        raise ValueError("Shadow rotation must index one of three role blocks")
    other = [index for index in range(3) if index != rotation]
    return {
        "fit": list(blocks[other[0]]),
        "meta": list(blocks[other[1]]),
        "select": list(blocks[rotation]),
        "calibration": [],
        "test": list(test),
    }


def shadow_configuration(
    protocol: dict[str, Any], slot: dict[str, Any], *, device: str, precision: str
) -> dict[str, Any]:
    optimization = protocol["optimization"]
    registry = read_json(P1_REGISTRY)
    configuration: dict[str, Any] = {
        "evidence_type": "p1_source_only_shadow",
        "arm": slot["arm"],
        "capacity": "full",
        "epochs": optimization["maximum_epochs"],
        "warmup_epochs": 5,
        "steps_per_epoch": optimization["update_blocks_per_epoch"],
        "batch_size": optimization["batch_size"],
        "patience": 0,
        "selection_start_epoch": 0,
        "learning_rate": optimization["learning_rate"],
        "controller_lr": optimization["controller_learning_rate"],
        "cutoff": 12.0,
        "future_times": [24.0, 36.0],
        "hurdle": True,
        "device": device,
        "precision": precision,
        "evaluation_roles": ["select"],
        "model": registry["model_config"],
    }
    return configuration


def select_common_epoch(
    histories: Sequence[Sequence[dict[str, Any]]], *, eligible_after: int, patience: int
) -> dict[str, Any]:
    if len(histories) != 3:
        raise ValueError("Common-epoch selection requires exactly three shadow histories")
    length = min((len(history) for history in histories), default=0)
    if length <= eligible_after:
        raise ValueError("Shadow histories do not reach the frozen eligibility epoch")
    if patience <= 0:
        raise ValueError("Aggregate patience must be positive")

    curve: list[dict[str, Any]] = []
    best_epoch: int | None = None
    best_mean = math.inf
    stopped_epoch = length - 1
    for epoch in range(length):
        values = [float(history[epoch]["selection_mae"]) for history in histories]
        finite = all(math.isfinite(value) for value in values)
        mean = sum(values) / 3 if finite else None
        curve.append({"epoch": epoch, "rotation_mae": values, "mean_mae": mean})
        if epoch < eligible_after or mean is None:
            continue
        if mean < best_mean:
            best_mean = mean
            best_epoch = epoch
        if best_epoch is not None and epoch - best_epoch >= patience:
            stopped_epoch = epoch
            break
    if best_epoch is None:
        raise ValueError("No finite aggregate shadow epoch was eligible")
    return {
        "selected_epoch": best_epoch,
        "selected_mean_mae": best_mean,
        "stopped_epoch": stopped_epoch,
        "eligible_after_epoch": eligible_after,
        "aggregate_patience": patience,
        "curve": curve[: stopped_epoch + 1],
    }


@dataclasses.dataclass
class _ShadowState:
    rotation: int
    splits: dict[str, list[str]]
    scaler: Standardizer
    full: dict[str, Any]
    selection: dict[str, Any]
    model: Any
    parameters: list[torch.nn.Parameter]
    optimizer: torch.optim.Optimizer
    controller_optimizer: torch.optim.Optimizer | None
    loss_config: LossConfig
    spec: dict[str, Any]
    enabled_aux: tuple[bool, bool, bool]
    rng: np.random.Generator
    meta_rng: np.random.Generator
    history: list[dict[str, Any]]
    warmup_records: list[dict[str, Any]]


def _shadow_state(
    protocol: dict[str, Any],
    slot: dict[str, Any],
    blocks: Sequence[Sequence[str]],
    test: Sequence[str],
    trajectories: Sequence[Any],
    rotation: int,
    configuration: dict[str, Any],
    torch_device: torch.device,
) -> _ShadowState:
    splits = shadow_splits(blocks, rotation, test)
    development = splits["fit"] + splits["meta"]
    raw = make_batch(
        select_groups(trajectories, development), cutoff=12.0, future_times=[24.0, 36.0]
    )
    scaler = Standardizer.fit(raw)
    full = scaler.transform(raw)
    selection = scaler.transform(
        make_batch(
            select_groups(trajectories, splits["select"]),
            cutoff=12.0,
            future_times=[24.0, 36.0],
        )
    )
    seed = int(slot["seed"])
    seed_all(seed, configuration.get("cpu_threads", 1))
    model, parameters, spec, enabled = _model_for_slot(configuration, slot, full)
    if spec.get("metadata") == "zero":
        full["metadata"].zero_()
        selection["metadata"].zero_()
    model = model.to(torch_device)
    parameters = list(model.parameters()) if slot["arm"] == "convlstm" else model.online_parameters()
    optimizer = torch.optim.AdamW(
        parameters,
        lr=configuration["learning_rate"],
        weight_decay=1e-4,
    )
    controller_optimizer = (
        None
        if slot["arm"] == "convlstm"
        else torch.optim.Adam(
            model.controller.parameters(), lr=configuration["controller_lr"]
        )
    )
    loss_config = LossConfig()
    if spec.get("supervised"):
        loss_config.variance_weight = 0.0
        loss_config.covariance_weight = 0.0
        loss_config.auxiliary_budget = 0.0
    return _ShadowState(
        rotation=rotation,
        splits=splits,
        scaler=scaler,
        full=full,
        selection=selection,
        model=model,
        parameters=parameters,
        optimizer=optimizer,
        controller_optimizer=controller_optimizer,
        loss_config=loss_config,
        spec=spec,
        enabled_aux=enabled,
        rng=np.random.default_rng(seed),
        meta_rng=np.random.default_rng(seed + 982451653),
        history=[],
        warmup_records=[],
    )


def _advance_shadow_epoch(
    state: _ShadowState,
    epoch: int,
    configuration: dict[str, Any],
    torch_device: torch.device,
) -> float:
    spec = state.spec
    enabled = state.enabled_aux
    warmup_epochs = int(configuration["warmup_epochs"])
    state.model.train()
    if epoch % 2:
        fit_groups, meta_groups = state.splits["meta"], state.splits["fit"]
    else:
        fit_groups, meta_groups = state.splits["fit"], state.splits["meta"]
    steps = []
    epoch_started = time.perf_counter()
    for _ in range(int(configuration["steps_per_epoch"])):
        fit_index = sample_groups(
            state.full, fit_groups, int(configuration["batch_size"]), state.rng
        )
        fit_batch = move_batch(subset_batch(state.full, fit_index), torch_device)
        meta_log: dict[str, Any] = {}
        with torch.autocast(
            device_type=torch_device.type,
            dtype=torch.bfloat16,
            enabled=configuration["precision"] == "bf16",
        ):
            if epoch >= warmup_epochs and spec["mode"] in {"context", "global"}:
                if state.controller_optimizer is None:
                    raise RuntimeError("Adaptive P1 arm has no controller optimizer")
                meta_index = sample_groups(
                    state.full,
                    meta_groups,
                    int(configuration["batch_size"]),
                    state.meta_rng,
                )
                meta_batch = move_batch(
                    subset_batch(state.full, meta_index), torch_device
                )
                meta_log = meta_step(
                    state.model,
                    fit_batch,
                    meta_batch,
                    state.controller_optimizer,
                    inner_lr=configuration["learning_rate"],
                    loss_config=state.loss_config,
                    weight_mode=spec["mode"],
                    enabled_aux=enabled,
                )
            state.optimizer.zero_grad(set_to_none=True)
            bundle: dict[str, Any]
            if configuration["arm"] == "convlstm":
                output = state.model(fit_batch)
                primary, branch, valid, _, _ = primary_components(
                    state.model, fit_batch, output
                )
                bundle = {
                    "objective": hierarchical_mean(primary + 0.25 * branch, valid, fit_batch),
                    "primary": hierarchical_mean(primary, valid, fit_batch),
                }
            else:
                bundle = loss_bundle(
                    state.model,
                    fit_batch,
                    config=state.loss_config,
                    weight_mode="fixed" if epoch < warmup_epochs else spec["mode"],
                    enabled_aux=enabled,
                )
        if not torch.isfinite(bundle["objective"]):
            raise FloatingPointError(
                f"Nonfinite shadow objective at rotation {state.rotation}, epoch {epoch}"
            )
        bundle["objective"].backward()
        gradient = torch.nn.utils.clip_grad_norm_(
            state.parameters, 1.0, error_if_nonfinite=True
        )
        state.optimizer.step()
        if configuration["arm"] != "convlstm":
            state.model.update_target(
                0.99 + 0.009 * epoch / max(1, configuration["epochs"] - 1)
            )
        if epoch < warmup_epochs and configuration["arm"] != "convlstm":
            state.warmup_records.append(
                {
                    **{
                        key: bundle[key].detach().clone()
                        for key in ("auxiliaries", "eligible")
                    },
                    "hierarchy": bundle["hierarchy"],
                }
            )
        step_log = {
            "objective": float(bundle["objective"].detach()),
            "primary": float(bundle["primary"].detach()),
            "gradient_norm": float(gradient),
            **meta_log,
        }
        if getattr(state.model.config, "safe_residual_gate", False):
            step_log.update(
                do_no_harm=float(bundle["do_no_harm"].detach()),
                gate_supervision=float(bundle["gate_supervision"].detach()),
                gate_activation=float(bundle["gate_activation"].detach()),
            )
        steps.append(step_log)
    if epoch == warmup_epochs - 1 and configuration["arm"] != "convlstm":
        freeze_auxiliary_scales(state.model, state.warmup_records, 1e-6)
        state.warmup_records = []
    selection_batch = move_batch(state.selection, torch_device)
    with torch.autocast(
        device_type=torch_device.type,
        dtype=torch.bfloat16,
        enabled=configuration["precision"] == "bf16",
    ):
        rows, diagnostics, _ = evaluate(state.model, selection_batch)
    score = summarize_rows(rows)["all_case_mae"]
    if score is None or not math.isfinite(float(score)):
        raise RuntimeError(
            f"Nonfinite shadow selection at rotation {state.rotation}, epoch {epoch}"
        )
    state.history.append(
        {
            "epoch": epoch,
            "selection_mae": float(score),
            "elapsed_seconds": time.perf_counter() - epoch_started,
            "steps": steps,
            "selection_diagnostics": diagnostics,
            "outer_test_outcomes_opened": False,
        }
    )
    return float(score)


def run_slot_shadows(
    protocol: dict[str, Any],
    slot: dict[str, Any],
    blocks: Sequence[Sequence[str]],
    test: Sequence[str],
    trajectories: Sequence[Any],
    output: Path,
    *,
    device: str,
    precision: str,
) -> dict[str, Any]:
    slot_output = output / "slots" / slot["slot_id"]
    selection_path = slot_output / "shadow_selection.json"
    if selection_path.exists():
        return validate_shadow_selection(read_json(selection_path), slot, output)
    if device != "cuda" or precision != "bf16":
        raise ValueError("Canonical P1.05 execution requires CUDA BF16")
    existing = [
        path
        for rotation in range(3)
        if (path := slot_output / "shadows" / f"rotation-{rotation}" / "attempt-001").exists()
    ]
    if existing:
        raise FileExistsError(
            "Incomplete synchronized shadow attempt exists; retain it and use a new attempt path"
        )
    configuration = shadow_configuration(protocol, slot, device=device, precision=precision)
    torch_device = torch.device(device)
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but no CUDA device is available")
    torch.cuda.reset_peak_memory_stats(torch_device)
    states = [
        _shadow_state(
            protocol,
            slot,
            blocks,
            test,
            trajectories,
            rotation,
            configuration,
            torch_device,
        )
        for rotation in range(3)
    ]
    optimization = protocol["optimization"]
    eligible_after = int(optimization["selection_eligible_after_epoch"])
    patience = int(optimization["aggregate_patience"])
    best_epoch: int | None = None
    best_mean = math.inf
    best_states: list[dict[str, torch.Tensor]] | None = None
    aggregate_curve = []
    started = time.perf_counter()
    try:
        for epoch in range(int(optimization["maximum_epochs"])):
            scores = [
                _advance_shadow_epoch(state, epoch, configuration, torch_device)
                for state in states
            ]
            mean = sum(scores) / 3
            aggregate_curve.append(
                {"epoch": epoch, "rotation_mae": scores, "mean_mae": mean}
            )
            if epoch >= eligible_after and mean < best_mean:
                best_epoch = epoch
                best_mean = mean
                best_states = [
                    {
                        key: value.detach().cpu().clone()
                        for key, value in state.model.state_dict().items()
                    }
                    for state in states
                ]
            if best_epoch is not None and epoch - best_epoch >= patience:
                break
    except Exception as error:
        for state in states:
            attempt = (
                slot_output
                / "shadows"
                / f"rotation-{state.rotation}"
                / "attempt-001"
            )
            write_json(
                attempt / "failure.json",
                {
                    "schema_version": 1,
                    "task": "P1.05",
                    "slot_id": slot["slot_id"],
                    "rotation": state.rotation,
                    "status": "failed_attempt_retained",
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "completed_epochs": len(state.history),
                    "outer_test_outcomes_opened": False,
                },
            )
        raise
    if best_epoch is None or best_states is None:
        raise RuntimeError("No finite common shadow epoch was selected")

    torch.cuda.synchronize(torch_device)
    shadow_receipts = []
    for state, selected_state in zip(states, best_states, strict=True):
        attempt = (
            slot_output / "shadows" / f"rotation-{state.rotation}" / "attempt-001"
        )
        checkpoint = attempt / "checkpoint.pt"
        checkpoint.parent.mkdir(parents=True, exist_ok=False)
        torch.save(
            {
                "model_state": selected_state,
                "model_config": dataclasses.asdict(state.model.config),
                "method": slot["arm"],
                "preprocessing": state.scaler.to_dict(),
                "seed": slot["seed"],
                "best_epoch": best_epoch,
                "checkpoint_rule": "common_aggregate_epoch",
            },
            checkpoint,
        )
        history_path = attempt / "history.json"
        write_json(history_path, state.history)
        receipt_path = attempt / "receipt.json"
        receipt = {
            "schema_version": 1,
            "task": "P1.05",
            "slot_id": slot["slot_id"],
            "rotation": state.rotation,
            "status": "completed",
            "evidence_type": "p1_source_only_shadow",
            "protocol_sha256": sha256(PROTOCOL),
            "runner_sha256": sha256(Path(__file__)),
            "outer_fold": slot["outer_fold"],
            "arm": slot["arm"],
            "seed": slot["seed"],
            "epochs_run": len(state.history),
            "selected_common_epoch": best_epoch,
            "selection_mae_at_common_epoch": state.history[best_epoch]["selection_mae"],
            "aggregate_mean_mae_at_common_epoch": best_mean,
            "device": str(torch_device),
            "precision": precision,
            "cuda_device_name": torch.cuda.get_device_name(torch_device),
            "cuda_peak_memory_bytes": torch.cuda.max_memory_allocated(torch_device),
            "checkpoint": str(checkpoint.relative_to(ROOT)),
            "checkpoint_sha256": sha256(checkpoint),
            "history": str(history_path.relative_to(ROOT)),
            "outer_test_outcomes_opened": False,
        }
        write_json(receipt_path, receipt)
        shadow_receipts.append(
            {
                "rotation": state.rotation,
                "receipt": str(receipt_path.relative_to(ROOT)),
                "receipt_sha256": sha256(receipt_path),
                "history": str(history_path.relative_to(ROOT)),
                "history_sha256": sha256(history_path),
            }
        )
    selection = {
        "selected_epoch": best_epoch,
        "selected_mean_mae": best_mean,
        "stopped_epoch": len(aggregate_curve) - 1,
        "eligible_after_epoch": eligible_after,
        "aggregate_patience": patience,
        "curve": aggregate_curve,
    }
    result = {
        "schema_version": 1,
        "task": "P1.05",
        "slot_id": slot["slot_id"],
        "status": "source_shadow_selection_completed",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_sha256": sha256(PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "outer_fold": slot["outer_fold"],
        "arm": slot["arm"],
        "seed": slot["seed"],
        "shadow_receipts": shadow_receipts,
        "training_and_selection_seconds": time.perf_counter() - started,
        **selection,
        "outer_test_outcomes_opened": False,
        "final_refit_completed": False,
    }
    write_json(selection_path, result)
    return result


def _model_for_slot(
    configuration: dict[str, Any], slot: dict[str, Any], full: dict[str, Any]
) -> tuple[Any, list[torch.nn.Parameter], dict[str, Any], tuple[bool, bool, bool]]:
    arm = str(slot["arm"])
    if arm not in METHODS:
        raise ValueError(f"Unknown frozen P1 arm: {arm}")
    registry_arms = {item["id"] for item in read_json(P1_REGISTRY)["learned_arms"]}
    if arm not in registry_arms:
        raise ValueError(f"P1 arm is absent from the frozen model registry: {arm}")
    spec = METHODS[arm]
    base: dict[str, Any] = {
        "image_channels": full["images"].shape[2],
        "numerical_dim": full["numerical"].shape[-1],
        "metadata_dim": full["metadata"].shape[-1],
        "context_dim": full["context"].shape[-1],
        "hurdle": True,
        "gate_mode": spec.get("gate_mode", "learned"),
    }
    base.update(configuration["model"])
    for flag in (
        "residual_prior",
        "safe_residual_gate",
        "temporal_delta_fusion",
        "exact_safe_median",
        "learned_numerical_anchor",
        "temporal_rate_normalization",
    ):
        if spec.get(flag):
            base[flag] = True
    if spec.get("image_encoder_type"):
        base["image_encoder_type"] = spec["image_encoder_type"]
    if spec.get("latent_persistence"):
        base["latent_persistence"] = True
    config = ModelConfig(**base)
    model: Any
    parameters: list[torch.nn.Parameter]
    if arm == "convlstm":
        model = ConvLSTMForecaster(config.metadata_dim, hurdle=config.hurdle)
        model.config = config
        parameters = list(model.parameters())
    else:
        model = CAJEPA(config)
        parameters = model.online_parameters()
    enabled = spec.get("enabled_aux", (True, True, True))
    if spec.get("supervised"):
        enabled = (False, False, False)
    if not isinstance(enabled, tuple) or len(enabled) != 3:
        raise ValueError(f"P1 arm has invalid auxiliary declaration: {arm}")
    return model, parameters, spec, enabled


def run_final_refit(
    protocol: dict[str, Any],
    slot: dict[str, Any],
    blocks: Sequence[Sequence[str]],
    test: Sequence[str],
    trajectories: Sequence[Any],
    output: Path,
    selection: dict[str, Any],
    *,
    device: str,
    precision: str,
) -> dict[str, Any]:
    """Run the frozen outcome-blind final refit and open its outer fold once."""
    slot_output = output / "slots" / slot["slot_id"]
    refit_output = slot_output / "final_refit" / "attempt-001"
    receipt_path = refit_output / "receipt.json"
    if receipt_path.exists():
        return validate_final_receipt(
            read_json(receipt_path), slot, output, selection
        )
    if device != "cuda" or precision != "bf16":
        raise ValueError("Canonical P1.05 execution requires CUDA BF16")
    if selection.get("outer_test_outcomes_opened") is not False:
        raise ValueError("Shadow selection must keep outer-test outcomes sealed")
    selected_epoch = int(selection["selected_epoch"])
    epochs = selected_epoch + 1
    if not 1 <= epochs <= int(protocol["optimization"]["maximum_epochs"]):
        raise ValueError("Selected common epoch is outside the frozen budget")
    refit_output.mkdir(parents=True, exist_ok=True)

    configuration = shadow_configuration(protocol, slot, device=device, precision=precision)
    configuration.update(
        evidence_type="p1_outcome_blind_final_refit",
        epochs=epochs,
        checkpoint_rule="last_epoch_only",
        role_schedule="three_block_rotating_meta",
        evaluation_roles=["test_clean_once"],
    )
    development = [group for block in blocks for group in block]
    if len(development) != len(set(development)):
        raise ValueError("Final-refit source role blocks overlap")

    seed = int(slot["seed"])
    seed_all(seed, configuration.get("cpu_threads", 1))
    torch_device = torch.device(device)
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but no CUDA device is available")
    torch.cuda.reset_peak_memory_stats(torch_device)
    raw = make_batch(
        select_groups(trajectories, development), cutoff=12.0, future_times=[24.0, 36.0]
    )
    scaler = Standardizer.fit(raw)
    full = move_batch(scaler.transform(raw), torch_device)
    model, parameters, spec, enabled = _model_for_slot(configuration, slot, full)
    if spec.get("metadata") == "zero":
        full["metadata"].zero_()
    model = model.to(torch_device)
    parameters = list(model.parameters()) if slot["arm"] == "convlstm" else model.online_parameters()
    optimizer = torch.optim.AdamW(
        parameters,
        lr=configuration["learning_rate"],
        weight_decay=1e-4,
    )
    controller_optimizer = (
        None
        if slot["arm"] == "convlstm"
        else torch.optim.Adam(
            model.controller.parameters(), lr=configuration["controller_lr"]
        )
    )
    loss_config = LossConfig()
    if spec.get("supervised"):
        loss_config.variance_weight = 0.0
        loss_config.covariance_weight = 0.0
        loss_config.auxiliary_budget = 0.0
    warmup_epochs = int(configuration["warmup_epochs"])
    warmup_records: list[dict[str, Any]] = []
    history = []
    rng = np.random.default_rng(seed)
    meta_rng = np.random.default_rng(seed + 982451653)
    started = time.perf_counter()
    try:
        for epoch in range(epochs):
            epoch_started = time.perf_counter()
            model.train()
            meta_block = epoch % 3
            meta_groups = list(blocks[meta_block])
            fit_groups = [
                group
                for index, block in enumerate(blocks)
                if index != meta_block
                for group in block
            ]
            steps = []
            for _ in range(int(configuration["steps_per_epoch"])):
                fit_index = sample_groups(full, fit_groups, int(configuration["batch_size"]), rng)
                fit_batch = subset_batch(full, fit_index)
                meta_log: dict[str, Any] = {}
                with torch.autocast(device_type="cuda", dtype=torch.bfloat16, enabled=True):
                    if epoch >= warmup_epochs and spec["mode"] in {"context", "global"}:
                        if controller_optimizer is None:
                            raise RuntimeError("Adaptive P1 arm has no controller optimizer")
                        meta_index = sample_groups(
                            full, meta_groups, int(configuration["batch_size"]), meta_rng
                        )
                        meta_batch = subset_batch(full, meta_index)
                        meta_log = meta_step(
                            model,
                            fit_batch,
                            meta_batch,
                            controller_optimizer,
                            inner_lr=configuration["learning_rate"],
                            loss_config=loss_config,
                            weight_mode=spec["mode"],
                            enabled_aux=enabled,
                        )
                    optimizer.zero_grad(set_to_none=True)
                    bundle: dict[str, Any]
                    if slot["arm"] == "convlstm":
                        output_values = model(fit_batch)
                        primary, branch, valid, _, _ = primary_components(
                            model, fit_batch, output_values
                        )
                        bundle = {
                            "objective": hierarchical_mean(
                                primary + 0.25 * branch, valid, fit_batch
                            ),
                            "primary": hierarchical_mean(primary, valid, fit_batch),
                        }
                    else:
                        bundle = loss_bundle(
                            model,
                            fit_batch,
                            config=loss_config,
                            weight_mode=(
                                "fixed" if epoch < warmup_epochs else spec["mode"]
                            ),
                            enabled_aux=enabled,
                        )
                if not torch.isfinite(bundle["objective"]):
                    raise FloatingPointError(f"Nonfinite final-refit objective at epoch {epoch}")
                bundle["objective"].backward()
                gradient = torch.nn.utils.clip_grad_norm_(
                    parameters, 1.0, error_if_nonfinite=True
                )
                optimizer.step()
                if slot["arm"] != "convlstm":
                    model.update_target(0.99 + 0.009 * epoch / max(1, epochs - 1))
                if epoch < warmup_epochs and slot["arm"] != "convlstm":
                    warmup_records.append(
                        {
                            **{
                                key: bundle[key].detach().clone()
                                for key in ("auxiliaries", "eligible")
                            },
                            "hierarchy": bundle["hierarchy"],
                        }
                    )
                step_log = {
                    "objective": float(bundle["objective"].detach()),
                    "primary": float(bundle["primary"].detach()),
                    "gradient_norm": float(gradient),
                    **meta_log,
                }
                if getattr(model.config, "safe_residual_gate", False):
                    step_log.update(
                        do_no_harm=float(bundle["do_no_harm"].detach()),
                        gate_supervision=float(bundle["gate_supervision"].detach()),
                        gate_activation=float(bundle["gate_activation"].detach()),
                    )
                steps.append(step_log)
            if epoch == warmup_epochs - 1 and slot["arm"] != "convlstm":
                freeze_auxiliary_scales(model, warmup_records, 1e-6)
                warmup_records = []
            history.append(
                {
                    "epoch": epoch,
                    "meta_block": meta_block,
                    "fit_parent_count": len(fit_groups),
                    "meta_parent_count": len(meta_groups),
                    "elapsed_seconds": time.perf_counter() - epoch_started,
                    "steps": steps,
                    "selection_outcome_read": False,
                    "outer_test_outcome_read": False,
                }
            )
            write_json(
                refit_output / "training_progress.json",
                {
                    "epoch": epoch,
                    "epochs": epochs,
                    "checkpoint_rule": "last_epoch_only",
                    "selection_outcomes_used": False,
                    "outer_test_outcomes_opened": False,
                },
            )
    except Exception as error:
        write_json(
            refit_output / "failure.json",
            {
                "schema_version": 1,
                "task": "P1.05",
                "slot_id": slot["slot_id"],
                "status": "failed_attempt_retained",
                "error_type": type(error).__name__,
                "error": str(error),
                "outer_test_outcomes_opened": False,
            },
        )
        raise

    checkpoint = refit_output / "checkpoint.pt"
    torch.save(
        {
            "model_state": {
                key: value.detach().clone() for key, value in model.state_dict().items()
            },
            "model_config": dataclasses.asdict(model.config),
            "method": slot["arm"],
            "preprocessing": scaler.to_dict(),
            "seed": seed,
            "best_epoch": selected_epoch,
            "checkpoint_rule": "last_epoch_only",
        },
        checkpoint,
    )

    # This is the sole outer-test evaluation for the slot.  It occurs only
    # after source-only selection and the outcome-blind refit are complete.
    predictions_path = refit_output / "predictions_test_clean.json"
    distribution_path = refit_output / "distribution_test_clean.npz"
    try:
        raw_test = make_batch(
            select_groups(trajectories, test), cutoff=12.0, future_times=[24.0, 36.0]
        )
        test_batch = move_batch(scaler.transform(raw_test), torch_device)
        if spec.get("metadata") == "zero":
            test_batch["metadata"].zero_()
        with torch.autocast(device_type="cuda", dtype=torch.bfloat16, enabled=True):
            rows, diagnostics, raw_output = evaluate(model, test_batch)
        write_json(predictions_path, rows)
        retained = ["mu", "sigma", "weights", "zero_logit", "failure"]
        if getattr(model.config, "safe_residual_gate", False):
            retained += [
                "correction_gate",
                "support_score",
                "baseline_point",
                "proposed_correction",
                "safe_point",
            ]
        np.savez_compressed(
            distribution_path,
            **{name: raw_output[name].detach().cpu().numpy() for name in retained},
        )
        torch.cuda.synchronize(torch_device)
    except Exception as error:
        write_json(
            refit_output / "failure.json",
            {
                "schema_version": 1,
                "task": "P1.05",
                "slot_id": slot["slot_id"],
                "status": "failed_attempt_retained",
                "phase": "single_outer_test_evaluation",
                "error_type": type(error).__name__,
                "error": str(error),
                "outer_test_outcomes_opened": True,
            },
        )
        raise
    history_path = refit_output / "history.json"
    write_json(history_path, history)
    receipt = {
        "schema_version": 1,
        "task": "P1.05",
        "slot_id": slot["slot_id"],
        "status": "completed",
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_sha256": sha256(PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "outer_fold": slot["outer_fold"],
        "arm": slot["arm"],
        "seed": seed,
        "selected_common_epoch": selected_epoch,
        "selected_source_validation_mean_mae": selection["selected_mean_mae"],
        "epochs_run": epochs,
        "checkpoint_rule": "last_epoch_only",
        "role_schedule": "three_block_rotating_meta",
        "selection_outcomes_used_for_refit_checkpoint": False,
        "outer_test_openings": 1,
        "outer_test_outcomes_opened": True,
        "test_clean": summarize_rows(rows),
        "test_diagnostics": diagnostics,
        "device": str(torch_device),
        "precision": precision,
        "cuda_device_name": torch.cuda.get_device_name(torch_device),
        "cuda_peak_memory_bytes": torch.cuda.max_memory_allocated(torch_device),
        "training_and_evaluation_seconds": time.perf_counter() - started,
        "parameters_total": sum(parameter.numel() for parameter in model.parameters()),
        "parameters_optimized": sum(parameter.numel() for parameter in parameters),
        "checkpoint": str(checkpoint.relative_to(ROOT)),
        "checkpoint_sha256": sha256(checkpoint),
        "history": str(history_path.relative_to(ROOT)),
        "history_sha256": sha256(history_path),
        "predictions": str(predictions_path.relative_to(ROOT)),
        "predictions_sha256": sha256(predictions_path),
        "distribution": str(distribution_path.relative_to(ROOT)),
        "distribution_sha256": sha256(distribution_path),
    }
    write_json(receipt_path, receipt)
    return receipt


def run_slot(
    protocol: dict[str, Any],
    slot: dict[str, Any],
    blocks: Sequence[Sequence[str]],
    test: Sequence[str],
    trajectories: Sequence[Any],
    output: Path,
    *,
    device: str,
    precision: str,
) -> dict[str, Any]:
    summary_path = output / "slots" / slot["slot_id"] / "slot_summary.json"
    if summary_path.exists():
        summary = read_json(summary_path)
        selection = validate_shadow_selection(
            read_json(output / "slots" / slot["slot_id"] / "shadow_selection.json"),
            slot,
            output,
        )
        receipt_path = output / "slots" / slot["slot_id"] / "final_refit/attempt-001/receipt.json"
        final = validate_final_receipt(read_json(receipt_path), slot, output, selection)
        if summary.get("runner_sha256") != sha256(Path(__file__)):
            raise ValueError("Cached slot summary runner binding changed")
        if summary.get("protocol_sha256") != sha256(PROTOCOL):
            raise ValueError("Cached slot summary protocol binding changed")
        if summary.get("slot_id") != slot["slot_id"]:
            raise ValueError("Cached slot summary has invalid slot ID")
        if summary.get("shadow_selection_sha256") != sha256(
            output / "slots" / slot["slot_id"] / "shadow_selection.json"
        ):
            raise ValueError("Cached slot summary shadow selection digest changed")
        if summary.get("final_refit_receipt_sha256") != sha256(receipt_path):
            raise ValueError("Cached slot summary final receipt digest changed")
        if summary.get("selected_epoch") != selection["selected_epoch"]:
            raise ValueError("Cached slot summary selected epoch changed")
        if summary.get("selected_mean_mae") != selection["selected_mean_mae"]:
            raise ValueError("Cached slot summary selected mean changed")
        if summary.get("final_refit_completed") != (final["status"] == "completed"):
            raise ValueError("Cached slot summary final-refit state changed")
        return summary
    selection = run_slot_shadows(
        protocol,
        slot,
        blocks,
        test,
        trajectories,
        output,
        device=device,
        precision=precision,
    )
    final = run_final_refit(
        protocol,
        slot,
        blocks,
        test,
        trajectories,
        output,
        selection,
        device=device,
        precision=precision,
    )
    summary = {
        "schema_version": 1,
        "task": "P1.05",
        "slot_id": slot["slot_id"],
        "status": "completed",
        "protocol_sha256": sha256(PROTOCOL),
        "runner_sha256": sha256(Path(__file__)),
        "outer_fold": slot["outer_fold"],
        "arm": slot["arm"],
        "seed": slot["seed"],
        "selected_epoch": selection["selected_epoch"],
        "selected_mean_mae": selection["selected_mean_mae"],
        "shadow_selection": str(
            (output / "slots" / slot["slot_id"] / "shadow_selection.json").relative_to(ROOT)
        ),
        "shadow_selection_sha256": sha256(
            output / "slots" / slot["slot_id"] / "shadow_selection.json"
        ),
        "final_refit_receipt": str(
            (
                output
                / "slots"
                / slot["slot_id"]
                / "final_refit/attempt-001/receipt.json"
            ).relative_to(ROOT)
        ),
        "final_refit_receipt_sha256": sha256(
            output / "slots" / slot["slot_id"] / "final_refit/attempt-001/receipt.json"
        ),
        "final_refit_completed": final["status"] == "completed",
        "outer_test_outcomes_opened": final["outer_test_outcomes_opened"],
    }
    write_json(summary_path, summary)
    return summary


def summarize_completion(slot_summaries: Iterable[dict[str, Any]]) -> dict[str, Any]:
    summaries = list(slot_summaries)
    if len(summaries) != 125:
        raise ValueError("P1 completion requires all 125 declared slots")
    if len({summary.get("slot_id") for summary in summaries}) != 125:
        raise ValueError("P1 completion contains duplicate slot summaries")
    if any(
        summary.get("status") != "completed"
        or summary.get("final_refit_completed") is not True
        or summary.get("outer_test_outcomes_opened") is not True
        for summary in summaries
    ):
        raise ValueError("P1 completion contains an unresolved slot")
    by_arm = {
        arm: sum(summary.get("arm") == arm for summary in summaries)
        for arm in read_json(PROTOCOL)["arms"]
    }
    by_outer_fold = {
        str(outer): sum(summary.get("outer_fold") == outer for summary in summaries)
        for outer in range(5)
    }
    by_seed = {
        str(seed): sum(summary.get("seed") == seed for summary in summaries)
        for seed in read_json(PROTOCOL)["seeds"]
    }
    if set(by_arm.values()) != {25}:
        raise ValueError("P1 completion does not contain 25 slots per arm")
    if set(by_outer_fold.values()) != {25}:
        raise ValueError("P1 completion does not contain 25 slots per outer fold")
    if set(by_seed.values()) != {25}:
        raise ValueError("P1 completion does not contain 25 slots per seed")
    return {
        "schema_version": 1,
        "task": "P1.05",
        "status": "passed",
        "declared_final_slots": 125,
        "completed_final_slots": 125,
        "declared_shadow_fits": 375,
        "completed_shadow_fits": 375,
        "by_arm": by_arm,
        "by_outer_fold": by_outer_fold,
        "by_seed": by_seed,
        "outer_test_openings": 125,
        "post_matrix_interventions_completed": False,
        "effect_analysis_completed": False,
        "claim_boundary": "Matrix completion only; P1.06 interventions and P1.07 parent-level effect analysis remain separate tasks.",
    }


def reconcile(output: Path) -> dict[str, Any]:
    protocol = verify_protocol()
    summaries = []
    missing = []
    for slot in protocol["slots"]:
        path = output / "slots" / slot["slot_id"] / "slot_summary.json"
        if not path.is_file():
            missing.append(slot["slot_id"])
            continue
        summary = read_json(path)
        selection_path = output / "slots" / slot["slot_id"] / "shadow_selection.json"
        receipt_path = output / "slots" / slot["slot_id"] / "final_refit/attempt-001/receipt.json"
        selection = validate_shadow_selection(read_json(selection_path), slot, output)
        validate_final_receipt(read_json(receipt_path), slot, output, selection)
        if summary.get("slot_id") != slot["slot_id"]:
            raise ValueError("P1 slot summary does not match its frozen slot")
        if summary.get("protocol_sha256") != sha256(PROTOCOL):
            raise ValueError("P1 slot summary protocol binding changed")
        if summary.get("runner_sha256") != sha256(Path(__file__)):
            raise ValueError("P1 slot summary runner binding changed")
        if summary.get("shadow_selection_sha256") != sha256(selection_path):
            raise ValueError("P1 slot summary shadow selection digest changed")
        if summary.get("final_refit_receipt_sha256") != sha256(receipt_path):
            raise ValueError("P1 slot summary final receipt digest changed")
        summaries.append(summary)
    if missing:
        raise ValueError(f"P1 matrix is incomplete; missing {len(missing)} slot summaries")
    analysis = summarize_completion(summaries)
    analysis.update(
        completed_at_utc=datetime.now(timezone.utc).isoformat(),
        protocol=str(PROTOCOL.relative_to(ROOT)),
        protocol_sha256=sha256(PROTOCOL),
        runner_sha256=sha256(Path(__file__)),
    )
    write_json(output / "p1_matrix_completion.json", analysis)
    return analysis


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
        raise SystemExit("P1 execution output must remain under the bound repository root") from error
    if args.verify_only:
        protocol = verify_protocol()
        print(
            json.dumps(
                {
                    "status": "ready_for_admitted_dispatch",
                    "task": "P1.05",
                    "protocol": str(PROTOCOL.relative_to(ROOT)),
                    "protocol_sha256": sha256(PROTOCOL),
                    "runner_sha256": sha256(Path(__file__)),
                    "declared_final_slots": len(protocol["slots"]),
                    "declared_shadow_fits": 3 * len(protocol["slots"]),
                    "pilot_status": "passed",
                    "outer_test_outcomes_opened": False,
                },
                indent=2,
            )
        )
        return
    if args.reconcile_only:
        print(json.dumps(reconcile(output), indent=2))
        return
    if not args.slot_id:
        raise SystemExit("--slot-id is required unless --reconcile-only is used")
    protocol = verify_protocol()
    slot = next((item for item in protocol["slots"] if item["slot_id"] == args.slot_id), None)
    if slot is None:
        raise SystemExit(f"Unknown frozen P1 slot: {args.slot_id}")
    # Loading the 256-pixel trajectories is intentionally delayed until all
    # immutable protocol and checkpoint bindings have passed.
    from ca_jepa.biological import bind_parents
    from ca_jepa.data import load_trajectories

    units = read_units(P1_UNITS)
    blocks, test = parent_role_blocks(int(slot["outer_fold"]), units)
    trajectories = bind_parents(load_trajectories(DATASET, verify=True), units)
    result = run_slot(
        protocol,
        slot,
        blocks,
        test,
        trajectories,
        output,
        device=args.device,
        precision=args.precision,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
