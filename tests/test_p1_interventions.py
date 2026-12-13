import copy
import json

import pytest
import torch

import scripts.run_p1_interventions as runner


def _batch():
    images = torch.arange(3 * 4 * 9, dtype=torch.float32).reshape(3, 4, 1, 3, 3)
    mask = torch.tensor([[True, False, True, True], [False, True, True, True], [True, True, False, True]])
    images *= mask[..., None, None, None]
    numerical = torch.zeros(3, 4, 4)
    numerical[..., 3] = mask
    return {
        "images": images,
        "image_mask": mask,
        "numerical": numerical,
        "context": mask[..., None].float(),
        "times": torch.arange(4).repeat(3, 1).float(),
        "metadata": torch.arange(9).reshape(3, 3).float(),
        "target": torch.arange(6).reshape(3, 2).float(),
        "target_mask": torch.ones(3, 2, dtype=torch.bool),
        "group_ids": ["parent-c", "parent-a", "parent-b"],
        "specimen_ids": ["s0", "s1", "s2"],
        "field_ids": ["f0", "f1", "f2"],
    }


def _assert_nonimage_inputs_unchanged(before, after):
    for key in ("times", "metadata", "target", "target_mask"):
        assert torch.equal(after[key], before[key])
    assert after["group_ids"] == before["group_ids"]


def test_image_shuffle_is_cyclic_by_sorted_parent_and_preserves_recipients():
    batch = _batch()
    transformed = runner.apply_intervention(batch, "image_shuffled")
    # Sorted cycle is a->b, b->c, c->a; current row order is c,a,b.
    donor_rows = [1, 2, 0]
    expected = batch["images"][donor_rows].clone()
    expected *= batch["image_mask"][..., None, None, None]
    assert torch.equal(transformed["images"], expected)
    assert torch.equal(transformed["image_mask"], batch["image_mask"])
    assert torch.equal(transformed["numerical"], batch["numerical"])
    assert torch.equal(transformed["context"], batch["context"])
    _assert_nonimage_inputs_unchanged(batch, transformed)


def test_mean_blur_and_repeated_first_frame_have_frozen_pixel_semantics():
    batch = _batch()
    mean = runner.apply_intervention(batch, "mean_image")
    repeated = runner.apply_intervention(batch, "repeated_first_frame")
    for row in range(3):
        observed = torch.where(batch["image_mask"][row])[0]
        expected_mean = batch["images"][row, observed].mean(dim=0)
        assert torch.equal(
            mean["images"][row, observed],
            expected_mean.expand(len(observed), -1, -1, -1),
        )
        expected_first = batch["images"][row, observed[0]]
        assert torch.equal(
            repeated["images"][row, observed],
            expected_first.expand(len(observed), -1, -1, -1),
        )
    blurred = runner.apply_intervention(batch, "blurred_image")
    expected_blur = torch.nn.functional.avg_pool2d(batch["images"].flatten(0, 1), 3, stride=1, padding=1).reshape_as(
        batch["images"]
    )
    expected_blur *= batch["image_mask"][..., None, None, None]
    assert torch.equal(blurred["images"], expected_blur)
    for transformed in (mean, repeated, blurred):
        _assert_nonimage_inputs_unchanged(batch, transformed)


def test_missing_image_zeros_pixels_mask_and_both_availability_channels_only():
    batch = _batch()
    transformed = runner.apply_intervention(batch, "missing_image")
    assert not transformed["images"].any()
    assert not transformed["image_mask"].any()
    assert not transformed["context"][..., 0].any()
    assert not transformed["numerical"][..., 3].any()
    assert torch.equal(transformed["numerical"][..., :3], batch["numerical"][..., :3])
    _assert_nonimage_inputs_unchanged(batch, transformed)


def test_time_permutation_is_parent_stable_and_changes_only_observed_images():
    batch = _batch()
    first = runner.apply_intervention(batch, "time_permuted")
    second = runner.apply_intervention(copy.deepcopy(batch), "time_permuted")
    assert torch.equal(first["images"], second["images"])
    for row in range(3):
        observed = torch.where(batch["image_mask"][row])[0]
        original = batch["images"][row, observed].flatten(1)
        permuted = first["images"][row, observed].flatten(1)
        assert sorted(map(tuple, original.tolist())) == sorted(map(tuple, permuted.tolist()))
    assert torch.equal(first["image_mask"], batch["image_mask"])
    assert torch.equal(first["numerical"], batch["numerical"])
    assert torch.equal(first["context"], batch["context"])
    _assert_nonimage_inputs_unchanged(batch, first)


def test_unknown_transform_and_duplicate_parent_shuffle_fail_closed():
    with pytest.raises(ValueError, match="Unknown frozen"):
        runner.apply_intervention(_batch(), "invented_after_outcomes")
    batch = _batch()
    batch["group_ids"][1] = batch["group_ids"][0]
    with pytest.raises(ValueError, match="one row per"):
        runner.apply_intervention(batch, "image_shuffled")


def _prediction_rows():
    return [
        {
            "group": "g",
            "specimen": "s",
            "field": "f",
            "cutoff": 12.0,
            "target_time": 24.0,
            "eligible": True,
            "failure": False,
            "target": 1.0,
            "prediction": 0.75,
        }
    ]


def test_clean_replay_requires_identity_failure_and_prediction_parity():
    reference = _prediction_rows()
    replay = copy.deepcopy(reference)
    replay[0]["prediction"] += 1e-6
    result = runner.verify_clean_replay(reference, replay)
    assert result["status"] == "passed"
    replay[0]["prediction"] += 1e-3
    with pytest.raises(ValueError, match="tolerance"):
        runner.verify_clean_replay(reference, replay)
    changed = copy.deepcopy(reference)
    changed[0]["target"] = 2.0
    with pytest.raises(ValueError, match="identities"):
        runner.verify_clean_replay(reference, changed)


def test_frozen_protocol_binds_all_six_transforms_and_750_evaluations(monkeypatch):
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

    monkeypatch.setattr(runner, "sha256", offline_sha256)
    protocol = runner.verify_intervention_protocol(require_matrix=False)
    assert protocol["status"] == "frozen_not_dispatched"
    assert protocol["declared_slots"] == 125
    assert protocol["declared_intervention_evaluations"] == 750
    assert set(protocol["transform_semantics"]) == set(protocol["interventions"])


def test_canonical_slot_refuses_cpu_before_creating_output(tmp_path):
    with pytest.raises(ValueError, match="CUDA BF16"):
        runner.run_slot(
            {},
            {
                "slot_id": "outer-0-bounded_numerical-seed-11",
                "outer_fold": 0,
                "arm": "bounded_numerical",
                "seed": 11,
            },
            tmp_path / "execution",
            [],
            [],
            device="cpu",
            precision="fp32",
        )
    assert not (tmp_path / "execution").exists()


def test_cached_slot_revalidates_matrix_checkpoint_and_intervention_artifacts(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    matrix = tmp_path / "matrix"
    monkeypatch.setattr(runner, "MATRIX_OUTPUT", matrix)
    protocol_path = tmp_path / "interventions.json"
    runner.write_json(protocol_path, {"interventions": ["missing_image"]})
    monkeypatch.setattr(runner, "INTERVENTION_PROTOCOL", protocol_path)
    slot = {
        "slot_id": "outer-0-bounded_numerical-seed-11",
        "outer_fold": 0,
        "arm": "bounded_numerical",
        "seed": 11,
    }
    matrix_parent = matrix / "slots" / slot["slot_id"] / "final_refit/attempt-001"
    matrix_parent.mkdir(parents=True)
    checkpoint = matrix_parent / "checkpoint.pt"
    checkpoint.write_bytes(b"frozen-checkpoint")
    matrix_receipt = matrix_parent / "receipt.json"
    runner.write_json(
        matrix_receipt,
        {
            "checkpoint": str(checkpoint.relative_to(tmp_path)),
            "checkpoint_sha256": runner.sha256(checkpoint),
        },
    )
    output = tmp_path / "execution"
    slot_output = output / "slots" / slot["slot_id"]
    slot_output.mkdir(parents=True)
    predictions = slot_output / "predictions_missing_image.json"
    distribution = slot_output / "distribution_missing_image.npz"
    predictions.write_text("[]\n", encoding="utf-8")
    distribution.write_bytes(b"distribution")
    receipt = {
        "status": "completed",
        **slot,
        "intervention_protocol_sha256": runner.sha256(protocol_path),
        "runner_sha256": runner.sha256(runner.Path(runner.__file__)),
        "checkpoint_refit_performed": False,
        "model_selection_performed": False,
        "matrix_receipt": str(matrix_receipt.relative_to(tmp_path)),
        "matrix_receipt_sha256": runner.sha256(matrix_receipt),
        "checkpoint_sha256": runner.sha256(checkpoint),
        "clean_replay": {"status": "passed"},
        "artifacts": {
            "missing_image": {
                "predictions": str(predictions.relative_to(tmp_path)),
                "predictions_sha256": runner.sha256(predictions),
                "distribution": str(distribution.relative_to(tmp_path)),
                "distribution_sha256": runner.sha256(distribution),
            }
        },
    }
    assert runner.validate_slot_receipt(receipt, slot, output) == receipt
    predictions.write_text("[{}]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="digest changed"):
        runner.validate_slot_receipt(receipt, slot, output)


def test_reconciliation_refuses_partial_intervention_matrix(tmp_path, monkeypatch):
    protocol_path = tmp_path / "p1.json"
    protocol_path.write_text(json.dumps({"slots": [{"slot_id": "only-slot"}]}) + "\n", encoding="utf-8")
    monkeypatch.setattr(runner, "P1_PROTOCOL", protocol_path)
    monkeypatch.setattr(
        runner,
        "verify_intervention_protocol",
        lambda *, require_matrix: {"interventions": ["missing_image"]},
    )
    with pytest.raises(ValueError, match="missing 1"):
        runner.reconcile(tmp_path / "execution")
