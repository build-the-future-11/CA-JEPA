import hashlib

import numpy as np
import pytest
import torch
from PIL import Image

from ca_jepa.automated_forecast import AutomatedForecaster
from ca_jepa.lean_front import LeanFront
from ca_jepa.segmentation import CompactUNet


def test_checkpoint_hash_enforced_before_deserialization(tmp_path):
    path = tmp_path / "checkpoint.pt"
    path.write_bytes(b"invalid checkpoint")
    with pytest.raises(ValueError, match="Changed segmenter"):
        AutomatedForecaster(path, expected_sha256="0" * 64)


def test_blank_image_rejected_without_model_execution(tmp_path):
    path = tmp_path / "checkpoint.pt"
    torch.save({"model_config": {"base_channels": 4}, "image_size": 128,
                "model_state": CompactUNet(base_channels=4).state_dict()}, path)
    model = AutomatedForecaster(path, expected_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    result = model.predict([np.zeros((16, 16), np.uint8)] * 2, [0, 24], 48)
    assert result["status"] == "rejected" and len(result["errors"]) == 2
    assert result["prediction"] is None
    spike = np.zeros((128, 128), np.uint8)
    spike[50, 50] = 255
    result = model.predict([spike] * 2, [0, 24], 48)
    assert result["status"] == "rejected"
    assert all("after normalization" in e for e in result["errors"])
    high_depth = Image.fromarray(np.arange(256, dtype=np.uint16).reshape(16, 16) * 100)
    result = model.predict([high_depth] * 2, [0, 24], 48)
    assert result["status"] == "rejected" and all("bit depths" in e for e in result["errors"])
    for malformed in (np.zeros((0, 16), np.uint8), np.zeros((16, 16, 2), np.uint8),
                      np.zeros((16, 16, 5), np.uint8), np.zeros((16, 16, 4), np.uint8)):
        result = model.predict([malformed] * 2, [0, 24], 48)
        assert result["status"] == "rejected" and len(result["errors"]) == 2


def test_closed_accepted_prefix_is_valid_without_area_division(monkeypatch):
    model = AutomatedForecaster.__new__(AutomatedForecaster)
    model.front = LeanFront()
    model.checkpoint_sha256 = "a" * 64
    monkeypatch.setattr(model, "segment", lambda image: (np.zeros((256, 256), bool), {"accepted": True}))
    result = model.predict([None, None], [0, 24], 48)
    assert result["status"] == "issued_experimental"
    assert np.sum(result["prediction"]) == 0
    assert result["automatic_areas"] == [0., 0.]


def test_one_rejected_prefix_keeps_failure_explicit(monkeypatch):
    model = AutomatedForecaster.__new__(AutomatedForecaster)
    model.front = LeanFront()
    model.checkpoint_sha256 = "a" * 64
    monkeypatch.setattr(model, "segment", lambda image: (np.zeros((256, 256), bool),
                        {"accepted": image == 1, "reasons": ["uncertain"] if image != 1 else []}))
    result = model.predict([1, 0], [0, 24], 48)
    assert result["status"] == "rejected" and result["prediction"] is None
    with pytest.raises(ValueError):
        model.predict([1, 0], [24, 0], 48)
