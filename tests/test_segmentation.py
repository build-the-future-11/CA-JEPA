import numpy as np
import pytest
import torch

from ca_jepa.segmentation import (
    CompactUNet,
    binary_mask_metrics,
    d4_predict,
    grouped_mean,
    mask_quality_gate,
    normalize_microscopy,
    render_coco_polygons,
    segmentation_loss,
    stable_group_split,
    suppress_small_gap,
)


def test_group_split_is_deterministic_and_never_splits_a_group():
    groups = [f"well-{index // 3}" for index in range(30)]
    first = stable_group_split(groups, validation_fraction=0.2, salt="fixed")
    second = stable_group_split(reversed(groups), validation_fraction=0.2, salt="fixed")
    assert first == second
    assert not first[0] & first[1]
    assert first[0] | first[1] == set(groups)
    assert len(first[1]) == 2
    with pytest.raises(ValueError, match="two acquisition"):
        stable_group_split(["only-one"])


def test_compact_unet_loss_and_gradient_are_finite():
    torch.manual_seed(7)
    model = CompactUNet(base_channels=4)
    images = torch.rand(3, 1, 32, 32)
    targets = torch.zeros_like(images)
    targets[0, :, 8:24, 12:20] = 1
    logits = model(images)
    loss = segmentation_loss(logits, targets)
    loss.backward()
    assert logits.shape == targets.shape
    assert torch.isfinite(loss)
    assert all(parameter.grad is None or torch.isfinite(parameter.grad).all() for parameter in model.parameters())


def test_polygon_rasterization_normalization_and_metrics():
    mask = render_coco_polygons([[2, 1, 8, 1, 8, 9, 2, 9]], source_size=(10, 10), output_size=20)
    assert mask.shape == (20, 20) and mask.any()
    assert binary_mask_metrics(mask.astype(float), mask, threshold=0.5) == {"dice": 1.0, "iou": 1.0}
    image = normalize_microscopy(np.arange(100).reshape(10, 10))
    assert image.dtype == np.float32 and image.min() == 0 and image.max() == 1
    with pytest.raises(ValueError, match="coordinate pairs"):
        render_coco_polygons([[1, 2, 3, 4]], source_size=(10, 10), output_size=20)


def test_quality_gate_abstains_without_rejecting_confident_empty_masks():
    empty = mask_quality_gate(np.zeros((16, 16)), threshold=0.5)
    assert empty["accepted"] and empty["components"] == 0
    uncertain = mask_quality_gate(
        np.full((16, 16), 0.5), threshold=0.5, max_uncertain_fraction=0.2
    )
    assert not uncertain["accepted"]
    fragmented = np.zeros((16, 16))
    fragmented[::2, ::2] = 1
    result = mask_quality_gate(fragmented, threshold=0.5, max_components=4)
    assert "fragmented_mask" in result["reasons"]
    inconsistent = mask_quality_gate(
        np.zeros((16, 16)),
        threshold=0.5,
        disagreement=np.full((16, 16), 0.2),
        max_mean_disagreement=0.1,
    )
    assert "augmentation_inconsistency" in inconsistent["reasons"]


def test_d4_prediction_is_exact_for_an_equivariant_identity_model():
    class IdentityLogits(torch.nn.Module):
        def forward(self, values):
            return values

    images = torch.arange(64, dtype=torch.float32).reshape(1, 1, 8, 8) / 8
    mean, disagreement = d4_predict(IdentityLogits(), images)
    assert torch.allclose(mean, torch.sigmoid(images))
    assert torch.allclose(disagreement, torch.zeros_like(disagreement), atol=1e-7)


def test_grouped_mean_weights_acquisitions_not_frames():
    assert grouped_mean([0.0, 1.0, 1.0], ["a", "b", "b"]) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        grouped_mean([], [])


def test_small_gap_suppression_preserves_large_masks_and_closes_small_ones():
    small = np.zeros((10, 10))
    small[:1, :2] = 0.9
    large = np.zeros((10, 10))
    large[:5, :5] = 0.9
    assert not suppress_small_gap(small, threshold=0.5, min_area_fraction=0.05).any()
    assert np.array_equal(
        suppress_small_gap(large, threshold=0.5, min_area_fraction=0.05),
        large,
    )
