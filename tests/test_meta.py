import pytest
import torch

from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.meta import differentiable_sgd, meta_step
from test_model import make_batch


def test_analytic_bilevel_gradient_matches_closed_form():
    theta = torch.tensor(1., requires_grad=True)
    psi = torch.tensor(.3, requires_grad=True)
    coefficient = torch.sigmoid(psi)
    alpha = .2
    inner = .5 * theta.square() + coefficient * .5 * (theta - 3).square()
    fast = differentiable_sgd({"theta": theta}, inner, alpha)["theta"]
    outer = .5 * (fast - 4).square()
    actual = torch.autograd.grad(outer, psi)[0]
    expected = (fast - 4) * (-alpha * coefficient * (1 - coefficient) * (theta - 3))
    torch.testing.assert_close(actual, expected)
    assert abs(actual.item()) > .01


def test_real_meta_update_changes_only_controller():
    model = CAJEPA(ModelConfig.compact())
    optimizer = torch.optim.Adam(model.controller.parameters(), lr=.01)
    before = {name: parameter.detach().clone() for name, parameter in model.named_parameters()}
    receipt = meta_step(model, make_batch(), make_batch(group_prefix="meta"), optimizer, inner_lr=.01, regularization=0)
    assert not receipt["skipped"]
    assert receipt["meta_gradient_norm"] > 0
    changed = [name for name, p in model.named_parameters() if not torch.equal(before[name], p)]
    assert changed and all(name.startswith("controller.") for name in changed)


def test_meta_rejects_overlap_and_skips_empty_target_batch():
    model = CAJEPA(ModelConfig.compact())
    optimizer = torch.optim.Adam(model.controller.parameters())
    with pytest.raises(ValueError, match="disjoint"):
        meta_step(model, make_batch(), make_batch(), optimizer)
    meta = make_batch(group_prefix="meta")
    meta["target_mask"][:] = False
    assert meta_step(model, make_batch(), meta, optimizer)["skipped"]
