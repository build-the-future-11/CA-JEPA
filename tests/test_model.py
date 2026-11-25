import copy
import math

import pytest
import torch

from ca_jepa.model import CAJEPA, ModelConfig, bounded_simplex, mixture_quantile
from ca_jepa.losses import hierarchical_mean, loss_bundle, outcome_nll

torch.set_num_threads(1)


def make_batch(b=4, group_prefix="fit", cutoff=2.0, future=(3.0, 4.0)):
    torch.manual_seed(4)
    return dict(images=torch.rand(b, 3, 1, 16, 16), image_mask=torch.ones(b, 3, dtype=torch.bool),
                numerical=torch.rand(b, 3, 4), numerical_mask=torch.ones(b, 3, dtype=torch.bool),
                metadata=torch.rand(b, 2), times=torch.linspace(0, cutoff, 3).expand(b, -1).clone(),
                future_times=torch.tensor(future).expand(b, -1).clone(),
                target=torch.rand(b, len(future)) + 0.1, target_mask=torch.ones(b, len(future), dtype=torch.bool),
                future_images=torch.rand(b, len(future), 1, 16, 16),
                future_image_mask=torch.ones(b, len(future), dtype=torch.bool),
                count=torch.randint(0, 4, (b, len(future))).float(), count_mask=torch.ones(b, len(future), dtype=torch.bool),
                group_ids=[f"{group_prefix}{i}" for i in range(b)], specimen_ids=list(range(b)), field_ids=list(range(b)))


def test_probability_simplex_and_missing_evidence():
    weights = bounded_simplex(torch.randn(4, 3), torch.tensor([[1, 1, 1], [1, 0, 0], [0, 0, 0], [1, 0, 1]]), .05)
    torch.testing.assert_close(weights.sum(-1), torch.tensor([1., 1., 0., 1.]))
    assert weights[0].min() >= .05
    batch = make_batch()
    batch["image_mask"][0] = False
    batch["image_mask"][1] = False
    batch["numerical_mask"][1] = False
    model = CAJEPA(ModelConfig.compact())
    output = model(batch)
    torch.testing.assert_close(output["weights"][0], torch.tensor([[0., 1.], [0., 1.]]))
    assert output["failure"].tolist() == [False, True, False, False]
    assert torch.isnan(mixture_quantile(output)[1]).all()


def test_future_targets_cannot_change_predictions_or_receive_gradients():
    model = CAJEPA(ModelConfig.compact())
    batch = make_batch()
    expected = model(batch)["mu"]
    batch["future_images"] = torch.randn_like(batch["future_images"]) * 1000
    batch["target"] = batch["target"] * 100
    torch.testing.assert_close(expected, model(batch)["mu"])
    bundle = loss_bundle(model, batch)
    bundle["objective"].backward()
    assert all(p.grad is None for p in model.target_encoder.parameters())
    assert any(p.grad is not None and p.grad.abs().sum() > 0 for p in model.encoder.parameters())


def test_masked_images_cannot_change_predictions():
    model = CAJEPA(ModelConfig.compact())
    batch = make_batch()
    batch["image_mask"][:, 1] = False
    expected = model(batch)["mu"]
    batch["images"][:, 1] = float("nan")
    torch.testing.assert_close(expected, model(batch)["mu"])


def test_hurdle_zero_and_raw_jacobian():
    output = dict(mu=torch.zeros(1, 2, 2), sigma=torch.ones(1, 2, 2),
                  weights=torch.ones(1, 2, 2) / 2, zero_logit=torch.zeros(1, 2))
    target = torch.tensor([[0., 2.]])
    nll, _ = outcome_nll(output, target)
    assert nll[0, 0].item() == pytest.approx(math.log(2))
    transformed, _ = outcome_nll(output, target, raw_scale=False)
    assert (nll[0, 1] - transformed[0, 1]).item() == pytest.approx(math.log(2))
    assert torch.equal(mixture_quantile(output), torch.zeros(1, 2))


def test_hierarchical_average_does_not_count_frames_as_groups():
    batch = dict(group_ids=["a", "a", "a", "b"], specimen_ids=["x", "x", "y", "z"], field_ids=["f", "f", "g", "h"])
    value = hierarchical_mean(torch.tensor([0., 2., 5., 10.]), torch.ones(4, dtype=torch.bool), batch)
    assert value.item() == pytest.approx(6.5)  # a: ((0+2)/2+5)/2 =3; b:10


def test_primary_anchor_does_not_change_with_auxiliary_allocation():
    model = CAJEPA(ModelConfig.compact())
    batch = make_batch()
    output = model(batch)
    a = loss_bundle(model, batch, output, aux_override=[1, 0, 0])
    b = loss_bundle(model, batch, output, aux_override=[0, 1, 0])
    torch.testing.assert_close(a["primary"], b["primary"])
    torch.testing.assert_close(a["variance"], b["variance"])
    assert not torch.equal(a["auxiliary"], b["auxiliary"])


def test_ema_has_exact_update_and_cutoff_is_enforced():
    model = CAJEPA(ModelConfig.compact())
    before = next(model.target_encoder.parameters()).clone()
    with torch.no_grad():
        next(model.encoder.parameters()).add_(1)
    model.update_target(.75)
    torch.testing.assert_close(next(model.target_encoder.parameters()), before + .25)
    batch = make_batch()
    batch["future_times"][0, 0] = 1
    with pytest.raises(ValueError, match="cutoff"):
        model(batch)


def test_latent_persistence_keeps_current_state_and_embedding():
    model = CAJEPA(ModelConfig.compact(gate_mode="visual", latent_persistence=True))
    batch = make_batch()
    output = model(batch)
    torch.testing.assert_close(output["latent"][:, 0], output["embeddings"][:, -1])
    torch.testing.assert_close(output["latent"][:, 0], output["latent"][:, 1])
    torch.testing.assert_close(output["mu"][:, 0, 0], output["mu"][:, 1, 0])
