import importlib.util
from pathlib import Path

from ca_jepa.external_data import validate_manifest


SCRIPT = Path(__file__).parents[1] / "scripts" / "build_huvec_skov3_admission.py"
SPEC = importlib.util.spec_from_file_location("build_huvec_skov3_admission", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def mapping_row(**updates):
    row = {
        "arquivo_b": "frame.png",
        "linha_celular": "HUVEC",
        "timepoint_h": "0",
        "group_key": "batch||control||A1",
        "split_key": "batch||control||A1",
        "lote": "batch",
        "tratamento": "control",
        "excluida": "",
        "partition": "train",
    }
    row.update(updates)
    return row


def test_manifest_uses_deposited_super_key_for_split_integrity():
    mapping = [
        mapping_row(split_key="SHARED__A1"),
        mapping_row(
            arquivo_b="frame-1.png",
            timepoint_h="8",
            group_key="other-batch||control||A1",
            split_key="SHARED__A1",
            partition="test",
        ),
    ]
    hashes = {
        MODULE.image_member(mapping[0]): "a" * 64,
        MODULE.image_member(mapping[1]): "b" * 64,
    }
    manifest = MODULE.build_manifest_rows(mapping, hashes, "dataset.zip")
    assert manifest[1]["well_id"] == "SHARED__A1"
    result = validate_manifest(manifest)
    assert result["status"] == "rejected"
    assert "well_split_leakage" in {item["code"] for item in result["errors"]}


def test_endpoint_join_is_explicit_and_fail_closed():
    mapping = [mapping_row(arquivo_b="test.png", partition="test")]
    hashes = {MODULE.image_member(mapping[0]): "a" * 64}
    manifest = MODULE.build_manifest_rows(mapping, hashes, "dataset.zip")
    closure = [
        {
            "series_key": "series",
            "cell_line": "HUVEC",
            "analysis_unit": "well",
            "campo": "1",
            "timepoint_h": "0",
            "area_pct": "20.0",
            "closure_fraction": "0.0",
            "analisavel": "sim",
        }
    ]
    areas = [
        {
            "series_key": "series",
            "campo": "1",
            "timepoint_h": "0",
            "area_pct_final": "20.0",
            "whst_input_file": "measure.tiff",
        }
    ]
    triage = [{"whst_input_file": "measure.tiff", "test_image": "test.png"}]
    joined = MODULE.join_endpoint_rows(closure, areas, triage, mapping, manifest)
    assert joined[0]["join_status"] == "joined"
    assert joined[0]["image_sha256"] == "a" * 64

    rejected = MODULE.join_endpoint_rows(closure, areas + areas, triage, mapping, manifest)
    assert rejected[0]["join_status"] == "rejected"
    assert rejected[0]["join_detail"] == "measurement_candidates=2"


def test_forecast_eligibility_requires_joined_images_at_every_timepoint():
    rows = []
    for timepoint in (0, 8, 12, 24):
        rows.append(
            {
                "series_key": "complete",
                "analysis_unit": "well-1",
                "cell_line": "HUVEC",
                "timepoint_h": str(timepoint),
                "analyzable": "sim",
                "join_status": "joined",
            }
        )
        rows.append(
            {
                "series_key": "broken",
                "analysis_unit": "well-2",
                "cell_line": "HUVEC",
                "timepoint_h": str(timepoint),
                "analyzable": "sim",
                "join_status": "rejected" if timepoint == 0 else "joined",
            }
        )
    eligible = MODULE.forecast_eligibility(rows)["huvec_prefix_0_8_12_target_24"]
    assert eligible["series"] == eligible["analysis_units"] == 1
    assert eligible["series_keys"] == ["complete"]
