import ast
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "kaggle_p1_compute_pilot.py"
METADATA = ROOT / "configs" / "conference_ready" / "p1_kaggle_kernel_metadata.json"
EXPECTED_SHA256 = "dbb2958069d7a2aa095646ee6cd71c5fe4b15c47a514cf9eebfcb4001922499d"
EXPECTED_METADATA_SHA256 = "64611651da5919d25c2a232d80fe62ec5e343aab37deabc5998a8cc839babf52"


def _assignment(name: str) -> ast.AST:
    tree = ast.parse(SCRIPT.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            if any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
                return node.value
    raise AssertionError(f"missing assignment: {name}")


def test_kaggle_p1_launcher_is_the_reviewed_submission_source():
    source = SCRIPT.read_bytes()

    assert hashlib.sha256(source).hexdigest() == EXPECTED_SHA256
    assert ast.literal_eval(_assignment("EXPECTED_COMMIT")) == (
        "fed3c1a5a96ba568d6e8a9dca3d3c11767a83983"
    )


def test_kaggle_p1_metadata_is_private_gpu_and_exact_cache_bound():
    source = METADATA.read_bytes()
    metadata = json.loads(source)

    assert hashlib.sha256(source).hexdigest() == EXPECTED_METADATA_SHA256
    assert metadata["code_file"] == "pilot.py"
    assert metadata["is_private"] is True
    assert metadata["enable_gpu"] is True
    assert metadata["enable_internet"] is True
    assert metadata["dataset_sources"] == [
        "ryangomez010/ca-jepa-p1-frozen-processed-cache-20261213"
    ]
    assert metadata["competition_sources"] == []
    assert metadata["kernel_sources"] == []


def test_kaggle_p1_launcher_keeps_canonical_output_inside_checkout():
    output = _assignment("OUTPUT")

    assert isinstance(output, ast.BinOp)
    assert isinstance(output.op, ast.Div)
    assert isinstance(output.left, ast.Name) and output.left.id == "PROJECT"
    assert isinstance(output.right, ast.Name) and output.right.id == "OUTPUT_RELATIVE"


def test_kaggle_p1_launcher_is_fail_closed_and_outcome_blind():
    source = SCRIPT.read_text()

    assert '"--device",\n            "cuda"' in source
    assert '"--precision",\n            "bf16"' in source
    assert '"outer_test_outcomes_opened": False' in source
    assert 'raise RuntimeError("Kaggle did not allocate CUDA; refusing CPU fallback")' in source
    assert "shutil.move(str(OUTPUT), str(exported_output))" in source
    assert "shutil.rmtree(PROJECT)" in source
    assert ".relative_to(ROOT)" not in source


def test_kaggle_p1_launcher_verifies_frozen_bytes_before_training():
    source = SCRIPT.read_text()

    assert "def verify_bound_dataset" in source
    assert "EXPECTED_MANIFEST_SHA256" in source
    assert '"all_manifest_file_hashes_match": True' in source
    assert '"p1_bound_input_verification.json"' in source
    assert "processed_data.symlink_to(FROZEN_DATASET" in source
    assert source.index('stage = "verify_frozen_dataset"') < source.index(
        'stage = "p1_compute_pilot"'
    )
