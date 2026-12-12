from __future__ import annotations

import json
import sys
import tarfile
from pathlib import Path

import pytest

from ca_jepa.study_runtime import freeze_study, package_study, reconcile_study, run_matrix


def write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value))


def specification(source: str, matrix: list[dict[str, object]]) -> dict[str, object]:
    return {
        "schema_version": 1,
        "study_id": "test-study",
        "project": "P0",
        "protocol": {"primary": "runner integrity"},
        "sources": [source],
        "data": [],
        "matrix": matrix,
    }


def test_freeze_refuses_overwrite_and_source_mutation(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    source = root / "source.txt"
    source.write_text("frozen")
    spec = root / "spec.json"
    write(spec, specification("source.txt", []))
    study = root / "study"

    receipt = freeze_study(spec, study, root)

    assert receipt["status"] == "frozen"
    assert json.loads((study / "source_manifest.json").read_text())["source.txt"]
    with pytest.raises(FileExistsError):
        freeze_study(spec, study, root)
    source.write_text("changed")
    with pytest.raises(ValueError, match="Frozen input verification failed"):
        run_matrix(study, root)


def test_duplicate_slot_is_rejected_before_output_creation(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "source.txt").write_text("source")
    slot = {"slot_id": "same", "command": [sys.executable, "-c", "print('ok')"]}
    spec = root / "spec.json"
    write(spec, specification("source.txt", [slot, slot]))
    study = root / "study"

    with pytest.raises(ValueError, match="Duplicate slot_id"):
        freeze_study(spec, study, root)
    assert not study.exists()


def test_successful_matrix_reconciles_and_packages(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "source.txt").write_text("source")
    spec = root / "spec.json"
    write(
        spec,
        specification(
            "source.txt",
            [
                {
                    "slot_id": "seed-11",
                    "command": [
                        sys.executable,
                        "-c",
                        "from pathlib import Path; Path(r'{attempt_dir}/prediction.txt').write_text('prediction')",
                    ],
                },
                {"slot_id": "seed-23", "command": [sys.executable, "-c", "print('second')"]},
            ],
        ),
    )
    study = root / "study"
    freeze_study(spec, study, root)

    results = run_matrix(study, root, max_workers=2)
    reconciliation = reconcile_study(study, root)
    archive = root / "package.tar.gz"
    receipt = package_study(study, archive, root)

    assert [result["status"] for result in results] == ["passed", "passed"]
    assert reconciliation["status"] == "complete"
    assert receipt["status"] == "packaged"
    assert archive.is_file()
    with tarfile.open(archive) as package:
        assert f"{study.name}/protocol.json" in package.getnames()


def test_failed_attempt_is_retained_and_not_silently_retried(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "source.txt").write_text("source")
    spec = root / "spec.json"
    write(
        spec,
        specification(
            "source.txt",
            [{"slot_id": "failure", "command": [sys.executable, "-c", "raise SystemExit(7)"]}],
        ),
    )
    study = root / "study"
    freeze_study(spec, study, root)

    first = run_matrix(study, root)
    second = run_matrix(study, root)
    reconciliation = reconcile_study(study, root)

    assert first[0]["status"] == "failed"
    assert second[0]["status"] == "blocked_failed_attempt"
    assert reconciliation["status"] == "incomplete"
    assert (study / "runs/failure/attempt-001/failure.json").is_file()
    assert not (study / "runs/failure/attempt-002").exists()
    with pytest.raises(RuntimeError, match="incomplete"):
        package_study(study, root / "bad.tar.gz", root)


def test_reconciliation_rejects_changed_success_transcript(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "source.txt").write_text("source")
    spec = root / "spec.json"
    write(
        spec,
        specification(
            "source.txt",
            [{"slot_id": "seed-11", "command": [sys.executable, "-c", "print('original')"]}],
        ),
    )
    study = root / "study"
    freeze_study(spec, study, root)
    run_matrix(study, root)
    stdout = study / "runs/seed-11/attempt-001/stdout.log"
    stdout.write_text("changed\n")

    reconciliation = reconcile_study(study, root)

    assert reconciliation["status"] == "incomplete"
    assert reconciliation["completed_slots"] == 0
    assert reconciliation["incomplete"] == [{"slot_id": "seed-11", "reason": "changed stdout transcript"}]
