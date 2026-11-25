"""Adversarial cross-module checks of the scientific information contract.

These tests establish software properties, never biological efficacy.
"""
import copy

import numpy as np
import pytest
import torch

from ca_jepa.data import make_batch, make_synthetic, corrupt_prefix
from ca_jepa.distributions import HurdleLogNormalMixture
from ca_jepa.losses import hierarchical_mean, outcome_nll, primary_components
from ca_jepa.model import CAJEPA, ModelConfig, mixture_quantile, mixture_mean
from ca_jepa.preprocessing import Standardizer


@pytest.fixture
def model_and_batch():
    torch.set_num_threads(1)
    # Local RNG isolation prevents test order from selecting model initialization.
    with torch.random.fork_rng():
        torch.manual_seed(107)
        model = CAJEPA(ModelConfig.compact(metadata_dim=3, context_dim=1)).eval()
    trajectories = make_synthetic(n_groups=2, n_frames=11, image_size=16, seed=812)
    return model, make_batch(trajectories, cutoff=2, future_times=(3., 5.))


def _slice_batch(batch, indices):
    n = len(batch["images"])
    return {key: value[indices] if torch.is_tensor(value) and value.ndim and len(value) == n
            else [value[i] for i in indices] if isinstance(value, list) and len(value) == n
            else value for key, value in batch.items()}


def test_future_target_tensors_cannot_affect_forecast(model_and_batch):
    model, batch = model_and_batch
    changed = copy.deepcopy(batch)
    for name in ("target", "future_images", "count"):
        changed[name] = torch.full_like(changed[name], 713.0)
    with torch.no_grad():
        before, after = model(batch), model(changed)
    for name in ("mu", "sigma", "weights", "zero_logit"):
        torch.testing.assert_close(before[name], after[name], rtol=0, atol=0)


def test_one_forecast_is_invariant_to_other_batch_horizons(model_and_batch):
    model, batch = model_and_batch
    changed = copy.deepcopy(batch)
    # The first experiment's information and query are identical in both calls.
    changed["future_times"][1] = torch.tensor([3.5, 5.5])
    with torch.no_grad():
        alone = model(_slice_batch(changed, [0]))
        together = model(changed)
    for name in ("mu", "sigma", "zero_logit"):
        torch.testing.assert_close(alone[name][0], together[name][0], atol=2e-6, rtol=2e-6)


def test_masked_future_context_is_rejected_or_ignored(model_and_batch):
    model, original = model_and_batch
    batch = copy.deepcopy(original)
    # A masked clock row does not authorize a realized future context measurement.
    batch["times"][:, -1] = 2.5
    batch["image_mask"][:, -1] = False
    batch["numerical_mask"][:, -1] = False
    changed = copy.deepcopy(batch)
    changed["context"][:, -1] = 1000
    try:
        with torch.no_grad():
            before, after = model(batch), model(changed)
    except ValueError:
        return
    for name in ("mu", "sigma", "weights", "zero_logit"):
        torch.testing.assert_close(before[name], after[name], atol=0, rtol=0)


def test_masked_numeric_payload_cannot_change_prediction(model_and_batch):
    model, batch = model_and_batch
    batch = corrupt_prefix(batch, numerical_missing=1.0)
    changed = copy.deepcopy(batch)
    changed["numerical"][:] = 100000
    with torch.no_grad():
        before, after = model(batch), model(changed)
    for name in ("mu", "sigma", "weights", "zero_logit"):
        torch.testing.assert_close(before[name], after[name], rtol=0, atol=0)
    assert torch.equal(before["weights"][..., 1], torch.zeros_like(before["weights"][..., 1]))


def test_masked_clock_row_does_not_shorten_observed_transition(model_and_batch):
    model, original = model_and_batch
    batch = copy.deepcopy(original)
    batch["image_mask"][:, 1] = False
    batch["numerical_mask"][:, 1] = False
    shorter = copy.deepcopy(batch)
    for name in ("images", "image_mask", "numerical", "numerical_mask", "times", "context"):
        shorter[name] = shorter[name][:, [0, 2]]
    with torch.no_grad():
        a, b = model(batch), model(shorter)
    # Gate quality ratios legitimately differ when clock rows are removed;
    # physical branch state transitions must nevertheless use the same elapsed time.
    for name in ("mu", "sigma", "zero_logit"):
        torch.testing.assert_close(a[name], b[name], rtol=2e-6, atol=2e-6)


def test_absent_branch_cannot_explain_an_extreme_tail():
    output = {"mu": torch.tensor([[[0., 60.]]], dtype=torch.float64),
              "sigma": torch.ones(1, 1, 2, dtype=torch.float64),
              "weights": torch.tensor([[[1., 0.]]], dtype=torch.float64),
              "zero_logit": torch.zeros(1, 1, dtype=torch.float64)}
    y = torch.exp(torch.tensor([[60.]], dtype=torch.float64))
    actual, _ = outcome_nll(output, y, hurdle=False)
    expected = HurdleLogNormalMixture([[0.]], [[1.]], [[1.]]).nll([np.exp(60.)])
    assert actual.item() == pytest.approx(expected.item(), rel=1e-12)


def test_absent_extreme_component_cannot_poison_moments_or_quantiles():
    output = {"mu": torch.tensor([[[0., 1e20]]], dtype=torch.float64),
              "sigma": torch.ones(1, 1, 2, dtype=torch.float64),
              "weights": torch.tensor([[[1., 0.]]], dtype=torch.float64),
              "zero_logit": torch.zeros(1, 1, dtype=torch.float64)}
    assert mixture_mean(output, hurdle=False).item() == pytest.approx(np.exp(.5), rel=1e-12)
    assert mixture_quantile(output, hurdle=False).item() == pytest.approx(1., rel=1e-10)


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), -float("inf")])
def test_observed_nonfinite_target_is_not_relabelled_as_zero(model_and_batch, invalid):
    model, batch = model_and_batch
    output = model(batch)
    batch["target"][0, 0] = invalid
    assert batch["target_mask"][0, 0]
    with pytest.raises(ValueError):
        primary_components(model, batch, output)


def test_torch_quantiles_match_independent_distribution(model_and_batch):
    model, batch = model_and_batch
    with torch.no_grad():
        output = model(batch)
    d = HurdleLogNormalMixture(output["mu"].numpy(), output["sigma"].numpy(),
                              output["weights"].numpy(), torch.sigmoid(output["zero_logit"]).numpy())
    for q in (.1, .5, .9):
        actual = mixture_quantile(output, q=q).numpy()
        np.testing.assert_allclose(actual, d.quantile(q), rtol=2e-5, atol=2e-6)


def test_replication_within_field_does_not_reweight_groups():
    # Group A has one field measured repeatedly; group B has another field.
    batch = {"group_ids": ["A", "A", "A", "B"],
             "specimen_ids": ["well", "well", "well", "well"],
             "field_ids": ["field", "field", "field", "field"]}
    actual = hierarchical_mean(torch.tensor([1., 1., 1., 9.]), torch.ones(4, dtype=torch.bool), batch)
    assert actual.item() == pytest.approx(5.)


def test_preprocessing_fit_is_independent_of_future_targets(model_and_batch):
    _, batch = model_and_batch
    altered = copy.deepcopy(batch)
    altered["target"] *= 10000
    altered["future_images"] *= 10000
    assert Standardizer.fit(batch).to_dict() == Standardizer.fit(altered).to_dict()


def test_corruption_preserves_reference_outcomes(model_and_batch):
    _, batch = model_and_batch
    corrupted = corrupt_prefix(batch, image_missing=1, numerical_missing=1, blur=True, seed=43)
    for name in ("target", "target_mask", "future_images", "future_image_mask", "count", "count_mask"):
        torch.testing.assert_close(batch[name], corrupted[name], rtol=0, atol=0)
    assert not corrupted["image_mask"].any()
    assert not corrupted["numerical_mask"].any()


def test_adaptation_rejects_unidentified_check_experiment(model_and_batch):
    from ca_jepa.adaptation import adapt_prefix
    model, _ = model_and_batch
    trajectory = make_synthetic(n_groups=1, n_frames=11, image_size=16, seed=812)
    fit = make_batch(trajectory, cutoff=1, future_times=(2.,))
    check = make_batch(trajectory, cutoff=2, future_times=(3.,))
    del check["group_ids"]
    with pytest.raises(ValueError):
        adapt_prefix(model, [fit], check, current_cutoff=3)


def test_adaptation_exception_resets_corrections_and_restores_flags(model_and_batch, monkeypatch):
    import ca_jepa.adaptation as adaptation
    model, _ = model_and_batch
    trajectory = make_synthetic(n_groups=1, n_frames=11, image_size=16, seed=812)
    fit = make_batch(trajectory, cutoff=1, future_times=(2.,))
    check = make_batch(trajectory, cutoff=2, future_times=(3.,))
    original = adaptation.protected_score
    calls = 0

    def fail_on_acceptance(*args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise RuntimeError("injected acceptance-check failure")
        return original(*args, **kwargs)

    flags = {n: p.requires_grad for n, p in model.named_parameters()}
    training = model.training
    monkeypatch.setattr(adaptation, "protected_score", fail_on_acceptance)
    with pytest.raises(RuntimeError, match="injected"):
        adaptation.adapt_prefix(model, [fit], check, current_cutoff=3, steps=1)
    assert training == model.training
    assert flags == {n: p.requires_grad for n, p in model.named_parameters()}
    for module in adaptation.adapter_modules(model):
        assert torch.count_nonzero(module.adapter_A).item() == 0
        torch.testing.assert_close(module.adapter_B, module.initial_B, rtol=0, atol=0)


def _load_protocol_script():
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / "scripts" / "audit_public_protocol.py"
    spec = importlib.util.spec_from_file_location("audit_public_protocol", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_public_protocol_never_substitutes_missing_data(tmp_path):
    protocol = _load_protocol_script()
    output = tmp_path / "protocols"
    assert protocol.main(["--dataset", str(tmp_path / "absent"), "--output", str(output)]) == 2
    assert not output.exists()


def test_public_protocol_partitions_holdouts_and_discloses_small_calibration():
    protocol = _load_protocol_script()
    # Schema-only fixture: no frames or biological results are simulated here.
    rows = []
    for prefix, count, offset in (("DKWH7", 10, 0), ("SN29", 8, 2), ("SN77", 13, 3)):
        for i in range(count):
            condition = offset + i % (3 if prefix == "SN77" else 2)
            rows.append({"group": f"{prefix}_L{i+1}", "condition": f"condition_{condition}",
                         "prefix_proxy": prefix, "clock_eligible": True})
    result = protocol.build_protocol(rows, 73, "schema-fixture-only", 2.9, [5.8, 8.7], 1e-4)
    assert len(result["folds"]) == 9
    assert result["allocation_uses_outcome_values"] is False
    all_groups = {r["group"] for r in rows}
    for fold in result["folds"]:
        assigned = [g for role in fold["splits"].values() for g in role]
        assert len(assigned) == len(set(assigned)) == 31
        assert set(assigned) == all_groups
        assert not fold["finite_90pct_group_conformal_possible_even_if_videos_independent"]
        assert "not established" in fold["independence_warning"]
        if fold["axis"] == "prefix_proxy":
            assert fold["shared_test_development_prefixes"] == []
            assert all(g.startswith(fold["held_out"] + "_") for g in fold["splits"]["test"])


def test_public_protocol_cannot_overwrite_frozen_allocation(tmp_path):
    protocol = _load_protocol_script()
    target = tmp_path / "frozen.json"
    protocol.write_frozen(target, {"fit": ["A"], "test": ["B"]})
    with pytest.raises(FileExistsError):
        protocol.write_frozen(target, {"fit": ["B"], "test": ["A"]})
    assert '"A"' in target.read_text()


def test_public_exclusions_require_verified_download_and_parser_reason(tmp_path):
    import hashlib
    import json
    protocol = _load_protocol_script()
    records = [{"file_name": f"DKWH7_L{i}.tar.gz", "file_size": 7, "sample_id": "schema_fixture"}
               for i in range(1, 32)]
    (tmp_path / "gigadb_files.json").write_text(json.dumps({"data": {"data": records}}))
    admitted = [{"group": f"DKWH7_L{i}"} for i in range(2, 32)]
    audit_path = tmp_path / "acquisition_audit.json"
    audit_path.write_text(json.dumps({"failures": [{"movie_id": "DKWH7_L1.tar.gz", "reason": "malformed metadata fixture"}]}))
    (tmp_path / "download_manifest.json").write_text(json.dumps({"files": []}))
    with pytest.raises(ValueError, match="allow-exclusions"):
        protocol.explained_exclusions(admitted, tmp_path, audit_path, False)
    with pytest.raises(ValueError, match="completed download"):
        protocol.explained_exclusions(admitted, tmp_path, audit_path, True)
    # Bytes are deliberately a schema fixture; no biological source is fabricated.
    archive = tmp_path / "DKWH7_L1.tar.gz"
    archive.write_bytes(b"fixture")
    digest = hashlib.sha256(b"fixture").hexdigest()
    (tmp_path / "download_manifest.json").write_text(json.dumps({"files": [{"file": archive.name, "status": "downloaded", "sha256": digest}]}))
    expected, excluded = protocol.explained_exclusions(admitted, tmp_path, audit_path, True)
    assert len(expected) == 31 and len(excluded) == 1
    assert excluded[0]["source_sha256"] == digest
    audit_path.write_text(json.dumps({"failures": [{"movie_id": archive.name, "reason": "archive unavailable or incomplete"}]}))
    with pytest.raises(ValueError, match="incomplete archive"):
        protocol.explained_exclusions(admitted, tmp_path, audit_path, True)
