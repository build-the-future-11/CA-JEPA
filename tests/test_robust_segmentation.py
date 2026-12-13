import numpy as np
import pytest
import torch

from ca_jepa.robust_segmentation import acquisition_weights, area_aware_loss, robust_photometry
from ca_jepa.segmentation import segmentation_loss


def test_acquisitions_have_equal_total_weight():
    w = acquisition_weights(["a", "a", "a", "b"])
    assert w[:3].sum() == w[3]
    assert w.mean() == 1


def test_area_penalty_has_gradient_on_wrong_empty_forecast():
    logits = torch.full((2, 1, 8, 8), -2., requires_grad=True)
    target = torch.ones_like(logits)
    base = area_aware_loss(logits, target, area_weight=0)
    full = area_aware_loss(logits, target)
    assert torch.all(full > base)
    full.mean().backward()
    assert torch.isfinite(logits.grad).all() and torch.all(logits.grad < 0)
    assert torch.allclose(base.mean(), segmentation_loss(logits, target))


def test_photometry_deterministic_finite_and_no_input_mutation():
    image = torch.linspace(0, 1, 64 * 64).reshape(1, 1, 64, 64).repeat(3, 1, 1, 1)
    original = image.clone()
    a = robust_photometry(image, torch.Generator().manual_seed(11))
    b = robust_photometry(image, torch.Generator().manual_seed(11))
    assert torch.equal(a, b) and torch.equal(image, original)
    assert not torch.equal(a, image) and a.shape == image.shape
    assert torch.isfinite(a).all() and a.min() >= 0 and a.max() <= 1


def test_invalid_loss_weight_rejected():
    with pytest.raises(ValueError):
        area_aware_loss(torch.zeros(1, 1, 4, 4), torch.zeros(1, 1, 4, 4), area_weight=np.nan)
