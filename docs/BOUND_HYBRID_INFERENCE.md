# Bound experimental hybrid inference

This command recomputes the numerical forecast from the frozen checkpoint and
blends it equally with linear boundary erosion. It accepts only the executed
SKOV-3 development contract: reference masks at 0 and 24 hours, predicting 48
hours. It does not validate annotations, admit a new cohort, establish biological
independence, or produce a calibrated uncertainty interval.

```mermaid
flowchart TD
    P[Two reference prefix masks, areas and times] --> V[Exact input contract and SHA-256 verification]
    V --> B[Linear boundary erosion]
    V --> F[Retained numerical feature mapping]
    K[Hash-bound numerical checkpoint and shape anchor] --> N[Numerical forecast]
    F --> N
    B --> C[8 by 8 occupancy]
    C --> H[Fixed 50 percent blend]
    N --> H
    H --> R[Per-case forecasts and provenance receipt]
    V -->|Invalid input| X[Explicit failed case]
    X --> R
```

Each input NPZ must contain exactly `masks` (2,256,256 binary), `areas` (two
percentages), `times` ([0,24]), and a scalar `future` (48). The initial area must
be positive. Target arrays, precomputed numerical forecasts and extra fields
are rejected. The historical mapping rescales 0/24/48 to 0/12/24; it is not a
validated physical-time model for another assay.

Place prefix files beside a JSON manifest:

```json
{
  "schema_version": 1,
  "contract": "skov3_reference_masks_0_24_to_48_v1",
  "cases": [
    {
      "case_id": "your-case-id",
      "input_path": "prefix.npz",
      "input_sha256": "REPLACE_WITH_ACTUAL_FILE_SHA256"
    }
  ]
}
```

From the repository root, run:

```sh
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  .venv/bin/python scripts/predict_bound_hybrid.py \
  --manifest path/to/manifest.json \
  --model-folder results/future_shape_candidate_20261127 \
  --output results/new_issuance
```

`receipt.json` contains every case ID, each successful numerical/boundary/hybrid
forecast, failures, input digests and source/model bindings. Exit code 2 denotes
invalid input or incomplete issuance. Existing output directories are never
reused; interrupted directories remain evidence of an incomplete attempt. The
receipt is locally auditable provenance, not an independent signature or custody
guarantee. The older unbound experimental command remains unchanged for replay.

The six-case replay is in
`results/remaining_work_execution_20261201/bound_replay_final/verification.json`.
Its hybrid MAE remains 0.0637328948; replay differences are below 1e-12.
This verifies implementation parity, not fresh efficacy or model promotion.
