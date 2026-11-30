"""Fail-closed application custody guard; no outcome reads or numerical imports."""
import hashlib
import json
import os
from pathlib import Path
import re

CONSUMPTION_DIR = Path(__file__).resolve().parents[2] / "data_registry" / "confirmation_consumption"


def _write_marker(path, payload):
    with path.open("x") as stream:
        json.dump(payload, stream, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())


def claim_consumption(cohort_id, outcome_sha256, protocol_sha256):
    if not isinstance(cohort_id, str) or not cohort_id.strip():
        raise ValueError("Nonempty cohort identity required")
    for value in [outcome_sha256, protocol_sha256]:
        if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
            raise ValueError("Canonical SHA256 digest required")
    root = CONSUMPTION_DIR
    root.mkdir(parents=True, exist_ok=True)
    # Registry belongs to the application, never to a movable protocol folder.
    # Both keys prevent changing a cohort name to reuse the same outcome bytes.
    cohort = root / ("cohort_" + hashlib.sha256(cohort_id.encode()).hexdigest() + ".json")
    outcome = root / ("outcome_" + outcome_sha256 + ".json")
    lock = root / "active_claim.lock"
    lock.mkdir()  # A concurrent or interrupted claim refuses automatic retry.
    release_lock = False
    try:
        if cohort.exists() or outcome.exists():
            # No write was attempted. The existing marker is already the
            # fail-closed record for this cohort or outcome, so release only
            # the transient lock created by this rejected duplicate request.
            release_lock = True
            raise FileExistsError("Cohort or sealed outcome was already consumed")
        payload = {
            "status": "consumed_before_outcome_read",
            "cohort_id": cohort_id,
            "outcome_sha256": outcome_sha256,
            "protocol_sha256": protocol_sha256,
        }
        # If either exclusive write fails, retain the lock. This prevents a
        # renamed cohort or alternate outcome from exploiting a partial claim.
        _write_marker(outcome, payload)
        _write_marker(cohort, payload)
        release_lock = True
    finally:
        if release_lock:
            lock.rmdir()
    return cohort
