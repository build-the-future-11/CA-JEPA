"""Raw-image to occupancy forecasting for exploratory scratch-assay research."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from .boundary_forecast import coarse_occupancy
from .lean_front import LeanFront, validate_prefix
from .segmentation import CompactUNet, d4_predict, mask_quality_gate, normalize_microscopy, suppress_small_gap


class AutomatedForecaster:
    """A compact frozen segmenter, explicit QC, and a two-parameter causal front.

    This class provides point forecasts, not calibrated uncertainty or a model
    promotion. No target arrays, reference areas, or future images are accepted.
    """

    def __init__(self, checkpoint_path, *, expected_sha256, damping=1., geometry_weight=1.):
        path = Path(checkpoint_path)
        payload = path.read_bytes()
        self.checkpoint_sha256 = hashlib.sha256(payload).hexdigest()
        if self.checkpoint_sha256 != expected_sha256:
            raise ValueError("Changed segmenter checkpoint")
        import io
        self.checkpoint = torch.load(io.BytesIO(payload), map_location="cpu", weights_only=True)
        self.model = CompactUNet(**self.checkpoint["model_config"])
        self.model.load_state_dict(self.checkpoint["model_state"], strict=True)
        self.model.eval()
        self.front = LeanFront(damping, geometry_weight)

    def segment(self, image):
        if not isinstance(image, Image.Image):
            array = np.asarray(image)
            if (array.dtype != np.uint8 or array.ndim not in (2, 3)
                    or not array.size or (array.ndim == 3 and array.shape[2] not in (3, 4))):
                raise ValueError("Raw arrays must be nonempty uint8 grayscale, RGB or opaque RGBA")
            image = Image.fromarray(array)
        if image.mode not in ("L", "RGB", "RGBA"):
            raise ValueError("Only 8-bit grayscale/RGB inputs are admitted; do not silently clip other bit depths")
        if min(image.size) < 1:
            raise ValueError("Empty image contains no usable boundary information")
        if image.mode == "RGBA" and image.getchannel("A").getextrema() != (255, 255):
            raise ValueError("Transparent pixels have no defined microscopy intensity")
        gray = image.convert("L")
        low, high = gray.getextrema()
        if high == low:
            raise ValueError("Constant image contains no usable boundary information")
        side = self.checkpoint["image_size"]
        resized = gray.resize((side, side), Image.Resampling.BILINEAR)
        normalized = normalize_microscopy(np.asarray(resized))
        if float(normalized.max()) == float(normalized.min()):
            raise ValueError("Image has no usable contrast after normalization")
        tensor = torch.from_numpy(normalized)[None, None]
        with torch.inference_mode():
            probability, disagreement = d4_predict(self.model, tensor)
        raw = probability[0, 0].numpy()
        processed = suppress_small_gap(raw, threshold=self.checkpoint["threshold"],
                                      min_area_fraction=self.checkpoint["postprocessing"]["min_gap_area_fraction"])
        quality = mask_quality_gate(processed, threshold=self.checkpoint["threshold"],
                                   disagreement=disagreement[0, 0].numpy(), **self.checkpoint["quality"])
        quality["raw_uncertain_fraction"] = float(np.mean(np.abs(raw - self.checkpoint["threshold"]) <= .1))
        quality["small_gap_suppressed"] = bool(np.any(raw != processed))
        mask_image = Image.fromarray(np.uint8(processed >= self.checkpoint["threshold"]) * 255)
        mask = np.asarray(mask_image.resize((256, 256), Image.Resampling.NEAREST)) > 127
        return mask, quality

    def predict(self, images, times, future):
        if len(images) != 2:
            raise ValueError("Exactly two causal raw images required")
        # Validate clock before invoking the image model; do not waste compute
        # or manufacture a forecast for a malformed request.
        validate_prefix(np.zeros((2, 1, 1), bool), [0, 0], times, future)
        masks, quality, errors = [], [], []
        for index, image in enumerate(images):
            try:
                mask, qc = self.segment(image)
                masks.append(mask)
                quality.append(qc)
                if not qc["accepted"]:
                    errors.append(f"prefix_{index}: " + ",".join(qc["reasons"]))
            except (ValueError, OSError) as error:
                errors.append(f"prefix_{index}: {error}")
                quality.append({"accepted": False, "reasons": [str(error)]})
        result = {"status": "rejected" if errors else "issued_experimental", "errors": errors,
                  "prefix_quality": quality, "checkpoint_sha256": self.checkpoint_sha256,
                  "damping": self.front.damping, "geometry_weight": self.front.geometry_weight,
                  "prediction": None, "automatic_areas": None, "protected_confirmation": False}
        if errors:
            return result
        mask_array = np.stack(masks)
        areas = mask_array.mean((1, 2)) * 100
        result["automatic_areas"] = areas.tolist()
        result["prediction"] = coarse_occupancy(self.front.predict(mask_array, areas, times, future)).tolist()
        return result
