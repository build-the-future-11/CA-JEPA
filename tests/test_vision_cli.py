import sys

import torch

from ca_jepa import cli
from ca_jepa.data import make_synthetic
from ca_jepa.vision_baselines import ConvLSTMForecaster


def batch():
    return {
        "images": torch.rand(2, 3, 1, 16, 16),
        "image_mask": torch.tensor([[True, True, True], [False, False, False]]),
        "times": torch.tensor([[0.0, 1.0, 2.0], [0.0, 1.0, 2.0]]),
        "cutoff": torch.tensor([2.0, 2.0]),
        "future_times": torch.tensor([[3.0, 4.0], [3.0, 4.0]]),
        "metadata": torch.zeros(2, 3),
    }


def test_convlstm_forecaster_respects_availability_and_shapes():
    output = ConvLSTMForecaster(width=4)(batch())
    assert output["mu"].shape == output["sigma"].shape == output["weights"].shape == (2, 2, 1)
    assert output["failure"].tolist() == [False, True]
    assert torch.all(output["weights"][1] == 0)
    assert torch.all(output["sigma"] > 0)


def test_convlstm_forecaster_rejects_future_observations():
    invalid = batch()
    invalid["cutoff"] = torch.tensor([1.0, 2.0])
    try:
        ConvLSTMForecaster(width=4)(invalid)
    except ValueError as error:
        assert "prefix cutoff" in str(error)
    else:
        raise AssertionError("Expected a future-prefix violation")


def test_cli_digests_are_stable_and_content_sensitive():
    trajectories = make_synthetic(n_groups=2, n_frames=4, image_size=8, seed=4)
    first = cli.trajectory_digest(trajectories)
    assert first == cli.trajectory_digest(list(reversed(trajectories)))
    trajectories[0].target[0] += 1
    assert cli.trajectory_digest(trajectories) != first
    assert len(cli.source_digest()) == 64


def test_cli_main_routes_suite(monkeypatch):
    observed = {}

    def fake_run(args):
        observed["config"] = args.config
        observed["output"] = args.output
        return 7

    monkeypatch.setattr(cli, "run_suite", fake_run)
    monkeypatch.setattr(sys, "argv", ["ca-jepa", "suite", "--config", "config.yaml", "--output", "out"])
    assert cli.main() == 7
    assert observed == {"config": "config.yaml", "output": "out"}
