"""Hash-bound, once-only evaluation of already-issued confirmation predictions.

Labels are opened only after the atomic consumption marker is persisted. This
is an application-level guard, not an access-control boundary against the file
owner. A separate custodian must keep outcomes inaccessible during training.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

from .biological import read_units, validate_units
from .external_data import sha256_file
from .confirmation_guard import claim_consumption


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def freeze_protocol(path, specification, artifacts):
    """Require a real admitted cohort and power plan before confirmation lock."""
    path = Path(path)
    if path.exists():raise FileExistsError("Protocol is immutable")
    required = {"cohort_id", "manifest_path", "outcome_sha256", "primary_model", "comparator",
                "case_ids", "independent_units_required", "practical_margin", "custodian_attestation",
                "endpoint", "exclusions", "seeds", "analysis", "training_groups", "predictions_path", "case_parents"}
    if required-set(specification):raise ValueError(f"Missing protocol keys: {sorted(required-set(specification))}")
    if not specification["custodian_attestation"]:raise ValueError("Outcome separation attestation required")
    units = read_units(specification["manifest_path"])
    audit = validate_units(units, purpose="confirmation")
    if audit["errors"]:raise ValueError("Confirmation cohort has not passed biological admission")
    if {u.role for u in units} != {"confirmation"}:raise ValueError("All cohort records must be confirmation-only")
    if any(u.outcome is not None for u in units):raise ValueError("Public prefix manifest must not contain outcomes")
    parents = {u.parent_key for u in units}
    if parents & set(specification["training_groups"]):raise ValueError("Training/confirmation parent overlap")
    if len(parents) < max(2, specification["independent_units_required"]):raise ValueError("Insufficient independent units")
    if specification["practical_margin"] <= 0:raise ValueError("A prespecified practical margin is required")
    if len(set(specification["case_ids"])) != len(specification["case_ids"]) or not specification["case_ids"]:
        raise ValueError("Unique nonempty case ids required")
    if set(specification["case_parents"]) != set(specification["case_ids"]) or set(specification["case_parents"].values()) != parents:
        raise ValueError("Freeze a complete case-to-biological-parent mapping")
    if len(specification["outcome_sha256"]) != 64:raise ValueError("Custodian outcome digest required")
    bound = {str(Path(p).resolve()): sha256_file(Path(p)) for p in artifacts}
    for required_path in (specification["manifest_path"], specification["predictions_path"]):
        bound[str(Path(required_path).resolve())] = sha256_file(Path(required_path))
    if not any(p.endswith(".py") for p in bound) or not any(p.endswith(".pt") for p in bound) or not any(p.endswith((".yaml", ".yml")) for p in bound):
        raise ValueError("Bind source, configuration and model checkpoint artifacts")
    payload = {"schema_version": 1, "specification": specification, "artifacts": bound}
    digest = canonical_hash(payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:json.dump({**payload, "protocol_sha256": digest}, stream, indent=2, allow_nan=False)
    return digest


def evaluate_once(protocol_path, expected_hash, outcome_path, output_directory, *, repetitions=10000):
    protocol_path, output_directory = Path(protocol_path), Path(output_directory)
    protocol = json.loads(protocol_path.read_text())
    claimed = protocol.pop("protocol_sha256")
    if expected_hash != claimed or canonical_hash(protocol) != claimed:raise ValueError("Frozen protocol hash mismatch")
    for path, digest in protocol["artifacts"].items():
        if sha256_file(Path(path)) != digest:raise ValueError(f"Frozen artifact changed: {path}")
    spec = protocol["specification"]
    predictions = json.loads(Path(spec["predictions_path"]).read_text())
    def key(row):
        return row["case_id"], row["model"]
    expected = {(case, model) for case in spec["case_ids"] for model in (spec["primary_model"], spec["comparator"])}
    if {key(r) for r in predictions} != expected or len(predictions) != len(expected):
        raise ValueError("Issued predictions must retain every eligible case/model exactly once")
    for row in predictions:
        if not row.get("failure", False) and not math.isfinite(row["prediction"]):raise ValueError("Invalid issued prediction")
    # One marker per cohort, independent of output directory and protocol/model.
    # Preserve failed attempts too: relaunching after labels were read is post-hoc.
    legacy_marker = protocol_path.parent / ("consumed_"+hashlib.sha256(spec["cohort_id"].encode()).hexdigest()+".json")
    if legacy_marker.exists():raise FileExistsError("Historical confirmation marker already exists")
    claim_consumption(spec["cohort_id"], spec["outcome_sha256"], claimed)
    output_directory.mkdir(parents=True, exist_ok=False)
    try:
        if sha256_file(Path(outcome_path)) != spec["outcome_sha256"]:raise ValueError("Sealed outcome hash mismatch")
        outcomes = json.loads(Path(outcome_path).read_text())
        truth = {r["case_id"]: r for r in outcomes}
        if len(truth) != len(outcomes) or set(truth) != set(spec["case_ids"]):raise ValueError("Outcome case set mismatch")
        expected_parents = {u.parent_key for u in read_units(spec["manifest_path"])}
        if {r["biological_parent_id"] for r in outcomes} != expected_parents:raise ValueError("Outcome parent set mismatch")
        if any(r["biological_parent_id"] != spec["case_parents"][r["case_id"]] for r in outcomes):raise ValueError("Outcome parent assignment changed")
        rows, groups = [], {}
        for prediction in predictions:
            label = truth[prediction["case_id"]]
            record = {**prediction, "biological_parent_id": label["biological_parent_id"], "target": label["target"]}
            if not math.isfinite(record["target"]) or record["target"] < 0:raise ValueError("Invalid outcome")
            record["absolute_error"] = None if record.get("failure", False) else abs(record["prediction"]-record["target"])
            rows.append(record)
        for model in (spec["primary_model"], spec["comparator"]):
            grouped = {}
            for row in rows:
                if row["model"] == model:grouped.setdefault(row["biological_parent_id"], []).append(row["absolute_error"])
            groups[model] = {g: None if any(x is None for x in v) else float(np.mean(v)) for g,v in grouped.items()}
        failures = sum(r.get("failure", False) for r in rows)
        summary = {"protocol_sha256": claimed, "eligible_cases": len(truth), "failed_predictions": failures,
                   "independent_units": len(expected_parents), "all_case_complete": failures == 0,
                   "claim_supported": False, "group_mae": groups}
        if not failures:
            difference = np.array([groups[spec["primary_model"]][g]-groups[spec["comparator"]][g] for g in sorted(expected_parents)])
            rng = np.random.default_rng(20261126)
            interval = np.quantile(rng.choice(difference, (repetitions,len(difference)), replace=True).mean(1), [.025,.975]).tolist()
            summary.update(mean_paired_difference=float(difference.mean()), interval95=interval,
                           claim_supported=interval[1] < -spec["practical_margin"])
        (output_directory/"all_cases.json").write_text(json.dumps(rows, indent=2, allow_nan=False))
        (output_directory/"claim_table.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
        return summary
    except Exception as error:
        (output_directory/"failure.json").write_text(json.dumps({"error": str(error), "type": type(error).__name__, "outcomes_consumed": True}))
        raise
