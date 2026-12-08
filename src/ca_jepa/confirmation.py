"""Hash-bound, once-only evaluation of issued confirmation predictions.

The public prefix manifest and issued predictions are validated before outcome
consumption. Labels are opened only after the fail-closed consumption marker is
persisted. This is an application guard, not an access-control boundary: an
independent custodian must keep outcomes unavailable to the model team.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
import hashlib
import itertools
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from .biological import read_units, validate_units
from .confirmation_guard import claim_consumption
from .external_data import sha256_file


SPECIFICATION_KEYS = {
    "schema_version", "protocol_id", "cohort_id", "manifest_path", "predictions_path",
    "outcome_sha256", "primary_model", "comparator", "candidate_kind", "comparator_kind", "case_ids",
    "case_parents", "independent_units_required", "practical_margin", "custodian_attestation",
    "endpoint", "exclusions", "seeds", "analysis", "training_groups", "artifact_requirements",
}
ENDPOINT_KEYS = {"name", "task", "primary_metric", "target_length", "value_range", "iou_threshold"}
ATTESTATION_KEYS = {
    "custodian_id", "attested_at_utc", "outcomes_unavailable_to_model_team",
    "digest_issued_before_predictions_frozen",
}
ANALYSIS_KEYS = {
    "unit", "aggregation", "interval", "confidence_level", "bootstrap_repetitions",
    "bootstrap_seed", "failure_policy", "success_rule",
}
ARTIFACT_REQUIREMENT_KEYS = {"source", "configuration", "model_card", "checkpoint"}


def canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def _exact_keys(value: Any, required: set[str], context: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{context} must be an object")
    missing = required - set(value)
    extra = set(value) - required
    if missing:
        raise ValueError(f"Missing {context} keys: {sorted(missing)}")
    if extra:
        raise ValueError(f"Unknown {context} keys: {sorted(extra)}")
    return value


def _nonempty_string(value: Any, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context} must be a nonempty string")
    return value


def _finite_number(value: Any, context: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{context} must be a finite number")
    return float(value)


def _integer(value: Any, context: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{context} must be an integer >= {minimum}")
    return value


def _sha256(value: Any, context: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise ValueError(f"{context} must be a canonical lowercase SHA-256")
    if len(set(value)) == 1:
        raise ValueError(f"{context} is a placeholder digest")
    return value


def _unique_strings(value: Any, context: str, *, allow_empty: bool = False) -> list[str]:
    if not isinstance(value, list) or (not value and not allow_empty):
        qualifier = "possibly empty" if allow_empty else "nonempty"
        raise ValueError(f"{context} must be a {qualifier} array")
    result = [_nonempty_string(item, f"{context} item") for item in value]
    if len(set(result)) != len(result):
        raise ValueError(f"{context} must contain unique values")
    return result


def validate_specification(specification: Any) -> dict[str, Any]:
    """Validate and return a JSON-normalized confirmation specification v2."""
    try:
        normalized = json.loads(json.dumps(specification, allow_nan=False))
    except (TypeError, ValueError) as error:
        raise ValueError("Specification must be finite JSON") from error
    spec = _exact_keys(normalized, SPECIFICATION_KEYS, "specification")
    if spec["schema_version"] != 2:
        raise ValueError("Unsupported confirmation specification schema version")
    for key in ("protocol_id", "cohort_id", "manifest_path", "predictions_path", "primary_model", "comparator"):
        _nonempty_string(spec[key], key)
    if spec["primary_model"] == spec["comparator"]:
        raise ValueError("Primary model and comparator must be distinct")
    _sha256(spec["outcome_sha256"], "outcome_sha256")
    if spec["candidate_kind"] not in {"parameter_free", "fitted"}:
        raise ValueError("candidate_kind must be parameter_free or fitted")
    if spec["comparator_kind"] not in {"parameter_free", "fitted"}:
        raise ValueError("comparator_kind must be parameter_free or fitted")

    case_ids = _unique_strings(spec["case_ids"], "case_ids")
    parents = spec["case_parents"]
    if not isinstance(parents, dict) or set(parents) != set(case_ids):
        raise ValueError("case_parents must map every and only declared case id")
    for case_id, parent in parents.items():
        _nonempty_string(parent, f"case_parents[{case_id}]")
        if "::" not in parent:
            raise ValueError("Parent identities must be namespaced as laboratory::parent")
    required_units = _integer(spec["independent_units_required"], "independent_units_required", 2)
    if len(set(parents.values())) < required_units:
        raise ValueError("Declared case mapping has insufficient independent parents")
    margin = _finite_number(spec["practical_margin"], "practical_margin")
    if margin <= 0:
        raise ValueError("practical_margin must be positive")

    attestation = _exact_keys(spec["custodian_attestation"], ATTESTATION_KEYS, "custodian_attestation")
    _nonempty_string(attestation["custodian_id"], "custodian_id")
    timestamp = _nonempty_string(attestation["attested_at_utc"], "attested_at_utc")
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError("attested_at_utc must be an ISO-8601 timestamp") from error
    if parsed.tzinfo is None:
        raise ValueError("attested_at_utc must include a timezone")
    if attestation["outcomes_unavailable_to_model_team"] is not True:
        raise ValueError("Outcome separation attestation required")
    if attestation["digest_issued_before_predictions_frozen"] is not True:
        raise ValueError("Custodian must attest digest issuance before prediction freeze")

    endpoint = _exact_keys(spec["endpoint"], ENDPOINT_KEYS, "endpoint")
    _nonempty_string(endpoint["name"], "endpoint name")
    if endpoint["task"] not in {"scratch_closure", "porcine_healing"}:
        raise ValueError("Unsupported confirmation endpoint task")
    if endpoint["primary_metric"] not in {"scalar_mae", "shape_mae"}:
        raise ValueError("Unsupported primary metric")
    target_length = _integer(endpoint["target_length"], "target_length", 1)
    if endpoint["primary_metric"] == "scalar_mae" and target_length != 1:
        raise ValueError("scalar_mae requires target_length=1")
    if endpoint["primary_metric"] == "shape_mae" and target_length <= 1:
        raise ValueError("shape_mae requires a vector target")
    value_range = endpoint["value_range"]
    if not isinstance(value_range, list) or len(value_range) != 2:
        raise ValueError("value_range must contain [minimum, maximum]")
    lower = _finite_number(value_range[0], "value_range minimum")
    upper = _finite_number(value_range[1], "value_range maximum")
    if lower >= upper:
        raise ValueError("value_range minimum must be below maximum")
    threshold = _finite_number(endpoint["iou_threshold"], "iou_threshold")
    if not lower <= threshold <= upper:
        raise ValueError("iou_threshold must fall within value_range")

    _unique_strings(spec["exclusions"], "exclusions", allow_empty=True)
    seeds = spec["seeds"]
    if not isinstance(seeds, list) or not seeds:
        raise ValueError("seeds must be a nonempty array")
    for seed in seeds:
        _integer(seed, "seed", 0)
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique")

    analysis = _exact_keys(spec["analysis"], ANALYSIS_KEYS, "analysis")
    constants = {
        "unit": "biological_parent",
        "aggregation": "mean_case_metric",
        "interval": "paired_parent_bootstrap",
        "failure_policy": "claim_fails_if_any_case_missing_or_failed",
        "success_rule": "upper_interval_below_negative_margin",
    }
    for key, expected in constants.items():
        if analysis[key] != expected:
            raise ValueError(f"analysis.{key} must equal {expected}")
    confidence = _finite_number(analysis["confidence_level"], "confidence_level")
    if not 0.5 < confidence < 1:
        raise ValueError("confidence_level must be between 0.5 and 1")
    _integer(analysis["bootstrap_repetitions"], "bootstrap_repetitions", 1000)
    _integer(analysis["bootstrap_seed"], "bootstrap_seed", 0)

    training_groups = _unique_strings(spec["training_groups"], "training_groups", allow_empty=True)
    overlap = set(training_groups) & set(parents.values())
    if overlap:
        raise ValueError(f"Training/confirmation parent overlap: {sorted(overlap)}")
    requirements = _exact_keys(spec["artifact_requirements"], ARTIFACT_REQUIREMENT_KEYS, "artifact_requirements")
    for key in ("source", "configuration", "model_card", "checkpoint"):
        if not isinstance(requirements[key], bool):
            raise ValueError(f"artifact_requirements.{key} must be boolean")
    if not all(requirements[key] for key in ("source", "configuration", "model_card")):
        raise ValueError("Source, configuration, and model card binding are mandatory")
    fitted_artifact_required = "fitted" in {spec["candidate_kind"], spec["comparator_kind"]}
    if requirements["checkpoint"] != fitted_artifact_required:
        raise ValueError("Checkpoint requirement must match fitted candidate/comparator arms")
    return spec


def _prediction_value(value: Any, specification: dict[str, Any], context: str) -> float | list[float]:
    endpoint = specification["endpoint"]
    lower, upper = endpoint["value_range"]
    if endpoint["primary_metric"] == "scalar_mae":
        scalar_result = _finite_number(value, context)
        if not lower <= scalar_result <= upper:
            raise ValueError(f"{context} is outside the frozen value range")
        return scalar_result
    if not isinstance(value, list) or len(value) != endpoint["target_length"]:
        raise ValueError(f"{context} must contain exactly {endpoint['target_length']} values")
    vector_result = [_finite_number(item, context) for item in value]
    if any(item < lower or item > upper for item in vector_result):
        raise ValueError(f"{context} is outside the frozen value range")
    return vector_result


def _validate_predictions(payload: Any, specification: dict[str, Any]) -> list[dict[str, Any]]:
    package = _exact_keys(payload, {"schema_version", "cohort_id", "models", "cases"}, "prediction package")
    if package["schema_version"] != 2:
        raise ValueError("Unsupported prediction package schema version")
    if package["cohort_id"] != specification["cohort_id"]:
        raise ValueError("Prediction cohort identity mismatch")
    expected_models = {specification["primary_model"], specification["comparator"]}
    if not isinstance(package["models"], list) or set(package["models"]) != expected_models or len(package["models"]) != 2:
        raise ValueError("Prediction model set mismatch")
    if not isinstance(package["cases"], list):
        raise ValueError("Prediction cases must be an array")
    expected = {(case_id, model) for case_id in specification["case_ids"] for model in expected_models}
    seen: set[tuple[str, str]] = set()
    rows: list[dict[str, Any]] = []
    for index, raw in enumerate(package["cases"]):
        if not isinstance(raw, dict):
            raise ValueError(f"Prediction row {index} must be an object")
        required = {"case_id", "model", "failure"}
        allowed = required | {"prediction", "failure_reason"}
        if required - set(raw) or set(raw) - allowed:
            raise ValueError(f"Prediction row {index} has missing or unknown keys")
        key = (_nonempty_string(raw["case_id"], "prediction case_id"), _nonempty_string(raw["model"], "model"))
        if key not in expected or key in seen:
            raise ValueError("Issued predictions must retain every eligible case/model exactly once")
        seen.add(key)
        if not isinstance(raw["failure"], bool):
            raise ValueError("Prediction failure flag must be boolean")
        row = dict(raw)
        if raw["failure"]:
            if "prediction" in raw:
                raise ValueError("Failed prediction rows must not contain a prediction")
            _nonempty_string(raw.get("failure_reason"), "failure_reason")
        else:
            if "prediction" not in raw:
                raise ValueError("Successful prediction rows require a prediction")
            if raw.get("failure_reason") not in (None, ""):
                raise ValueError("Successful prediction rows cannot include a failure reason")
            row["prediction"] = _prediction_value(raw["prediction"], specification, "prediction")
        rows.append(row)
    if seen != expected:
        raise ValueError("Issued predictions must retain every eligible case/model exactly once")
    return rows


def _manifest_audit(specification: dict[str, Any]) -> tuple[list[Any], dict[str, str]]:
    units = read_units(specification["manifest_path"])
    audit = validate_units(units, purpose="confirmation")
    if audit["errors"]:
        raise ValueError("Confirmation cohort has not passed biological admission")
    if {unit.role for unit in units} != {"confirmation"}:
        raise ValueError("All cohort records must be confirmation-only")
    if any(unit.outcome is not None for unit in units):
        raise ValueError("Public prefix manifest must not contain outcomes")
    if {unit.task for unit in units} != {specification["endpoint"]["task"]}:
        raise ValueError("Manifest task does not match frozen endpoint")
    by_case: dict[str, set[str]] = defaultdict(set)
    for unit in units:
        by_case[unit.acquisition_id].add(unit.parent_key)
    if set(by_case) != set(specification["case_ids"]):
        raise ValueError("Manifest acquisitions must equal the frozen case set")
    resolved: dict[str, str] = {}
    for case_id, parents in by_case.items():
        if len(parents) != 1:
            raise ValueError(f"Case {case_id} maps to multiple biological parents")
        resolved[case_id] = next(iter(parents))
    if resolved != specification["case_parents"]:
        raise ValueError("Frozen case-to-parent mapping does not match the manifest")
    parents = set(resolved.values())
    if parents & set(specification["training_groups"]):
        raise ValueError("Training/confirmation parent overlap")
    if len(parents) < specification["independent_units_required"]:
        raise ValueError("Insufficient independent units")
    return units, resolved


def _bind_artifacts(specification: dict[str, Any], artifacts: list[str | Path]) -> dict[str, str]:
    supplied = [Path(path).resolve() for path in artifacts]
    if len(set(supplied)) != len(supplied):
        raise ValueError("Artifact paths must be unique")
    for path in supplied:
        if not path.is_file():
            raise FileNotFoundError(f"Frozen artifact is not a file: {path}")
    names = [path.name.lower() for path in supplied]
    suffixes = [path.suffix.lower() for path in supplied]
    if not any(suffix == ".py" for suffix in suffixes):
        raise ValueError("Bind at least one source artifact")
    if not any(
        suffix in {".yaml", ".yml"} or (suffix == ".json" and any(token in name for token in ("spec", "config", "protocol")))
        for name, suffix in zip(names, suffixes)
    ):
        raise ValueError("Bind a configuration/specification artifact")
    if not any("model_card" in name or "modelcard" in name for name in names):
        raise ValueError("Bind the candidate model card")
    if "fitted" in {specification["candidate_kind"], specification["comparator_kind"]} and not any(
        suffix in {".pt", ".pth", ".npz"} for suffix in suffixes
    ):
        raise ValueError("Fitted candidate/comparator arms require a bound model artifact")
    automatic = [Path(specification["manifest_path"]).resolve(), Path(specification["predictions_path"]).resolve()]
    for path in automatic:
        if not path.is_file():
            raise FileNotFoundError(f"Required confirmation input is missing: {path}")
    return {str(path): sha256_file(path) for path in sorted(set(supplied + automatic), key=str)}


def preflight_confirmation(specification: Any, artifacts: list[str | Path]) -> dict[str, Any]:
    """Validate all public inputs without reading or locating sealed outcomes."""
    spec = validate_specification(specification)
    units, case_parents = _manifest_audit(spec)
    prediction_payload = json.loads(Path(spec["predictions_path"]).read_text())
    rows = _validate_predictions(prediction_payload, spec)
    bound = _bind_artifacts(spec, artifacts)
    failures = sum(row["failure"] for row in rows)
    return {
        "status": "ready_to_freeze", "schema_version": 2, "protocol_id": spec["protocol_id"],
        "cohort_id": spec["cohort_id"], "endpoint": spec["endpoint"],
        "candidate_kind": spec["candidate_kind"], "cases": len(case_parents),
        "manifest_rows": len(units), "independent_parents": len(set(case_parents.values())),
        "issued_prediction_rows": len(rows), "failed_prediction_rows": failures,
        "all_predictions_complete": failures == 0, "artifacts": bound, "outcomes_read": False,
    }


def freeze_protocol(path: str | Path, specification: Any, artifacts: list[str | Path]) -> str:
    """Preflight and immutably freeze a real admitted confirmation protocol."""
    path = Path(path)
    if path.exists():
        raise FileExistsError("Protocol is immutable")
    spec = validate_specification(specification)
    preflight = preflight_confirmation(spec, artifacts)
    payload = {
        "schema_version": 2,
        "specification": spec,
        "artifacts": preflight["artifacts"],
        "preflight": {key: value for key, value in preflight.items() if key != "artifacts"},
    }
    digest = canonical_hash(payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump({**payload, "protocol_sha256": digest}, stream, indent=2, allow_nan=False)
        stream.write("\n")
    return digest


def _load_frozen_protocol(protocol_path: Path, expected_hash: str) -> tuple[dict[str, Any], dict[str, Any]]:
    document = json.loads(protocol_path.read_text())
    _exact_keys(document, {"schema_version", "specification", "artifacts", "preflight", "protocol_sha256"}, "protocol")
    if document["schema_version"] != 2:
        raise ValueError("Unsupported frozen protocol schema version")
    claimed = _sha256(document["protocol_sha256"], "protocol_sha256")
    if expected_hash != claimed:
        raise ValueError("Frozen protocol hash mismatch")
    payload = {key: value for key, value in document.items() if key != "protocol_sha256"}
    if canonical_hash(payload) != claimed:
        raise ValueError("Frozen protocol hash mismatch")
    specification = validate_specification(document["specification"])
    if not isinstance(document["artifacts"], dict) or not document["artifacts"]:
        raise ValueError("Frozen artifact registry is empty")
    for path, digest in document["artifacts"].items():
        _sha256(digest, f"artifact digest for {path}")
        if sha256_file(Path(path)) != digest:
            raise ValueError(f"Frozen artifact changed: {path}")
    _manifest_audit(specification)
    predictions = json.loads(Path(specification["predictions_path"]).read_text())
    _validate_predictions(predictions, specification)
    return document, specification


def _validate_outcomes(payload: Any, specification: dict[str, Any]) -> dict[str, dict[str, Any]]:
    package = _exact_keys(payload, {"schema_version", "cohort_id", "endpoint", "cases"}, "outcome package")
    if package["schema_version"] != 2:
        raise ValueError("Unsupported outcome package schema version")
    if package["cohort_id"] != specification["cohort_id"]:
        raise ValueError("Outcome cohort identity mismatch")
    if package["endpoint"] != specification["endpoint"]["name"]:
        raise ValueError("Outcome endpoint mismatch")
    if not isinstance(package["cases"], list):
        raise ValueError("Outcome cases must be an array")
    truth: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(package["cases"]):
        row = _exact_keys(raw, {"case_id", "biological_parent_id", "target"}, f"outcome row {index}")
        case_id = _nonempty_string(row["case_id"], "outcome case_id")
        if case_id in truth:
            raise ValueError("Duplicate outcome case id")
        if case_id not in specification["case_parents"]:
            raise ValueError("Outcome case set mismatch")
        if row["biological_parent_id"] != specification["case_parents"][case_id]:
            raise ValueError("Outcome parent assignment changed")
        truth[case_id] = {**row, "target": _prediction_value(row["target"], specification, "target")}
    if set(truth) != set(specification["case_ids"]):
        raise ValueError("Outcome case set mismatch")
    return truth


def _paired_sign_flip(differences: np.ndarray, repetitions: int, seed: int) -> dict[str, Any]:
    observed = float(differences.mean())
    if len(differences) <= 20:
        distribution = np.array([
            float(np.mean(differences * np.array(signs)))
            for signs in itertools.product((-1.0, 1.0), repeat=len(differences))
        ])
        return {
            "method": "exact", "alternative": "candidate_less_than_comparator",
            "pvalue": float(np.mean(distribution <= observed)),
        }
    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(repetitions, len(differences)))
    count = int(np.sum((signs * differences).mean(axis=1) <= observed))
    return {
        "method": "monte_carlo", "alternative": "candidate_less_than_comparator",
        "repetitions": repetitions, "pvalue": float((count + 1) / (repetitions + 1)),
    }


def _shape_iou(prediction: list[float], target: list[float], threshold: float) -> float:
    predicted = np.asarray(prediction) >= threshold
    observed = np.asarray(target) >= threshold
    union = int(np.logical_or(predicted, observed).sum())
    return 1.0 if union == 0 else float(np.logical_and(predicted, observed).sum() / union)


def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def evaluate_once(
    protocol_path: str | Path,
    expected_hash: str,
    outcome_path: str | Path,
    output_directory: str | Path,
    *,
    repetitions: int | None = None,
) -> dict[str, Any]:
    """Consume sealed outcomes once and apply the frozen parent-level analysis."""
    protocol_path = Path(protocol_path)
    outcome_path = Path(outcome_path)
    output_directory = Path(output_directory)
    if output_directory.exists():
        raise FileExistsError("Confirmation output path must be new")
    protocol, spec = _load_frozen_protocol(protocol_path, expected_hash)
    analysis = spec["analysis"]
    if repetitions is not None and repetitions != analysis["bootstrap_repetitions"]:
        raise ValueError("Bootstrap repetitions are frozen in the protocol")
    prediction_package = json.loads(Path(spec["predictions_path"]).read_text())
    predictions = _validate_predictions(prediction_package, spec)
    legacy_marker = protocol_path.parent / (
        "consumed_" + hashlib.sha256(spec["cohort_id"].encode()).hexdigest() + ".json"
    )
    if legacy_marker.exists():
        raise FileExistsError("Historical confirmation marker already exists")

    claim_consumption(spec["cohort_id"], spec["outcome_sha256"], protocol["protocol_sha256"])
    output_directory.mkdir(parents=True, exist_ok=False)
    try:
        if sha256_file(outcome_path) != spec["outcome_sha256"]:
            raise ValueError("Sealed outcome hash mismatch")
        outcomes = _validate_outcomes(json.loads(outcome_path.read_text()), spec)
        rows: list[dict[str, Any]] = []
        metric_by_parent: dict[str, dict[str, list[float | None]]] = {
            spec["primary_model"]: defaultdict(list), spec["comparator"]: defaultdict(list),
        }
        iou_by_parent: dict[str, dict[str, list[float | None]]] = {
            spec["primary_model"]: defaultdict(list), spec["comparator"]: defaultdict(list),
        }
        shape_endpoint = spec["endpoint"]["primary_metric"] == "shape_mae"
        for prediction in predictions:
            outcome = outcomes[prediction["case_id"]]
            parent = outcome["biological_parent_id"]
            record = {**prediction, "biological_parent_id": parent, "target": outcome["target"]}
            if prediction["failure"]:
                metric = None
                iou = None
            elif shape_endpoint:
                metric = float(np.mean(
                    np.abs(np.asarray(prediction["prediction"]) - np.asarray(outcome["target"]))
                ))
                iou = _shape_iou(
                    prediction["prediction"], outcome["target"], spec["endpoint"]["iou_threshold"]
                )
            else:
                metric = abs(float(prediction["prediction"]) - float(outcome["target"]))
                iou = None
            record["primary_metric_value"] = metric
            if shape_endpoint:
                record["secondary_iou"] = iou
            rows.append(record)
            metric_by_parent[prediction["model"]][parent].append(metric)
            iou_by_parent[prediction["model"]][parent].append(iou)

        parent_metrics: dict[str, dict[str, float | None]] = {}
        parent_ious: dict[str, dict[str, float | None]] = {}
        for model in (spec["primary_model"], spec["comparator"]):
            parent_metrics[model] = {
                parent: None
                if any(value is None for value in values)
                else float(np.mean([value for value in values if value is not None]))
                for parent, values in sorted(metric_by_parent[model].items())
            }
            if shape_endpoint:
                parent_ious[model] = {
                    parent: None
                    if any(value is None for value in values)
                    else float(np.mean([value for value in values if value is not None]))
                    for parent, values in sorted(iou_by_parent[model].items())
                }

        parents = sorted(set(spec["case_parents"].values()))
        failures = sum(row["failure"] for row in rows)
        summary: dict[str, Any] = {
            "schema_version": 2,
            "status": "failed_completeness" if failures else "pending_classification",
            "protocol_sha256": protocol["protocol_sha256"],
            "cohort_id": spec["cohort_id"],
            "endpoint": spec["endpoint"],
            "primary_model": spec["primary_model"],
            "comparator": spec["comparator"],
            "eligible_cases": len(outcomes),
            "independent_units": len(parents),
            "failed_predictions": failures,
            "all_case_complete": failures == 0,
            "practical_margin": spec["practical_margin"],
            "success_rule": analysis["success_rule"],
            "claim_supported": False,
            "parent_primary_metric": parent_metrics,
        }
        if shape_endpoint:
            summary["parent_secondary_iou"] = parent_ious
        if not failures:
            candidate = np.array([parent_metrics[spec["primary_model"]][parent] for parent in parents], dtype=float)
            comparator = np.array([parent_metrics[spec["comparator"]][parent] for parent in parents], dtype=float)
            differences = candidate - comparator
            rng = np.random.default_rng(analysis["bootstrap_seed"])
            samples = rng.choice(
                differences, (analysis["bootstrap_repetitions"], len(differences)), replace=True
            ).mean(axis=1)
            tail = (1.0 - analysis["confidence_level"]) / 2.0
            interval = np.quantile(samples, [tail, 1.0 - tail]).tolist()
            supported = bool(interval[1] < -spec["practical_margin"])
            mean_difference = float(differences.mean())
            status = "supported" if supported else ("negative" if mean_difference >= 0 else "inconclusive")
            summary.update(
                status=status,
                candidate_parent_mean=float(candidate.mean()),
                comparator_parent_mean=float(comparator.mean()),
                mean_paired_difference=mean_difference,
                interval=interval,
                confidence_level=analysis["confidence_level"],
                paired_sign_flip=_paired_sign_flip(
                    differences, analysis["bootstrap_repetitions"], analysis["bootstrap_seed"]
                ),
                parents_improved=int(np.sum(differences < 0)),
                parents_harmed=int(np.sum(differences > 0)),
                parents_tied=int(np.sum(differences == 0)),
                claim_supported=supported,
            )
            if shape_endpoint:
                candidate_iou = np.array([
                    parent_ious[spec["primary_model"]][parent] for parent in parents
                ], dtype=float)
                comparator_iou = np.array([
                    parent_ious[spec["comparator"]][parent] for parent in parents
                ], dtype=float)
                summary["secondary_iou"] = {
                    "candidate_parent_mean": float(candidate_iou.mean()),
                    "comparator_parent_mean": float(comparator_iou.mean()),
                    "candidate_minus_comparator": float((candidate_iou - comparator_iou).mean()),
                    "promotional": False,
                }

        _write_json(output_directory / "all_cases.json", rows)
        _write_json(
            output_directory / "parent_metrics.json",
            {"primary_metric": parent_metrics, "secondary_iou": parent_ious if shape_endpoint else None},
        )
        _write_json(output_directory / "claim_table.json", summary)
        receipt = {
            "status": "one_shot_confirmation_evaluated",
            "protocol_sha256": protocol["protocol_sha256"],
            "outcome_sha256": spec["outcome_sha256"],
            "artifacts": {
                name: sha256_file(output_directory / name)
                for name in ("all_cases.json", "parent_metrics.json", "claim_table.json")
            },
        }
        _write_json(output_directory / "receipt.json", receipt)
        return summary
    except Exception as error:
        _write_json(
            output_directory / "failure.json",
            {"error": str(error), "type": type(error).__name__, "outcomes_consumed": True},
        )
        raise
