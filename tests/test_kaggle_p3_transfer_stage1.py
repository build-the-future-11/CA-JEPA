import ast
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "kaggle_p3_transfer_stage1.py"
METADATA = (
    ROOT
    / "configs"
    / "conference_ready"
    / "p3_transfer_stage1_kaggle_metadata.json"
)
EXPECTED_SHA256 = "98609ee35eaaf93e9099ce6044fb22b98bae6307576c40732f097d3f115d0fe2"
EXPECTED_METADATA_SHA256 = (
    "6864ec48449f1980ab22ccfba048b0a68db09989acb66bfed800959f16070807"
)


def _assignment(name: str) -> ast.AST:
    tree = ast.parse(SCRIPT.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            if any(
                isinstance(target, ast.Name) and target.id == name
                for target in node.targets
            ):
                return node.value
    raise AssertionError(f"missing assignment: {name}")


def test_launcher_is_reviewed_and_bound_to_the_authorized_commit():
    source = SCRIPT.read_bytes()
    text = source.decode()

    assert hashlib.sha256(source).hexdigest() == EXPECTED_SHA256
    assert ast.literal_eval(_assignment("EXPECTED_COMMIT")) == (
        "4f0607c0432c073cea28d1242666713453378291"
    )
    assert "def validate_expected_commit" in text
    assert "P3 external dispatch is not authorized" in text
    assert text.index("expected_commit = validate_expected_commit()") < text.index(
        "PROJECT.mkdir()"
    )


def test_metadata_is_private_gpu_and_binds_both_exact_inputs():
    source = METADATA.read_bytes()
    metadata = json.loads(source)

    assert hashlib.sha256(source).hexdigest() == EXPECTED_METADATA_SHA256
    assert metadata["code_file"] == "transfer.py"
    assert metadata["is_private"] is True
    assert metadata["enable_gpu"] is True
    assert metadata["enable_internet"] is True
    assert metadata["dataset_sources"] == [
        "ryangomez010/ca-jepa-p1-frozen-processed-cache-20261213"
    ]
    assert metadata["kernel_sources"] == [
        "ryangomez010/ca-jepa-p3-five-seed-training-20261207"
    ]


def test_launcher_binds_exact_protocol_runner_and_five_checkpoints():
    source = SCRIPT.read_text()

    assert ast.literal_eval(_assignment("EXPECTED_PROTOCOL_SHA256")) == (
        "9487d9dd1edfc694c12dd1cb1c852be2f5e6fcc944b0a4d646167bd51b085539"
    )
    assert ast.literal_eval(_assignment("EXPECTED_RUNNER_SHA256")) == (
        "331c5be14bdde10345f2109fb694ad6f708327964c4d0f2fcffc018afe02a805"
    )
    assert "def discover_checkpoint_sources" in source
    assert 'root.rglob("best.pt")' in source
    assert "if len(bindings) != 5" in source
    assert '"installed_checkpoint_count": len(installed)' in source
    assert source.index('stage = "install_pretraining_checkpoints"') < source.index(
        'stage = "p3_transfer_slot"'
    )


def test_launcher_discovers_the_one_hash_bound_dataset_mount():
    source = SCRIPT.read_text()

    assert "def kaggle_input_inventory" in source
    assert "def discover_bound_dataset" in source
    assert 'root.rglob("manifest.json")' in source
    assert "file_sha256(manifest) == EXPECTED_MANIFEST_SHA256" in source
    assert "if len(candidates) != 1" in source
    assert source.index('stage = "discover_frozen_dataset"') < source.index(
        'stage = "verify_frozen_dataset"'
    )
    assert '"mounted_directory": str(directory)' in source


def test_launcher_runs_only_the_first_frozen_slot_and_never_selects_policy():
    source = SCRIPT.read_text()

    assert ast.literal_eval(_assignment("SLOT_ID")) == (
        "outer-0-frozen-pre-101-forecast-11"
    )
    assert '"--device",\n            "cuda"' in source
    assert '"--precision",\n            "bf16"' in source
    assert '"completed_final_slots": 1' in source
    assert '"completed_shadow_fits": 3' in source
    assert '"policy_selection_completed": False' in source
    assert "--reconcile-only" not in source


def test_launcher_preserves_outputs_and_reports_uncertain_outer_opening():
    source = SCRIPT.read_text()

    assert "def observed_outer_test_state" in source
    assert "return False if values else None" in source
    assert '"outer_test_outcomes_opened": observed_outer_test_state(OUTPUT, stage)' in source
    assert "shutil.move(str(OUTPUT), str(exported_output))" in source
    assert "shutil.rmtree(PROJECT)" in source
