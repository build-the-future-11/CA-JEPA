import copy
import pytest

from ca_jepa.work_ledger import audit_ledger


def ledger(tmp_path):
    (tmp_path / "evidence.txt").write_text("actual evidence")
    return {"research_complete": False, "counts": {"DONE": 1, "OPEN": 1}, "items": [
        {"id": "A01", "status": "DONE", "priority": "P0", "section": "A", "task": "Implemented",
         "completion_criterion": "Verified", "evidence": "evidence.txt", "depends_on": ""},
        {"id": "A02", "status": "OPEN", "priority": "P0", "section": "A", "task": "Evaluate",
         "completion_criterion": "Evaluate on real data", "evidence": "", "depends_on": "A01"}]}


def test_audit_binds_evidence_without_promoting_open_work(tmp_path):
    value = ledger(tmp_path)
    original = copy.deepcopy(value)
    result = audit_ledger(value, tmp_path)
    assert result["status"] == "passed" and value == original
    assert result["remaining_work"][0]["id"] == "A02"
    old_hash = result["evidence_sha256"]["evidence.txt"]
    (tmp_path / "evidence.txt").write_text("changed evidence")
    assert audit_ledger(value, tmp_path)["evidence_sha256"]["evidence.txt"] != old_hash


def test_cycles_unknown_dependencies_and_false_completion_fail(tmp_path):
    value = ledger(tmp_path)
    value["research_complete"] = True
    value["items"][0]["depends_on"] = "A02; Z99"
    result = audit_ledger(value, tmp_path)
    assert result["status"] == "failed"
    assert any("cycle" in error for error in result["errors"])
    assert any("unknown dependency" in error for error in result["errors"])
    assert any("unfinished work" in error for error in result["errors"])


def test_evidence_escape_missing_files_and_count_drift_fail(tmp_path):
    value = ledger(tmp_path)
    value["items"][0]["evidence"] = "../elsewhere.txt"
    value["counts"]["DONE"] = 9
    result = audit_ledger(value, tmp_path)
    assert any("escapes" in error for error in result["errors"])
    assert any("counts" in error for error in result["errors"])
    value["items"][0]["evidence"] = "missing.txt"
    assert any("missing evidence" in error for error in audit_ledger(value, tmp_path)["errors"])


def test_done_requires_evidence_and_unique_ids(tmp_path):
    value = ledger(tmp_path)
    value["items"][0]["evidence"] = ""
    value["items"][1]["id"] = "A01"
    result = audit_ledger(value, tmp_path)
    assert any("requires an evidence" in error for error in result["errors"])
    assert "Duplicate task IDs" in result["errors"]


@pytest.mark.parametrize("payload", [None, [], {}, {"items": []}, {"items": "bad"},
                                     {"items": [None]}, {"items": [{}]}, {"items": [{"id": []}]}])
def test_malformed_or_empty_ledger_never_passes_or_crashes(tmp_path, payload):
    result = audit_ledger(payload, tmp_path)
    assert result["status"] == "failed"
    assert result["errors"]


@pytest.mark.parametrize("field,value", [("status", []), ("evidence", []), ("evidence", "\0"), ("depends_on", [])])
def test_wrong_field_types_return_a_failed_receipt(tmp_path, field, value):
    payload = ledger(tmp_path)
    payload["items"][0][field] = value
    assert audit_ledger(payload, tmp_path)["status"] == "failed"


def test_empty_ledger_cannot_certify_research_complete(tmp_path):
    payload = {"items": [], "counts": {}, "research_complete": True}
    assert audit_ledger(payload, tmp_path)["status"] == "failed"


def test_completion_flag_requires_boolean(tmp_path):
    payload = ledger(tmp_path)
    payload["research_complete"] = "false"
    assert audit_ledger(payload, tmp_path)["status"] == "failed"
