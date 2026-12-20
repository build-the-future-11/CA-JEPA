import copy
import dataclasses
import math

import pytest
import torch

import scripts.run_p1_matrix as runner
from ca_jepa.biological import read_units
from ca_jepa.data import make_batch, make_synthetic
from ca_jepa.model import ModelConfig
from scripts.run_p1_matrix import (
    run_final_refit,
    select_common_epoch,
    shadow_splits,
    summarize_completion,
)


def test_frozen_protocol_and_terminal_pilot_bind_all_125_slots():
    dataset_receipt = runner.read_json(
        runner.ROOT
        / "results/conference_ready_20261207/P1/kaggle_compute_pilot_v1/"
        "exact_frozen_cache_dataset_v1/receipt.json"
    )
    expected_manifest_sha256 = dataset_receipt["integrity"]["processed_manifest_sha256"]
    manifest = (runner.DATASET / "manifest.json").resolve()
    real_sha256 = runner.sha256

    def offline_sha256(path):
        if path.resolve() == manifest:
            return expected_manifest_sha256
        return real_sha256(path)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(runner, "sha256", offline_sha256)
        frozen_source = runner.read_json(runner.PROTOCOL)["bindings"]["source_tree_sha256"]
        # Test historical artifacts against their declared source fixture;
        # updated development code must never inherit admission to this freeze.
        patch.setattr(runner, "source_tree_sha256", lambda: frozen_source)
        protocol = runner.verify_protocol()
        patch.setattr(runner, "source_tree_sha256", lambda: "changed-source")
        with pytest.raises(ValueError, match="source-tree binding changed"):
            runner.verify_protocol()
    assert protocol["revision"] == 8
    assert len(protocol["slots"]) == 125
    assert len({slot["slot_id"] for slot in protocol["slots"]}) == 125
    assert protocol["compute"]["maximum_concurrency_after_pilot_pass"] == 2


def test_execution_preflight_refuses_a_missing_private_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "DATASET", tmp_path / "missing-private-cache")
    with pytest.raises(FileNotFoundError):
        runner.verify_protocol()


def test_parent_role_blocks_cover_each_outer_fold_without_overlap():
    units = read_units(runner.P1_UNITS)
    for outer_fold in range(5):
        blocks, test = runner.parent_role_blocks(outer_fold, units)
        assert len(blocks) == 3
        sets = [set(block) for block in blocks]
        assert all(sets[left].isdisjoint(sets[right]) for left in range(3) for right in range(left + 1, 3))
        development = set().union(*sets)
        assert development.isdisjoint(test)
        assert len(development | set(test)) == 31


def test_shadow_splits_rotate_three_disjoint_source_blocks():
    blocks = [["a", "b"], ["c"], ["d", "e"]]
    split = shadow_splits(blocks, 1, ["held-out"])
    assert split == {
        "fit": ["a", "b"],
        "meta": ["d", "e"],
        "select": ["c"],
        "calibration": [],
        "test": ["held-out"],
    }


def test_common_epoch_uses_aggregate_curve_and_frozen_patience():
    histories = []
    for offset in (0.0, 0.1, 0.2):
        histories.append(
            [
                {"epoch": epoch, "selection_mae": 10.0 - min(epoch, 4) + offset}
                for epoch in range(9)
            ]
        )
    selected = select_common_epoch(histories, eligible_after=2, patience=3)
    assert selected["selected_epoch"] == 4
    assert selected["selected_mean_mae"] == pytest.approx(6.1)
    assert selected["stopped_epoch"] == 7
    assert len(selected["curve"]) == 8


def _complete_matrix():
    protocol = runner.read_json(runner.PROTOCOL)
    return [
        {
            "slot_id": f"outer-{outer}-{arm}-seed-{seed}",
            "outer_fold": outer,
            "arm": arm,
            "seed": seed,
            "status": "completed",
            "final_refit_completed": True,
            "outer_test_outcomes_opened": True,
        }
        for outer in range(5)
        for arm in protocol["arms"]
        for seed in protocol["seeds"]
    ]


def test_completion_reconciliation_requires_exact_declared_matrix():
    result = summarize_completion(_complete_matrix())
    assert result["status"] == "passed"
    assert result["completed_final_slots"] == 125
    assert result["completed_shadow_fits"] == 375
    assert set(result["by_arm"].values()) == {25}
    assert set(result["by_outer_fold"].values()) == {25}
    assert set(result["by_seed"].values()) == {25}
    assert result["effect_analysis_completed"] is False


def test_completion_reconciliation_refuses_partial_or_failed_matrix():
    rows = _complete_matrix()
    with pytest.raises(ValueError, match="all 125"):
        summarize_completion(rows[:-1])
    failed = copy.deepcopy(rows)
    failed[0]["status"] = "failed"
    with pytest.raises(ValueError, match="unresolved"):
        summarize_completion(failed)


def test_every_frozen_arm_instantiates_at_registered_capacity():
    registry = runner.read_json(runner.P1_REGISTRY)
    trajectories = make_synthetic(n_groups=4, n_frames=7, image_size=16)
    full = make_batch(trajectories, cutoff=2.0, future_times=[5.0, 6.0])
    configuration = {"model": registry["model_config"]}
    for declared in registry["learned_arms"]:
        model, parameters, spec, enabled = runner._model_for_slot(
            configuration, {"arm": declared["id"]}, full
        )
        assert sum(parameter.numel() for parameter in model.parameters()) == declared["expected_parameters"]
        assert parameters
        assert spec is runner.METHODS[declared["id"]]
        assert len(enabled) == 3


def test_every_frozen_arm_advances_two_compact_source_only_epochs_on_cpu():
    trajectories = [
        dataclasses.replace(trajectory, times=trajectory.times * 3.6)
        for trajectory in make_synthetic(n_groups=7, n_frames=7, image_size=16)
    ]
    groups = [trajectory.experiment_id for trajectory in trajectories]
    blocks = [groups[0:2], groups[2:4], groups[4:6]]
    compact = dataclasses.asdict(
        ModelConfig.compact(
            metadata_dim=3,
            context_dim=1,
            time_unit=6.0,
            max_step=6.0,
            stem_stride=2,
            encoder_chunk_size=4,
            residual_bound=0.25,
            safe_gate_max=0.5,
            temporal_delta_max=0.5,
        )
    )
    for arm in runner.read_json(runner.PROTOCOL)["arms"]:
        configuration = {
            "arm": arm,
            "model": compact,
            "warmup_epochs": 1,
            "steps_per_epoch": 1,
            "batch_size": 2,
            "learning_rate": 0.0002,
            "controller_lr": 0.0005,
            "cpu_threads": 1,
            "epochs": 2,
            "precision": "fp32",
        }
        state = runner._shadow_state(
            {},
            {"arm": arm, "seed": 11},
            blocks,
            groups[6:],
            trajectories,
            0,
            configuration,
            torch.device("cpu"),
        )
        first = runner._advance_shadow_epoch(
            state, 0, configuration, torch.device("cpu")
        )
        second = runner._advance_shadow_epoch(
            state, 1, configuration, torch.device("cpu")
        )
        assert math.isfinite(first)
        assert math.isfinite(second)
        assert len(state.history) == 2


def test_final_refit_refuses_noncanonical_hardware_before_opening_outcomes(tmp_path):
    protocol = {"optimization": {"maximum_epochs": 120}}
    slot = {
        "slot_id": "outer-0-bounded_numerical-seed-11",
        "outer_fold": 0,
        "arm": "bounded_numerical",
        "seed": 11,
    }
    selection = {"selected_epoch": 12, "outer_test_outcomes_opened": False}
    with pytest.raises(ValueError, match="CUDA BF16"):
        run_final_refit(
            protocol,
            slot,
            [["a"], ["b"], ["c"]],
            ["test"],
            [],
            tmp_path,
            selection,
            device="cpu",
            precision="fp32",
        )
    assert not list(tmp_path.rglob("*"))


def test_cached_shadow_selection_revalidates_bound_artifact_hashes(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    protocol_path = tmp_path / "protocol.json"
    protocol_path.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(runner, "PROTOCOL", protocol_path)
    output = tmp_path / "execution"
    slot = {
        "slot_id": "outer-0-bounded_numerical-seed-11",
        "outer_fold": 0,
        "arm": "bounded_numerical",
        "seed": 11,
    }
    shadow_receipts = []
    for rotation in range(3):
        attempt = output / "slots" / slot["slot_id"] / "shadows" / f"rotation-{rotation}" / "attempt-001"
        checkpoint = attempt / "checkpoint.pt"
        history = attempt / "history.json"
        receipt_path = attempt / "receipt.json"
        checkpoint.parent.mkdir(parents=True)
        checkpoint.write_bytes(f"checkpoint-{rotation}".encode())
        runner.write_json(history, [{"epoch": 0, "selection_mae": 1.0}])
        runner.write_json(
            receipt_path,
            {
                "status": "completed",
                "slot_id": slot["slot_id"],
                "rotation": rotation,
                "protocol_sha256": runner.sha256(protocol_path),
                "runner_sha256": runner.sha256(runner.Path(runner.__file__)),
                "outer_fold": 0,
                "arm": "bounded_numerical",
                "seed": 11,
                "selected_common_epoch": 0,
                "outer_test_outcomes_opened": False,
                "checkpoint": str(checkpoint.relative_to(tmp_path)),
                "checkpoint_sha256": runner.sha256(checkpoint),
            },
        )
        shadow_receipts.append(
            {
                "rotation": rotation,
                "receipt": str(receipt_path.relative_to(tmp_path)),
                "receipt_sha256": runner.sha256(receipt_path),
                "history": str(history.relative_to(tmp_path)),
                "history_sha256": runner.sha256(history),
            }
        )
    selection = {
        "status": "source_shadow_selection_completed",
        "slot_id": slot["slot_id"],
        "outer_fold": 0,
        "arm": "bounded_numerical",
        "seed": 11,
        "protocol_sha256": runner.sha256(protocol_path),
        "runner_sha256": runner.sha256(runner.Path(runner.__file__)),
        "selected_epoch": 0,
        "selected_mean_mae": 1.0,
        "shadow_receipts": shadow_receipts,
        "outer_test_outcomes_opened": False,
        "final_refit_completed": False,
    }
    assert runner.validate_shadow_selection(selection, slot, output) is selection
    history = tmp_path / shadow_receipts[0]["history"]
    history.write_text("tampered\n", encoding="utf-8")
    with pytest.raises(ValueError, match="history digest changed"):
        runner.validate_shadow_selection(selection, slot, output)


def test_cached_final_receipt_revalidates_all_output_hashes(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    protocol_path = tmp_path / "protocol.json"
    protocol_path.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(runner, "PROTOCOL", protocol_path)
    output = tmp_path / "execution"
    refit = output / "slots/slot-001/final_refit/attempt-001"
    refit.mkdir(parents=True)
    artifacts = {}
    for name in ("checkpoint", "history", "predictions", "distribution"):
        path = refit / f"{name}.bin"
        path.write_bytes(name.encode())
        artifacts[name] = path
    slot = {
        "slot_id": "slot-001",
        "outer_fold": 0,
        "arm": "bounded_numerical",
        "seed": 11,
    }
    selection = {"selected_epoch": 12, "selected_mean_mae": 0.25}
    receipt = {
        "status": "completed",
        "slot_id": "slot-001",
        "protocol_sha256": runner.sha256(protocol_path),
        "runner_sha256": runner.sha256(runner.Path(runner.__file__)),
        "outer_fold": 0,
        "arm": "bounded_numerical",
        "seed": 11,
        "selected_common_epoch": 12,
        "selected_source_validation_mean_mae": 0.25,
        "outer_test_openings": 1,
        "outer_test_outcomes_opened": True,
    }
    for name, path in artifacts.items():
        receipt[name] = str(path.relative_to(tmp_path))
        receipt[f"{name}_sha256"] = runner.sha256(path)
    assert runner.validate_final_receipt(receipt, slot, output, selection) is receipt
    artifacts["predictions"].write_bytes(b"tampered")
    with pytest.raises(ValueError, match="Final predictions digest changed"):
        runner.validate_final_receipt(receipt, slot, output, selection)
