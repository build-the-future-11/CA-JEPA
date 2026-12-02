import hashlib
import json

import numpy as np
import pytest

from ca_jepa import bound_hybrid as hybrid


class NumericalStub:
    def predict(self, features, images, anchor):
        assert features.shape == (1, 36)
        return anchor


def prefix():
    masks = np.zeros((2, 256, 256), dtype=bool)
    masks[0, :, 32:224] = True
    masks[1, :, 64:192] = True
    return dict(masks=masks, areas=np.array([75., 50.]), times=np.array([0., 24.]), future=np.array(48.))


def manifest(tmp_path, entries=1):
    path = tmp_path / "input.npz"
    np.savez_compressed(path, **prefix())
    row = dict(case_id="one", input_path=path.name,
               input_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    value = dict(schema_version=1, contract=hybrid.CONTRACT, cases=[dict(row, case_id=str(i)) for i in range(entries)])
    source = tmp_path / "manifest.json"
    source.write_text(json.dumps(value))
    return source, value


def test_numerical_mapping_matches_retained_formula():
    # Independently stated causal history and extrapolation for a simple case.
    result = hybrid.numerical_features(np.array([100., 50.]))
    np.testing.assert_allclose(result[:13], np.linspace(1., .5, 13), atol=1e-14)
    np.testing.assert_allclose(result[-8:], [2., .5, -.5, -.5, 0., 0., 0., 2/13], atol=1e-14)


def test_prediction_preserves_equal_blend():
    values = hybrid.predict(prefix(), NumericalStub(), np.full(64, .2))
    np.testing.assert_allclose(values["hybrid"], .5 * (values["boundary"] + .2))
    assert values["boundary"].mean() == pytest.approx(.25)


@pytest.mark.parametrize("key,value", [
    ("target", np.zeros((8, 8))), ("numerical", np.zeros((8, 8))),
    ("times", np.array([0., 12.])), ("future", np.array(24.)),
    ("future", np.array([48.])), ("areas", np.array([0., 0.])),
    ("areas", np.array([100., np.nan])), ("masks", np.zeros((3, 256, 256))),
])
def test_invalid_or_outcome_bearing_inputs_rejected(key, value):
    data = prefix()
    data[key] = value
    with pytest.raises(ValueError):
        hybrid.predict(data, NumericalStub(), np.zeros(64))


def test_model_tampering_rejected(tmp_path):
    (tmp_path / "numerical_model.npz").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed frozen artifact"):
        hybrid.load_model(tmp_path)


@pytest.mark.parametrize("mutation", ["duplicates", "outcome", "traversal", "absolute", "empty"])
def test_manifest_rejects_leakage_and_ambiguous_identity(tmp_path, mutation):
    _, value = manifest(tmp_path)
    if mutation == "duplicates":
        value["cases"] *= 2
    elif mutation == "outcome":
        value["outcome"] = "sealed.json"
    elif mutation == "traversal":
        value["cases"][0]["input_path"] = "../input.npz"
    elif mutation == "absolute":
        value["cases"][0]["input_path"] = str(tmp_path / "input.npz")
    else:
        value["cases"] = []
    with pytest.raises(ValueError):
        hybrid.validate_manifest(value)


def test_partial_failure_is_retained_and_output_cannot_be_reused(tmp_path, monkeypatch):
    source, value = manifest(tmp_path, 2)
    value["cases"][1]["input_sha256"] = "0" * 64
    source.write_text(json.dumps(value))
    monkeypatch.setattr(hybrid, "load_model", lambda path: (NumericalStub(), np.zeros(64)))
    output = tmp_path / "issued"
    receipt = hybrid.issue_batch(source, tmp_path, output)
    assert receipt["status"] == "failed_completeness"
    assert [r["status"] for r in receipt["cases"]] == ["issued", "failed"]
    assert "Changed prefix input" in receipt["cases"][1]["error"]
    assert not receipt["protected_confirmation"]
    assert json.loads((output / "receipt.json").read_text()) == receipt
    with pytest.raises(FileExistsError):
        hybrid.issue_batch(source, tmp_path, output)


def test_bad_manifest_retains_failure_receipt(tmp_path):
    source = tmp_path / "manifest.json"
    source.write_text("{")
    result = hybrid.issue_batch(source, tmp_path, tmp_path / "failed")
    assert not result["complete"] and "error" in result
    assert result["status"] == "failed_input_contract"


def test_corrupt_archive_is_an_explicit_case_failure(tmp_path, monkeypatch):
    source, value = manifest(tmp_path)
    archive = tmp_path / "input.npz"
    archive.write_bytes(b"PK\x03\x04broken zip header")
    value["cases"][0]["input_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
    source.write_text(json.dumps(value))
    monkeypatch.setattr(hybrid, "load_model", lambda path: (NumericalStub(), np.zeros(64)))
    receipt = hybrid.issue_batch(source, tmp_path, tmp_path / "corrupt")
    assert receipt["status"] == "failed_completeness"
    assert receipt["cases"][0]["status"] == "failed"
    assert "BadZipFile" in receipt["cases"][0]["error"]
