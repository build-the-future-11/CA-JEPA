import ast
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "kaggle_p1_compute_pilot.py"
METADATA = ROOT / "configs" / "conference_ready" / "p1_kaggle_kernel_metadata.json"
EXPECTED_SHA256 = "9f1619650cba43bc8516df7ab8420698ada09f3dbbf97698a494756771f9b9c7"
EXPECTED_METADATA_SHA256 = "d60d4525d3c1323a08bb8761ac7ad00517998506c1a81bb3f5737be1de549d92"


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


def test_kaggle_p1_metadata_is_private_gpu_and_source_minimal():
    source = METADATA.read_bytes()
    metadata = json.loads(source)

    assert hashlib.sha256(source).hexdigest() == EXPECTED_METADATA_SHA256
    assert metadata["code_file"] == "pilot.py"
    assert metadata["is_private"] is True
    assert metadata["enable_gpu"] is True
    assert metadata["enable_internet"] is True
    for source_type in ("dataset_sources", "competition_sources", "kernel_sources"):
        assert metadata[source_type] == []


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


def test_kaggle_p1_launcher_exports_rebuild_semantics_before_training():
    source = SCRIPT.read_text()

    assert "def canonical_dataset_digest" in source
    assert '"semantic_dataset_sha256"' in source
    assert '"p1_dataset_rebuild_diagnostic.json"' in source
    assert source.index('stage = "diagnose_processed_data"') < source.index(
        'stage = "p1_compute_pilot"'
    )
