import math

import pytest
import torch

from ca_jepa.losses import outcome_nll
from ca_jepa.meta import NonFiniteMetaUpdateError, clip_controller_gradients, differentiable_sgd, meta_step
from ca_jepa.model import CAJEPA, ModelConfig
from test_model import make_batch


@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16, torch.float32, torch.float64])
@pytest.mark.parametrize("target_value", [0., 1.])
def test_narrow_hurdle_has_finite_first_and_second_derivatives(dtype, target_value):
    mu = torch.zeros(1, 1, 2, dtype=dtype, requires_grad=True)
    sigma = torch.full_like(mu, .01, requires_grad=True)
    zero = torch.zeros(1, 1, dtype=dtype, requires_grad=True)
    output = dict(mu=mu, sigma=sigma, weights=torch.ones_like(mu) / 2, zero_logit=zero)
    loss, branches = outcome_nll(output, torch.full((1, 1), target_value, dtype=dtype))
    assert loss.dtype == (torch.float64 if dtype == torch.float64 else torch.float32)
    first = torch.autograd.grad((loss + branches.mean(-1)).sum(), (mu, sigma, zero), create_graph=True)
    second = torch.autograd.grad(sum(g.sum() for g in first), (mu, sigma, zero))
    assert all(torch.isfinite(g).all() for g in (*first, *second))
    if target_value == 0:
        assert loss.item() == pytest.approx(math.log(2))
        assert first[0].eq(0).all() and first[1].eq(0).all()


def test_hurdle_gradients_match_finite_differences_in_mixed_zero_positive_batch():
    mu = torch.tensor([[[.2, -.1], [.3, .4]]], dtype=torch.float64, requires_grad=True)
    sigma = torch.full_like(mu, .7, requires_grad=True)
    logits = torch.tensor([[[.2, -.2], [.1, -.1]]], dtype=torch.float64, requires_grad=True)
    zero = torch.tensor([[.1, -.3]], dtype=torch.float64, requires_grad=True)
    target = torch.tensor([[0., 1.3]], dtype=torch.float64)

    def likelihood(mu, sigma, logits, zero):
        output = dict(mu=mu, sigma=sigma, weights=logits.softmax(-1), zero_logit=zero)
        mixture, branch = outcome_nll(output, target, scale=2.)
        return mixture.sum() + .25 * branch.sum()

    assert torch.autograd.gradcheck(likelihood, (mu, sigma, logits, zero))
    assert torch.autograd.gradgradcheck(likelihood, (mu, sigma, logits, zero))


def test_finite_large_controller_gradients_clip_without_fp32_norm_overflow():
    gradients = {"weight": torch.tensor([3e30, 4e30]), "unused": None}
    norm = clip_controller_gradients(gradients)
    assert norm == pytest.approx(5e30, rel=1e-6)
    torch.testing.assert_close(gradients["weight"], torch.tensor([.6, .8]))


@pytest.mark.parametrize("bad_value", [math.nan, math.inf, -math.inf])
def test_nonfinite_controller_entries_are_rejected_before_any_mutation(bad_value):
    good = torch.tensor([3., 4.])
    bad = torch.tensor([bad_value])
    with pytest.raises(NonFiniteMetaUpdateError) as error:
        clip_controller_gradients({"good": good, "bad": bad})
    assert error.value.stage == "controller_gradients"
    assert error.value.parameter_names == ["bad"]
    torch.testing.assert_close(good, torch.tensor([3., 4.]))


@pytest.mark.parametrize("value", [0., -1., math.inf, math.nan])
def test_gradient_clip_rejects_invalid_limits(value):
    with pytest.raises(ValueError, match="finite and positive"):
        clip_controller_gradients({"x": torch.ones(1)}, value)


def test_clipping_zero_and_absent_gradients():
    assert clip_controller_gradients({"unused": None}) == 0.
    value = torch.zeros(2)
    assert clip_controller_gradients({"zero": value}) == 0.
    assert value.eq(0).all()


@pytest.mark.parametrize("case,stage", [
    ("objective", "inner_objective"), ("gradient", "inner_gradients"),
    ("lookahead", "lookahead_parameters"),
])
def test_lookahead_identifies_the_first_invalid_stage(case, stage):
    parameter = torch.tensor(0., requires_grad=True)
    objective = parameter * math.inf if case == "objective" else parameter.sqrt()
    rate = .1
    if case == "lookahead":
        objective, rate = parameter * 1e30, 1e10
    with pytest.raises(NonFiniteMetaUpdateError) as error:
        differentiable_sgd({"parameter": parameter}, objective, rate)
    assert error.value.stage == stage


def test_failed_meta_update_leaves_model_and_optimizer_unchanged(monkeypatch):
    model = CAJEPA(ModelConfig.compact())
    optimizer = torch.optim.Adam(model.controller.parameters())
    before = {name: value.detach().clone() for name, value in model.named_parameters()}
    # A finite forward value with a singular derivative is rejected at the
    # inner-gradient boundary, before any controller gradient is assigned.
    parameter = next(model.encoder.parameters())
    monkeypatch.setattr("ca_jepa.meta.loss_bundle", lambda *args, **kwargs: {
        "objective": (parameter.flatten()[0] - parameter.flatten()[0].detach()).sqrt(),
    })
    with pytest.raises(NonFiniteMetaUpdateError, match="inner_gradients"):
        meta_step(model, make_batch(), make_batch(group_prefix="meta"), optimizer)
    assert not optimizer.state
    for name, value in model.named_parameters():
        torch.testing.assert_close(value, before[name])
    assert all(value.grad is None for value in model.controller.parameters())
