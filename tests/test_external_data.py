from pathlib import Path

import pytest

from ca_jepa.external_data import CANONICAL_FIELDS, read_manifest, validate_manifest, write_manifest


def row(**updates):
    base = {field: "" for field in CANONICAL_FIELDS}
    base.update(
        dataset_id="external",
        experiment_id="experiment-1",
        plate_id="plate-1",
        well_id="A01",
        field_id="field-1",
        movie_id="movie-1",
        frame_id="frame-0",
        timestamp_hours="0",
        image_path="images/frame-0.tif",
        image_sha256="a" * 64,
        quality_flag="accepted",
        split="train",
    )
    base.update(updates)
    return base


def test_manifest_roundtrip_and_admission(tmp_path: Path):
    path = tmp_path / "manifest.csv"
    rows = [row(), row(frame_id="frame-1", timestamp_hours="1", image_path="images/frame-1.tif", image_sha256="b" * 64)]
    write_manifest(path, rows)
    loaded = read_manifest(path)
    result = validate_manifest(loaded)
    assert result["status"] == "admissible"
    assert result["movies"] == result["wells"] == 1


def test_well_split_leakage_is_rejected():
    rows = [row(), row(movie_id="movie-2", frame_id="frame-1", timestamp_hours="1", image_path="other.tif", image_sha256="b" * 64, split="test")]
    result = validate_manifest(rows)
    assert result["status"] == "rejected"
    assert "well_split_leakage" in {item["code"] for item in result["errors"]}


def test_duplicate_content_and_invalid_time_are_rejected():
    rows = [row(), row(movie_id="movie-2", well_id="A02", frame_id="frame-1", timestamp_hours="nan", image_path="other.tif")]
    result = validate_manifest(rows)
    codes = {item["code"] for item in result["errors"]}
    assert {"duplicate_image_content", "invalid_timestamp"} <= codes


def test_schema_mismatch_is_explicit(tmp_path: Path):
    path = tmp_path / "bad.csv"
    path.write_text("dataset_id,unexpected\nvalue,x\n")
    with pytest.raises(ValueError, match="schema mismatch"):
        read_manifest(path)
