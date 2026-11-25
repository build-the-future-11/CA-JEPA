import importlib.util
import io
import tarfile
from pathlib import Path
import numpy as np
import pytest
from PIL import Image
from scipy.io import savemat

spec = importlib.util.spec_from_file_location("prepare_public", Path(__file__).parents[1]/"scripts/prepare_public_data.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


@pytest.mark.parametrize("clock,bad_metadata", [("metadata", False), ("index", True)])
def test_public_parser_masks_bad_image_and_absent_label(tmp_path, clock, bad_metadata):
    path = tmp_path/"example.tar.gz"
    with tarfile.open(path, "w:gz") as archive:
        def put(name, data):
            member = tarfile.TarInfo(name)
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))
        data = io.BytesIO()
        savemat(data, {"pixelSize": 1.24, "timePerFrame": 14.5, "maxTime": 3})
        put("example/experimentParams.mat", b"not matlab metadata" if bad_metadata else data.getvalue())
        for i in range(3):
            data = io.BytesIO()
            Image.fromarray(np.full((8, 8), 127, np.uint8)).save(data, format="TIFF")
            put(f"example/images/{i:03d}.tif", data.getvalue() if i != 1 else b"bad tif")
        for i in (0, 1):
            data = io.BytesIO()
            roi = np.ones((8, 8), np.uint8)
            roi[3:5] = 0
            savemat(data, {"ROI": roi})
            put(f"example/ROI/{i:03d}_roi.mat", data.getvalue())
    trajectory, audit = module.convert(path, {"sample_id": "MDCK_cell-line_Control", "url": "https://example.org/source"}, 8, clock)
    np.testing.assert_array_equal(trajectory.image_mask, [1, 0, 1])
    np.testing.assert_array_equal(trajectory.target_mask, [1, 1, 0])
    assert trajectory.target[0] == 1
    assert audit["first_frame_index"] == 0
    assert len(audit["corrupt_images"]) == 1
    assert abs(trajectory.times[1]-(1 if clock=="index" else 14.5/60)) < 1e-6
    assert bool(audit["metadata_errors"]) == bad_metadata
