import pytest
import torch

from scripts.pretrain_microscopy_v2 import learning_rate_multiplier, masked_mse


def test_masked_mse_scores_only_hidden_blocks() -> None:
    predicted = torch.tensor([[[[3.0, 4.0]]]])
    target = torch.tensor([[[[1.0, 1.0]]]])
    masked = torch.tensor([[[[1.0, 0.0]]]])

    assert masked_mse(predicted, target, masked).item() == 4.0


def test_cosine_schedule_has_warmup_and_zero_endpoint() -> None:
    assert learning_rate_multiplier(0, 10, 100) == pytest.approx(0.1)
    assert learning_rate_multiplier(9, 10, 100) == pytest.approx(1.0)
    assert learning_rate_multiplier(99, 10, 100) == pytest.approx(0.0, abs=1e-12)
