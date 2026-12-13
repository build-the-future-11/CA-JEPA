from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import torch


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "audit_p3_pretraining_outputs.py"
SPEC = importlib.util.spec_from_file_location("audit_p3_pretraining_outputs", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_validate_run_accepts_hash_bound_checkpoints_and_history(tmp_path: Path) -> None:
    seed = 101
    slot = tmp_path / f"runs/seed-{seed}"
    attempt = slot / "attempt-001"
    run = attempt / "run"
    run.mkdir(parents=True)
    history = [
        {
            "epoch": epoch,
            "learning_rate": float(101 - epoch) / 100,
            "train_masked_mse": 1 / epoch,
            "validation_balanced_mse": 1 / epoch,
            "validation_group_mse": {"A2058": 1 / epoch, "G361": 1 / epoch},
        }
        for epoch in range(1, 101)
    ]
    write_json(run / "history.json", history)
    write_json(run / "protocol.json", {"data_sha256": "data"})
    checkpoint = {
        "data_sha256": "data",
        "decoder_state": {"weight": torch.ones(1)},
        "encoder_state": {"weight": torch.ones(1)},
        "epoch": 100,
        "optimizer_state": {},
        "seed": seed,
        "validation_balanced_mse": 0.01,
    }
    torch.save(checkpoint, run / "best.pt")
    torch.save(checkpoint, run / "last.pt")
    write_json(
        run / "receipt.json",
        {
            "status": "completed",
            "seed": seed,
            "epochs": 100,
            "selected_epoch": 100,
            "selected_validation_balanced_mse": 0.01,
            "seconds": 1.0,
            "best_checkpoint_sha256": sha256(run / "best.pt"),
            "last_checkpoint_sha256": sha256(run / "last.pt"),
        },
    )
    (attempt / "stdout.log").write_text("ok\n")
    (attempt / "stderr.log").write_text("")
    write_json(
        attempt / "result.json",
        {
            "status": "passed",
            "returncode": 0,
            "slot_id": f"seed-{seed}",
            "attempt": 1,
            "stdout_sha256": sha256(attempt / "stdout.log"),
            "stderr_sha256": sha256(attempt / "stderr.log"),
        },
    )
    write_json(
        slot / "completion.json",
        {"status": "passed", "selected_attempt": 1, "result_sha256": sha256(attempt / "result.json")},
    )

    result = MODULE.validate_run(tmp_path, seed)

    assert result["selected_epoch"] == 100
    assert result["selected_validation_balanced_mse"] == 0.01
