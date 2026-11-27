"""Fail-closed application custody guard; no outcome reads or numerical imports."""
from pathlib import Path
import hashlib
import json
import os
import re

CONSUMPTION_DIR=Path(__file__).resolve().parents[2]/'data_registry'/'confirmation_consumption'


def claim_consumption(cohort_id, outcome_sha256, protocol_sha256):
    if not isinstance(cohort_id,str) or not cohort_id.strip():
        raise ValueError('Nonempty cohort identity required')
    for value in [outcome_sha256,protocol_sha256]:
        if not isinstance(value,str) or not re.fullmatch('[0-9a-f]{64}',value):
            raise ValueError('Canonical SHA256 digest required')
    root=CONSUMPTION_DIR
    root.mkdir(parents=True,exist_ok=True)
    # Registry belongs to the application, never to a movable protocol folder.
    # Both keys prevent changing a cohort name to reuse the same outcome bytes.
    cohort=root/('cohort_'+hashlib.sha256(cohort_id.encode()).hexdigest()+'.json')
    outcome=root/('outcome_'+outcome_sha256+'.json')
    lock=root/'active_claim.lock'
    lock.mkdir()  # A concurrent or interrupted claim refuses automatic retry.
    try:
        if cohort.exists() or outcome.exists():raise FileExistsError('Cohort or sealed outcome was already consumed')
        payload={'status':'consumed_before_outcome_read','cohort_id':cohort_id,
                 'outcome_sha256':outcome_sha256,'protocol_sha256':protocol_sha256}
        for path in [cohort,outcome]:
            with path.open('x') as stream:
                json.dump(payload,stream,allow_nan=False);stream.flush();os.fsync(stream.fileno())
    finally:
        lock.rmdir()
    return cohort
