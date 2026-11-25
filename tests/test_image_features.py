import io

import numpy as np
from PIL import Image

from ca_jepa.image_features import IMAGE_FEATURE_NAMES, extract_image_features


def test_image_features_are_finite_deterministic_and_spatial():
    array = np.zeros((16, 16), dtype=np.uint8)
    array[:, 8:] = 255
    buffer = io.BytesIO()
    Image.fromarray(array).save(buffer, format="PNG")
    first = extract_image_features(buffer.getvalue())
    second = extract_image_features(buffer.getvalue())
    assert first.shape == (len(IMAGE_FEATURE_NAMES),)
    assert np.array_equal(first, second)
    assert np.isfinite(first).all()
    assert first[IMAGE_FEATURE_NAMES.index("gradient_mean")] > 0
    assert first[IMAGE_FEATURE_NAMES.index("thumbnail_0_0")] < first[IMAGE_FEATURE_NAMES.index("thumbnail_0_3")]
