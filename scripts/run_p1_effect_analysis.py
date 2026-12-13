#!/usr/bin/env python3
"""Run P1.07's frozen parent-level development analysis.

This analysis is unavailable until the learned matrix, four numerical baseline
families, and all six inference-only intervention conditions reconcile.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np
from scipy.special import expit

from ca_jepa.distributions import HurdleLogNormalMixture

if __package__:
    from scripts import run_p1_baselines as baseline_runner
    from scripts import run_p1_interventions as intervention_runner
    from scripts import run_p1_matrix as matrix_runner
else:
    import run_p1_baselines as baseline_runner
    import run_p1_interventions as intervention_runner
    import run_p1_matrix as matrix_runner


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/analysis_protocol_v1/p1_analysis.json"
ANALYSIS_RECEIPT = ROOT / "results/conference_ready_20261207/P1/analysis_protocol_v1/receipt.json"
FREEZE_SCRIPT = ROOT / "scripts/freeze_p1_effect_analysis.py"
P1_PROTOCOL = ROOT / "results/conference_ready_20261207/P1/protocol_v8/p1_protocol.json"
P1_UNITS = ROOT / "results/conference_ready_20261207/P1/parent_folds_v2/biological_units.json"
MATRIX_OUTPUT = ROOT / "results/conference_ready_20261207/P1/matrix_execution_v1"
BASELINE_OUTPUT = ROOT / "results/conference_ready_20261207/P1/baseline_execution_v1"
INTERVENTION_OUTPUT = ROOT / "results/conference_ready_20261207/P1/intervention_execution_v1"
DEFAULT_OUTPUT = ROOT / "results/conference_ready_20261207/P1/effect_analysis_v1"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def verify_protocol(*, require_dependencies: bool) -> dict[str, Any]:
    protocol = read_json(ANALYSIS_PROTOCOL)
    receipt = read_json(ANALYSIS_RECEIPT)
    if protocol.get("status") != "frozen_not_executed":
        raise ValueError("P1.07 analysis protocol is not frozen and unexecuted")
    if receipt.get("status") != "passed" or receipt.get("analysis_started") is not False:
        raise ValueError("P1.07 analysis freeze receipt is not passed and unexecuted")
    if receipt.get("protocol_file_sha256") != sha256(ANALYSIS_PROTOCOL):
        raise ValueError("P1.07 receipt does not bind analysis protocol bytes")
    unhashed = dict(protocol)
    content_digest = unhashed.pop("protocol_content_sha256", None)
    if content_digest != canonical_sha256(unhashed) or content_digest != receipt.get("protocol_content_sha256"):
        raise ValueError("P1.07 canonical protocol content changed")
    expected = {
        "p1_protocol_sha256": P1_PROTOCOL,
        "p1_units_sha256": P1_UNITS,
        "matrix_runner_sha256": Path(matrix_runner.__file__),
        "baseline_protocol_sha256": baseline_runner.BASELINE_PROTOCOL,
        "baseline_runner_sha256": Path(baseline_runner.__file__),
        "intervention_protocol_sha256": intervention_runner.INTERVENTION_PROTOCOL,
        "intervention_runner_sha256": Path(intervention_runner.__file__),
        "analysis_runner_sha256": Path(__file__),
        "freeze_script_sha256": FREEZE_SCRIPT,
    }
    bindings = protocol.get("bindings", {})
    for key, path in expected.items():
        if bindings.get(key) != sha256(path):
            raise ValueError(f"Frozen P1.07 binding changed: {key}")
    if protocol.get("bootstrap", {}).get("repetitions") != 10_000:
        raise ValueError("P1.07 bootstrap count changed")
    if require_dependencies:
        matrix = matrix_runner.reconcile(MATRIX_OUTPUT)
        baselines = baseline_runner.reconcile(BASELINE_OUTPUT)
        interventions = intervention_runner.reconcile(INTERVENTION_OUTPUT)
        if matrix.get("completed_final_slots") != 125:
            raise ValueError("P1.07 requires 125 completed learned slots")
        if baselines.get("completed_outer_evaluations") != 20:
            raise ValueError("P1.07 requires all 20 baseline outer evaluations")
        if interventions.get("completed_intervention_evaluations") != 750:
            raise ValueError("P1.07 requires all 750 intervention evaluations")
    return protocol


def _identity(row: dict[str, Any]) -> tuple[Any, ...]:
    return (
        row["group"],
        row.get("seed"),
        row["specimen"],
        row["field"],
        row["cutoff"],
        row["target_time"],
    )


def paired_parent_effects(candidate: Sequence[dict[str, Any]], comparator: Sequence[dict[str, Any]]) -> dict[str, Any]:
    left = {_identity(row): row for row in candidate if row["eligible"]}
    right = {_identity(row): row for row in comparator if row["eligible"]}
    if (
        set(left) != set(right)
        or len(left) != len([row for row in candidate if row["eligible"]])
        or len(right) != len([row for row in comparator if row["eligible"]])
    ):
        raise ValueError("Paired P1 rows do not have unique identical eligible identities")
    by_parent: dict[str, list[float]] = defaultdict(list)
    incomplete = []
    for identity in sorted(left):
        candidate_row = left[identity]
        comparator_row = right[identity]
        if candidate_row["target"] != comparator_row["target"]:
            raise ValueError("Paired P1 rows changed the target")
        if candidate_row["failure"] or comparator_row["failure"]:
            incomplete.append(identity)
            continue
        difference = abs(float(candidate_row["prediction"]) - float(candidate_row["target"])) - abs(
            float(comparator_row["prediction"]) - float(comparator_row["target"])
        )
        by_parent[str(candidate_row["group"])].append(difference)
    effects = {parent: float(np.mean(values)) for parent, values in by_parent.items()}
    return {
        "parent_effects": effects,
        "eligible_pairs": len(left),
        "scored_pairs": sum(len(values) for values in by_parent.values()),
        "incomplete_pairs": len(incomplete),
        "complete": not incomplete and len(effects) == 31,
    }


def bootstrap_interval(values: Sequence[float], *, repetitions: int, seed: int) -> dict[str, Any]:
    array = np.asarray(values, dtype=float)
    if len(array) < 2 or repetitions < 100 or not np.isfinite(array).all():
        raise ValueError("Parent bootstrap requires at least two finite parents and 100 repetitions")
    rng = np.random.default_rng(seed)
    draws = rng.choice(array, size=(repetitions, len(array)), replace=True).mean(axis=1)
    low, high = np.quantile(draws, [0.025, 0.975])
    return {
        "estimate": float(array.mean()),
        "interval_95": [float(low), float(high)],
        "parents": len(array),
        "repetitions": repetitions,
        "seed": seed,
    }


def summarize_paired_effect(paired: dict[str, Any], *, repetitions: int, seed: int) -> dict[str, Any]:
    effects = paired["parent_effects"]
    result = dict(paired)
    result.pop("parent_effects")
    if len(effects) >= 2:
        result.update(bootstrap_interval(list(effects.values()), repetitions=repetitions, seed=seed))
    else:
        result.update(estimate=None, interval_95=None, parents=len(effects))
    result["parent_effects"] = effects
    result["parents_harmed"] = sum(value > 0 for value in effects.values())
    result["worst_parent_effect"] = max(effects.values()) if effects else None
    return result


def parent_metric(rows: Sequence[dict[str, Any]], metric: Callable[[dict[str, Any]], float]) -> dict[str, float]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        if row["eligible"] and not row["failure"]:
            value = float(metric(row))
            if math.isfinite(value):
                grouped[str(row["group"])].append(value)
    return {parent: float(np.mean(values)) for parent, values in grouped.items()}


def absolute_summary(rows: Sequence[dict[str, Any]], *, repetitions: int, seed: int) -> dict[str, Any]:
    values = parent_metric(rows, lambda row: abs(float(row["prediction"]) - float(row["target"])))
    eligible = [row for row in rows if row["eligible"]]
    failures = sum(row["failure"] for row in eligible)
    result = bootstrap_interval(list(values.values()), repetitions=repetitions, seed=seed)
    result.update(
        eligible_labels=len(eligible),
        failed_labels=failures,
        all_case_complete=failures == 0 and len(values) == 31,
        parent_mae=values,
    )
    return result


def approximate_crps(
    distribution: HurdleLogNormalMixture,
    truth: np.ndarray,
    *,
    quantile_midpoints: int,
) -> np.ndarray:
    truth = np.asarray(truth, dtype=float)
    if truth.shape != distribution.mu.shape[:-1] or quantile_midpoints < 100:
        raise ValueError("CRPS approximation shape or quantile grid is invalid")
    score = np.zeros_like(truth)
    for index in range(quantile_midpoints):
        quantile_level = (index + 0.5) / quantile_midpoints
        quantile = distribution.quantile(quantile_level)
        residual = truth - quantile
        score += 2.0 * residual * (quantile_level - (residual < 0)) / quantile_midpoints
    return score


def attach_crps(rows: list[dict[str, Any]], distribution_path: Path, *, quantile_midpoints: int) -> None:
    with np.load(distribution_path, allow_pickle=False) as arrays:
        failure = arrays["failure"].astype(bool)
        valid = ~failure
        zero_probability = expit(arrays["zero_logit"][valid])
        distribution = HurdleLogNormalMixture(
            arrays["mu"][valid],
            arrays["sigma"][valid],
            arrays["weights"][valid],
            zero_probability,
            scale=1.0,
        )
    horizons = distribution.mu.shape[1]
    if len(rows) != len(failure) * horizons:
        raise ValueError("P1 distribution rows do not align with retained tensors")
    truth = np.asarray(
        [
            [float(rows[parent * horizons + horizon]["target"] or 0.0) for horizon in range(horizons)]
            for parent in np.flatnonzero(valid)
        ]
    )
    scores = approximate_crps(distribution, truth, quantile_midpoints=quantile_midpoints)
    for valid_index, parent in enumerate(np.flatnonzero(valid)):
        for horizon in range(horizons):
            row = rows[parent * horizons + horizon]
            row["crps"] = float(scores[valid_index, horizon]) if row["eligible"] else None


def _bound_artifact(value: object, parent: Path, label: str) -> Path:
    if not isinstance(value, str) or not value or Path(value).is_absolute():
        raise ValueError(f"Invalid {label} path")
    path = (ROOT / value).resolve()
    try:
        path.relative_to(parent.resolve())
    except ValueError as error:
        raise ValueError(f"{label} path escapes its frozen output") from error
    if not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")
    return path


def collect_learned_clean(protocol: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    quantiles = int(protocol["secondary"]["crps_quantile_midpoints"])
    for slot in read_json(P1_PROTOCOL)["slots"]:
        parent = MATRIX_OUTPUT / "slots" / slot["slot_id"] / "final_refit/attempt-001"
        receipt = read_json(parent / "receipt.json")
        predictions = _bound_artifact(receipt["predictions"], parent, "P1 clean predictions")
        distribution = _bound_artifact(receipt["distribution"], parent, "P1 clean distribution")
        if (
            sha256(predictions) != receipt["predictions_sha256"]
            or sha256(distribution) != receipt["distribution_sha256"]
        ):
            raise ValueError("P1 clean analysis artifact digest changed")
        slot_rows = read_json(predictions)
        attach_crps(slot_rows, distribution, quantile_midpoints=quantiles)
        for row in slot_rows:
            row.update(
                arm=slot["arm"],
                seed=slot["seed"],
                outer_fold=slot["outer_fold"],
                condition="clean",
            )
        rows.extend(slot_rows)
    return rows


def collect_baselines() -> list[dict[str, Any]]:
    rows = []
    for outer_fold in range(5):
        parent = BASELINE_OUTPUT / f"outer-{outer_fold}"
        receipt = read_json(parent / "receipt.json")
        predictions = _bound_artifact(receipt["predictions"], parent, "P1 baseline predictions")
        if sha256(predictions) != receipt["predictions_sha256"]:
            raise ValueError("P1 baseline analysis artifact digest changed")
        for row in read_json(predictions)["rows"]:
            row.update(arm=row.pop("method"), seed=None, outer_fold=outer_fold, condition="clean")
            rows.append(row)
    return rows


def collect_interventions() -> list[dict[str, Any]]:
    rows = []
    for slot in read_json(P1_PROTOCOL)["slots"]:
        parent = INTERVENTION_OUTPUT / "slots" / slot["slot_id"]
        receipt = read_json(parent / "receipt.json")
        for condition, artifact in receipt["artifacts"].items():
            predictions = _bound_artifact(artifact["predictions"], parent, f"P1 {condition} predictions")
            if sha256(predictions) != artifact["predictions_sha256"]:
                raise ValueError(f"P1 {condition} analysis artifact digest changed")
            for row in read_json(predictions):
                row.update(
                    arm=slot["arm"],
                    seed=slot["seed"],
                    outer_fold=slot["outer_fold"],
                    condition=condition,
                )
                rows.append(row)
    return rows


def classify_decision(primary: dict[str, Any], interventions: dict[str, dict[str, Any]]) -> str:
    if not primary["complete"]:
        return "retain_numerical_incomplete"
    interval = primary["interval_95"]
    if interval is None:
        return "retain_numerical_incomplete"
    if interval[0] > 0:
        return "retain_numerical_harm"
    if interval[1] >= 0:
        return "retain_numerical_inconclusive"
    required = [interventions.get(name) for name in ("missing_image", "image_shuffled")]
    if any(item is None or not item["complete"] for item in required):
        return "retain_numerical_incomplete_intervention_gate"
    if any(item["interval_95"] is None or item["interval_95"][0] <= 0 for item in required):
        return "retain_numerical_image_utility_falsified"
    return "development_signal_no_promotion_margin"


def run_analysis(protocol: dict[str, Any], output: Path) -> dict[str, Any]:
    if output.exists():
        raise FileExistsError("P1.07 analysis output exists; never overwrite it")
    output.mkdir(parents=True)
    try:
        learned = collect_learned_clean(protocol)
        baselines = collect_baselines()
        interventions = collect_interventions()
        bootstrap = protocol["bootstrap"]
        repetitions = int(bootstrap["repetitions"])
        base_seed = int(bootstrap["seed"])
        candidate_name = protocol["primary"]["candidate"]
        comparator_name = protocol["primary"]["comparator"]
        candidate = [row for row in learned if row["arm"] == candidate_name]
        comparator = [row for row in learned if row["arm"] == comparator_name]
        primary = summarize_paired_effect(
            paired_parent_effects(candidate, comparator),
            repetitions=repetitions,
            seed=base_seed,
        )

        arms = read_json(P1_PROTOCOL)["arms"]
        absolute = {
            arm: absolute_summary(
                [row for row in learned if row["arm"] == arm],
                repetitions=repetitions,
                seed=base_seed + index + 1,
            )
            for index, arm in enumerate(arms)
        }
        for index, method in enumerate(baseline_runner.read_json(baseline_runner.BASELINE_PROTOCOL)["baselines"]):
            absolute[method] = absolute_summary(
                [row for row in baselines if row["arm"] == method],
                repetitions=repetitions,
                seed=base_seed + 100 + index,
            )

        intervention_effects: dict[str, dict[str, Any]] = {}
        for arm_index, arm in enumerate(arms):
            clean = [row for row in learned if row["arm"] == arm]
            intervention_effects[arm] = {}
            for condition_index, condition in enumerate(
                intervention_runner.read_json(intervention_runner.INTERVENTION_PROTOCOL)["interventions"]
            ):
                changed = [row for row in interventions if row["arm"] == arm and row["condition"] == condition]
                intervention_effects[arm][condition] = summarize_paired_effect(
                    paired_parent_effects(changed, clean),
                    repetitions=repetitions,
                    seed=base_seed + 1000 + arm_index * 10 + condition_index,
                )

        learned_secondary = {}
        for arm in arms:
            rows = [row for row in learned if row["arm"] == arm]
            metrics = {}
            for name, function in {
                "nll": lambda row: float(row["nll"]),
                "crps": lambda row: float(row["crps"]),
                "coverage90": lambda row: float(row["low"] <= row["target"] <= row["high"]),
                "interval_width": lambda row: float(row["high"] - row["low"]),
            }.items():
                values = parent_metric(rows, function)
                metrics[name] = (
                    bootstrap_interval(
                        list(values.values()), repetitions=repetitions, seed=base_seed + len(metrics) + 2000
                    )
                    if len(values) >= 2
                    else None
                )
            metrics["horizon_mae"] = {
                str(horizon): float(
                    np.mean(
                        list(
                            parent_metric(
                                [row for row in rows if row["target_time"] == horizon],
                                lambda row: abs(float(row["prediction"]) - float(row["target"])),
                            ).values()
                        )
                    )
                )
                for horizon in sorted({row["target_time"] for row in rows if row["eligible"]})
            }
            learned_secondary[arm] = metrics

        unit_payload = read_json(P1_UNITS)
        strata = {f"{unit['cell_line']}|{unit['treatment']}": unit["laboratory_id"] for unit in unit_payload["units"]}
        primary_by_stratum: dict[str, list[float]] = defaultdict(list)
        for parent, effect in primary["parent_effects"].items():
            raw_parent = parent.split("::", 1)[-1]
            unit = next(item for item in unit_payload["units"] if item["biological_parent_id"] == raw_parent)
            primary_by_stratum[f"{unit['cell_line']}|{unit['treatment']}"].append(effect)
        stratum_summary = {
            name: {"mean_effect": float(np.mean(values)), "parents": len(values), "laboratory": strata[name]}
            for name, values in primary_by_stratum.items()
        }

        decision = classify_decision(primary, intervention_effects[candidate_name])
        result = {
            "schema_version": 1,
            "task": "P1.07",
            "status": "passed",
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "analysis_protocol_sha256": sha256(ANALYSIS_PROTOCOL),
            "runner_sha256": sha256(Path(__file__)),
            "primary": primary,
            "absolute_performance": absolute,
            "learned_secondary": learned_secondary,
            "intervention_effects": intervention_effects,
            "primary_by_cell_line_treatment": stratum_summary,
            "laboratory_contrast": "unavailable_single_source_laboratory",
            "decision": decision,
            "default_after_analysis": "bounded_numerical",
            "practical_margin": None,
            "promotion_allowed": False,
            "claim_boundary": protocol["claim_boundary"],
        }
        result_path = output / "p1_effect_analysis.json"
        write_json(result_path, result)
        receipt = {
            "schema_version": 1,
            "task": "P1.07",
            "status": "passed",
            "analysis_protocol_sha256": sha256(ANALYSIS_PROTOCOL),
            "runner_sha256": sha256(Path(__file__)),
            "result": str(result_path.relative_to(ROOT)),
            "result_sha256": sha256(result_path),
            "decision": decision,
            "promotion_allowed": False,
        }
        write_json(output / "receipt.json", receipt)
        return receipt
    except Exception as error:
        write_json(
            output / "failure.json",
            {
                "schema_version": 1,
                "task": "P1.07",
                "status": "failed_attempt_retained",
                "error_type": type(error).__name__,
                "error": str(error),
            },
        )
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    try:
        output.relative_to(ROOT)
    except ValueError as error:
        raise SystemExit("P1.07 output must remain under the repository root") from error
    if args.verify_only:
        protocol = verify_protocol(require_dependencies=False)
        print(
            json.dumps(
                {
                    "status": "frozen_waiting_for_p1_05_and_p1_06",
                    "protocol_sha256": sha256(ANALYSIS_PROTOCOL),
                    "runner_sha256": sha256(Path(__file__)),
                    "primary": protocol["primary"],
                    "analysis_started": False,
                },
                indent=2,
            )
        )
        return
    protocol = verify_protocol(require_dependencies=True)
    print(json.dumps(run_analysis(protocol, output), indent=2))


if __name__ == "__main__":
    main()
