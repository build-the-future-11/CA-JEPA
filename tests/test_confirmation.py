from dataclasses import replace
import hashlib
import json

import pytest

from ca_jepa import confirmation_guard
from ca_jepa.biological import write_units
from ca_jepa.confirmation import evaluate_once, freeze_protocol, preflight_confirmation, validate_specification
from test_biological import unit


@pytest.fixture(autouse=True)
def isolated_confirmation_registry(tmp_path, monkeypatch):
    monkeypatch.setattr(confirmation_guard, "CONSUMPTION_DIR", tmp_path / "consumption_registry")


def _write_json(path, value):
    path.write_text(json.dumps(value, allow_nan=False))


def confirmation_fixture(tmp_path, *, shape=False, cases_per_parent=1, failed=False):
    tmp_path.mkdir(parents=True, exist_ok=True)
    parent_count = 3
    units = []
    case_ids = []
    case_parents = {}
    for parent_index in range(parent_count):
        for case_index in range(cases_per_parent):
            index = parent_index * cases_per_parent + case_index
            case_id = f"case-{index}"
            record = replace(
                unit(index, role="confirmation"),
                acquisition_id=case_id,
                biological_parent_id=f"parent-{parent_index}",
                frame_id=str(index),
            )
            units.append(record)
            case_ids.append(case_id)
            case_parents[case_id] = record.parent_key
    manifest = tmp_path / "manifest.json"
    write_units(manifest, units)

    source = tmp_path / "candidate.py"
    source.write_text("# frozen source\n")
    configuration = tmp_path / "FALLBACK_SPEC.json"
    _write_json(configuration, {"candidate": "fixture"})
    model_card = tmp_path / "MODEL_CARD.json"
    _write_json(model_card, {"status": "synthetic fixture"})

    models = ["image", "numeric"]
    prediction_rows = []
    outcome_rows = []
    target = [1.0, 1.0, 0.0, 0.0] if shape else 0.2
    for index, case_id in enumerate(case_ids):
        outcome_rows.append({
            "case_id": case_id,
            "biological_parent_id": case_parents[case_id],
            "target": target,
        })
        for model in models:
            is_failure = failed and index == 0 and model == "image"
            row = {"case_id": case_id, "model": model, "failure": is_failure}
            if is_failure:
                row["failure_reason"] = "synthetic failure"
            else:
                row["prediction"] = target if model == "image" else ([0.0] * 4 if shape else 0.4)
            prediction_rows.append(row)
    predictions = tmp_path / "predictions.json"
    _write_json(predictions, {
        "schema_version": 2,
        "cohort_id": "synthetic-cohort",
        "models": models,
        "cases": prediction_rows,
    })
    outcomes = tmp_path / "sealed.json"
    _write_json(outcomes, {
        "schema_version": 2,
        "cohort_id": "synthetic-cohort",
        "endpoint": "fixture-shape" if shape else "fixture-scalar",
        "cases": outcome_rows,
    })
    spec = {
        "schema_version": 2,
        "protocol_id": "synthetic-protocol",
        "cohort_id": "synthetic-cohort",
        "manifest_path": str(manifest),
        "predictions_path": str(predictions),
        "outcome_sha256": hashlib.sha256(outcomes.read_bytes()).hexdigest(),
        "primary_model": "image",
        "comparator": "numeric",
        "candidate_kind": "parameter_free",
        "comparator_kind": "parameter_free",
        "case_ids": case_ids,
        "case_parents": case_parents,
        "independent_units_required": parent_count,
        "practical_margin": 0.01,
        "custodian_attestation": {
            "custodian_id": "synthetic-test-custodian",
            "attested_at_utc": "2026-11-29T00:00:00Z",
            "outcomes_unavailable_to_model_team": True,
            "digest_issued_before_predictions_frozen": True,
        },
        "endpoint": {
            "name": "fixture-shape" if shape else "fixture-scalar",
            "task": "scratch_closure",
            "primary_metric": "shape_mae" if shape else "scalar_mae",
            "target_length": 4 if shape else 1,
            "value_range": [0.0, 1.0],
            "iou_threshold": 0.5,
        },
        "exclusions": [],
        "seeds": [20261129],
        "analysis": {
            "unit": "biological_parent",
            "aggregation": "mean_case_metric",
            "interval": "paired_parent_bootstrap",
            "confidence_level": 0.95,
            "bootstrap_repetitions": 1000,
            "bootstrap_seed": 20261129,
            "failure_policy": "claim_fails_if_any_case_missing_or_failed",
            "success_rule": "upper_interval_below_negative_margin",
        },
        "training_groups": [],
        "artifact_requirements": {
            "source": True,
            "configuration": True,
            "model_card": True,
            "checkpoint": False,
        },
    }
    artifacts = [source, configuration, model_card]
    protocol = tmp_path / "protocol.json"
    digest = freeze_protocol(protocol, spec, artifacts)
    return {
        "protocol": protocol,
        "digest": digest,
        "outcomes": outcomes,
        "source": source,
        "configuration": configuration,
        "model_card": model_card,
        "manifest": manifest,
        "predictions": predictions,
        "spec": spec,
        "artifacts": artifacts,
    }


def test_scalar_once_only_and_automatic_claim(tmp_path):
    fixture = confirmation_fixture(tmp_path)
    result = evaluate_once(fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "result")
    assert result["claim_supported"]
    assert result["eligible_cases"] == 3
    assert result["status"] == "supported"
    with pytest.raises(FileExistsError):
        evaluate_once(fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "another")


def test_shape_endpoint_aggregates_cases_within_parent(tmp_path):
    fixture = confirmation_fixture(tmp_path, shape=True, cases_per_parent=2)
    result = evaluate_once(fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "result")
    assert result["claim_supported"]
    assert result["independent_units"] == 3
    assert result["eligible_cases"] == 6
    assert result["candidate_parent_mean"] == 0.0
    assert result["comparator_parent_mean"] == 0.5
    assert result["secondary_iou"]["candidate_parent_mean"] == 1.0
    assert result["secondary_iou"]["promotional"] is False


def test_failed_prediction_blocks_claim_but_is_reported(tmp_path):
    fixture = confirmation_fixture(tmp_path, shape=True, failed=True)
    result = evaluate_once(fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "result")
    assert result["status"] == "failed_completeness"
    assert not result["claim_supported"]
    assert result["failed_predictions"] == 1
    assert (tmp_path / "result/all_cases.json").is_file()


def test_preflight_never_reads_or_requires_outcome_file(tmp_path):
    fixture = confirmation_fixture(tmp_path)
    fixture["outcomes"].unlink()
    report = preflight_confirmation(fixture["spec"], fixture["artifacts"])
    assert report["status"] == "ready_to_freeze"
    assert report["outcomes_read"] is False


def test_changed_code_rejected_before_outcomes_consumed(tmp_path):
    fixture = confirmation_fixture(tmp_path)
    fixture["source"].write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        evaluate_once(fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "result")
    assert not (tmp_path / "consumption_registry").exists()


def test_corrupt_outcomes_consume_attempt_and_preserve_failure(tmp_path):
    fixture = confirmation_fixture(tmp_path)
    fixture["outcomes"].write_text("corrupted")
    with pytest.raises(ValueError, match="outcome hash"):
        evaluate_once(fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "result")
    assert (tmp_path / "result/failure.json").is_file()
    with pytest.raises(FileExistsError):
        evaluate_once(fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "another")


def test_unverified_cohort_cannot_freeze(tmp_path):
    fixture = confirmation_fixture(tmp_path / "valid")
    manifest = tmp_path / "unverified.json"
    units = [
        replace(unit(index, role="confirmation", grouping_verified=False), acquisition_id=case_id)
        for index, case_id in enumerate(fixture["spec"]["case_ids"])
    ]
    write_units(manifest, units)
    spec = {**fixture["spec"], "manifest_path": str(manifest)}
    with pytest.raises(ValueError, match="biological admission"):
        freeze_protocol(tmp_path / "blocked.json", spec, fixture["artifacts"])


def test_incomplete_predictions_fail_before_outcome_consumption(tmp_path):
    fixture = confirmation_fixture(tmp_path)
    payload = json.loads(fixture["predictions"].read_text())
    payload["cases"].pop()
    _write_json(fixture["predictions"], payload)
    with pytest.raises(ValueError, match="every eligible"):
        preflight_confirmation(fixture["spec"], fixture["artifacts"])
    assert not (tmp_path / "consumption_registry").exists()


def test_shape_length_and_unknown_spec_keys_are_rejected(tmp_path):
    fixture = confirmation_fixture(tmp_path, shape=True)
    payload = json.loads(fixture["predictions"].read_text())
    payload["cases"][0]["prediction"] = [0.0]
    _write_json(fixture["predictions"], payload)
    with pytest.raises(ValueError, match="exactly 4"):
        preflight_confirmation(fixture["spec"], fixture["artifacts"])
    with pytest.raises(ValueError, match="Unknown specification keys"):
        validate_specification({**fixture["spec"], "post_hoc_override": True})


def test_bootstrap_repetitions_cannot_be_overridden(tmp_path):
    fixture = confirmation_fixture(tmp_path)
    with pytest.raises(ValueError, match="frozen"):
        evaluate_once(
            fixture["protocol"], fixture["digest"], fixture["outcomes"], tmp_path / "result", repetitions=2000
        )
    assert not (tmp_path / "consumption_registry").exists()


def test_fitted_comparator_requires_bound_model_artifact(tmp_path):
    fixture = confirmation_fixture(tmp_path)
    spec = {
        **fixture["spec"],
        "comparator_kind": "fitted",
        "artifact_requirements": {**fixture["spec"]["artifact_requirements"], "checkpoint": True},
    }
    with pytest.raises(ValueError, match="bound model artifact"):
        preflight_confirmation(spec, fixture["artifacts"])
