import importlib.util
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "audit_huvec_skov3_metadata.py"
SPEC = importlib.util.spec_from_file_location("audit_huvec_skov3_metadata", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_audit_detects_partition_leakage_and_counts_forecast_units():
    mapping = [
        {"excluida": "", "partition": "train", "linha_celular": "HUVEC", "timepoint_h": "0", "split_key": "unit-1"},
        {"excluida": "", "partition": "test", "linha_celular": "HUVEC", "timepoint_h": "24", "split_key": "unit-1"},
    ]
    closure = [
        {"analisavel": "sim", "series_key": "series-1", "cell_line": "HUVEC", "analysis_unit": "well-1", "timepoint_h": str(time)}
        for time in (0, 8, 12, 24)
    ]
    result = MODULE.audit(mapping, closure)
    assert not result["admission"]["segmentation_split_integrity"]
    eligible = result["reference_endpoint"]["forecast_task_eligibility"]["huvec_prefix_0_8_12_target_24"]
    assert eligible["series"] == eligible["analysis_units"] == 1
