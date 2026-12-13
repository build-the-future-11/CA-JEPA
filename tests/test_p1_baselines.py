import copy
import dataclasses
import json
from pathlib import Path

import numpy as np
import pytest

import scripts.run_p1_baselines as runner
from ca_jepa.data import make_batch, make_synthetic


def _trajectories(groups=10):
    return [
        dataclasses.replace(item, times=item.times * 3.6)
        for item in make_synthetic(n_groups=groups, n_frames=7, image_size=8)
    ]


def _compact_protocol():
    protocol = copy.deepcopy(runner.read_json(runner.BASELINE_PROTOCOL))
    protocol["methods"]["nested_ridge"]["penalty_grid"] = [0.1, 10.0]
    protocol["methods"]["nested_rbf"]["length_scale_grid"] = [0.5, 2.0]
    protocol["methods"]["nested_rbf"]["noise_grid"] = [0.01]
    return protocol


def test_frozen_baseline_protocol_binds_four_families_and_twenty_outer_evaluations(monkeypatch):
    dataset_receipt = runner.read_json(
        runner.ROOT
        / "results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/"
        "exact_frozen_cache_dataset_v1/receipt.json"
    )
    expected_manifest_sha256 = dataset_receipt["integrity"]["processed_manifest_sha256"]
    manifest = (runner.DATASET / "manifest.json").resolve()
    real_sha256 = runner.sha256

    def offline_sha256(path: Path) -> str:
        if path.resolve() == manifest:
            return expected_manifest_sha256
        return real_sha256(path)

    monkeypatch.setattr(runner, "sha256", offline_sha256)
    protocol = runner.verify_protocol(require_matrix=False)
    assert protocol["status"] == "frozen_not_dispatched"
    assert protocol["baselines"] == [
        "constant_rate",
        "nonincreasing_rate",
        "nested_ridge",
        "nested_rbf",
    ]
    assert protocol["execution"]["declared_outer_evaluations"] == 20


def test_parent_balanced_mae_uses_parents_not_horizons_as_replicates():
    batch = make_batch(_trajectories(2), cutoff=12.0, future_times=[24.0, 36.0])
    target = batch["target"].numpy()
    prediction = target.copy()
    prediction[0] += 1.0
    prediction[1] += 3.0
    assert runner.parent_balanced_mae(batch, prediction) == pytest.approx(2.0)
    prediction[0, 0] = np.nan
    assert runner.parent_balanced_mae(batch, prediction) == np.inf


def test_nested_ridge_and_rbf_selection_are_finite_on_source_only_rotations():
    trajectories = _trajectories(9)
    groups = [item.experiment_id for item in trajectories]
    blocks = [groups[:3], groups[3:6], groups[6:9]]
    protocol = _compact_protocol()
    ridge = runner.select_ridge(protocol, trajectories, blocks)
    rbf = runner.select_rbf(protocol, trajectories, blocks)
    assert np.isfinite(ridge["selected"]["mean_parent_mae"])
    assert np.isfinite(rbf["selected"]["mean_parent_mae"])
    assert len(ridge["selected"]["rotation_mae"]) == 3
    assert len(rbf["selected"]["rotation_mae"]) == 3


def test_frozen_tie_breaks_choose_simpler_regularized_candidates(monkeypatch):
    monkeypatch.setattr(runner, "_inner_score", lambda *args, **kwargs: (1.0, [1.0] * 3))
    protocol = runner.read_json(runner.BASELINE_PROTOCOL)
    ridge = runner.select_ridge(protocol, [], [[], [], []])
    rbf = runner.select_rbf(protocol, [], [[], [], []])
    assert ridge["selected"]["penalty"] == 100.0
    assert rbf["selected"]["length_scale"] == 4.0
    assert rbf["selected"]["noise"] == 0.1


def test_prediction_rows_retain_ineligible_and_failed_cases():
    batch = make_batch(_trajectories(2), cutoff=12.0, future_times=[24.0, 36.0])
    batch["target_mask"][0, 1] = False
    prediction = batch["target"].numpy().copy()
    prediction[1] = np.nan
    rows = runner.prediction_rows(batch, "nested_ridge", prediction)
    assert len(rows) == 4
    assert sum(row["eligible"] for row in rows) == 3
    assert sum(row["failure"] for row in rows) == 2
    assert [row for row in rows if row["failure"]][0]["prediction"] is None


def test_fold_runner_executes_all_four_families_and_revalidates_cache(tmp_path, monkeypatch):
    trajectories = _trajectories(10)
    groups = [item.experiment_id for item in trajectories]
    blocks = [groups[:3], groups[3:6], groups[6:9]]
    test = groups[9:]
    protocol = _compact_protocol()
    protocol_path = tmp_path / "protocol.json"
    protocol_path.write_text(json.dumps({"baselines": protocol["baselines"]}) + "\n", encoding="utf-8")
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    monkeypatch.setattr(runner, "BASELINE_PROTOCOL", protocol_path)
    monkeypatch.setattr(runner.matrix_runner, "parent_role_blocks", lambda outer_fold, units: (blocks, test))
    output = tmp_path / "execution"
    receipt = runner.run_fold(protocol, 0, output, trajectories, [])
    assert receipt["status"] == "completed"
    assert set(receipt["baseline_families"]) == set(protocol["baselines"])
    assert runner.validate_fold_receipt(receipt, 0, output) == receipt
    artifact = tmp_path / receipt["predictions"]
    payload = runner.read_json(artifact)
    assert set(payload["summaries"]) == set(protocol["baselines"])
    assert {row["group"] for row in payload["rows"]} == set(test)
    artifact.write_text("{}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="digest changed"):
        runner.validate_fold_receipt(receipt, 0, output)


def test_reconcile_refuses_partial_baseline_folds(tmp_path, monkeypatch):
    monkeypatch.setattr(
        runner,
        "verify_protocol",
        lambda *, require_matrix: {"baselines": ["constant_rate"]},
    )
    with pytest.raises(ValueError, match="missing outer fold 0"):
        runner.reconcile(tmp_path / "execution")
