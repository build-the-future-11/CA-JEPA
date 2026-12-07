import pytest
import torch

from ca_jepa.segmentation import CompactUNet, DeepLabV3PlusR18, UNetGN16, segmentation_loss


@pytest.mark.parametrize(
    "model",
    [
        CompactUNet(base_channels=8),
        UNetGN16(),
        DeepLabV3PlusR18(pretrained=False),
    ],
)
def test_segmentation_architecture_forward_backward_is_finite(model):
    torch.manual_seed(20261207)
    images = torch.rand(2, 1, 64, 64)
    targets = torch.zeros_like(images)
    targets[:, :, 16:48, 20:44] = 1
    logits = model(images)
    loss = segmentation_loss(logits, targets)
    loss.backward()

    assert logits.shape == targets.shape
    assert torch.isfinite(logits).all()
    assert torch.isfinite(loss)
    assert sum(parameter.numel() for parameter in model.parameters()) > 0
    assert all(parameter.grad is None or torch.isfinite(parameter.grad).all() for parameter in model.parameters())


def test_deeplab_contract_is_single_channel_and_output_stride_16():
    model = DeepLabV3PlusR18(pretrained=False)
    assert model.stem[0].in_channels == 1
    assert model.layer4[0].conv1.stride == (1, 1)
    assert model.layer4[0].downsample[0].stride == (1, 1)
    with pytest.raises(ValueError, match="one microscopy channel"):
        DeepLabV3PlusR18(input_channels=2)
