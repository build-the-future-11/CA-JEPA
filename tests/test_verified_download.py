import importlib.util
from pathlib import Path

import pytest


SCRIPT = Path(__file__).parents[1] / "scripts" / "download_verified_range.py"
SPEC = importlib.util.spec_from_file_location("download_verified_range", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_content_range_parser():
    assert MODULE.parse_content_range("bytes 0-7/19") == (0, 7, 19)
    with pytest.raises(ValueError, match="Invalid Content-Range"):
        MODULE.parse_content_range("0-7/19")


def test_digest(tmp_path: Path):
    target = tmp_path / "payload"
    target.write_bytes(b"abc")
    assert MODULE.digest(target, "md5") == "900150983cd24fb0d6963f7d28e17f72"
