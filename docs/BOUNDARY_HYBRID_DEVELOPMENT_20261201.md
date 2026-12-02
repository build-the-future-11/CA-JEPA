# Boundary hybrid development — 1 December 2026

The new experimental hybrid beats the frozen numerical comparator on average
SKOV-3 shape MAE in the already-exposed six-unit development cohort. This is a
reference-prefix-mask forecasting result, not an independently validated raw-image
neural model. The conservative numerical default remains unchanged.

## Result

| Method | HUVEC shape MAE (11 units) | SKOV-3 shape MAE (6 units) |
|---|---:|---:|
| Frozen numerical | 0.075718 | 0.068849 |
| Historical exponential image fallback | 0.050643 | 0.082480 |
| HUVEC-selected linear boundary erosion | 0.044498 | 0.069655 |
| Fixed 50/50 numerical + linear boundary erosion | 0.051069 | 0.063733 |

Lower is better. The hybrid improves SKOV-3 MAE by 0.005116 (7.43%) and HUVEC
MAE by 0.024649 (32.55%) relative to numerical. Four of six SKOV-3 units improve
and two worsen; all 11 HUVEC units improve. SKOV-3 threshold IoU increases from
0.5000 to 0.5648. The SKOV-3 descriptive acquisition-bootstrap difference interval
is [-0.012248, +0.000392], with a one-sided exact sign-flip diagnostic of 0.09375.
Neither this interval nor the post-selection diagnostic establishes superiority.
The 0.005116 mean gain also does not clear the earlier 0.01 practical margin.

## Method and selection history

Six fixed causal rules were declared and executed: uniform exponential and
linear occupancy scaling, exponential and linear area-constrained erosion,
signed-distance velocity, and pixel velocity. Each reads only prefix masks,
prefix areas and physical times. Masks use the historical 256-pixel nearest
resampling and 8x8 occupancy endpoint. Erosion keeps the deepest wound pixels
until their mass matches the linear area projection; distance ties receive equal
fractional occupancy. No future masks enter the forecasting function.

The minimum HUVEC acquisition-balanced MAE selected linear erosion before the
new SKOV-3 scores were computed. HUVEC leave-one-acquisition-out selection is
also recorded. The selected standalone method then narrowly failed SKOV-3;
that complete negative study is retained under `results/boundary_forecast_20261201`.
Uniform linear scaling had a small secondary SKOV-3 win (0.067047), but was
not substituted for the HUVEC-selected primary.

After observing that failure, a separate protocol declared a fixed equal-weight
blend of the selected boundary model and the unchanged numerical predictions.
There was no blend-weight search. This is explicitly a post-failure follow-up
on exposed outcomes, not an untouched transfer test. All six standalone methods,
controls, per-unit scores, predictions, source snapshots and checksums are kept.

## Spatial controls and remaining limitations

Replacing boundary geometry by spatially uniform occupancy with the same mass
worsens SKOV-3 hybrid MAE to 0.078209. Shifting geometry by four coarse columns
scores 0.068793. These controls support investigating spatial information, but
the shift contrast is driven by one unit and is not confirmation of general
image benefit. The two harmed SKOV-3 units are P1|PTX|F9 and P2|CARBO+GEO|F8.

The forecast uses deposited reference prefix masks and deposited scalar areas.
It does not establish that the v3 automatic segmenter yields the same benefit.
The learned image network was not retrained. GigaDB was not re-evaluated in this
study. Acquisition units are not established biological parents, and all data
remain exposed development data. Independent cohort admission, mask review,
parent mapping and sealed outcomes remain unresolved. No production default,
historical negative result, manuscript claim or external release was changed.

## Implementation and verification

- `src/ca_jepa/boundary_forecast.py`: causal forecasting component.
- `scripts/evaluate_boundary_forecast.py`: six-method study with HUVEC selection.
- `scripts/evaluate_boundary_hybrid.py`: separately declared fixed hybrid study.
- `scripts/predict_boundary_hybrid.py`: prefix-only inference with a supplied frozen numerical forecast.
- `results/boundary_hybrid_20261201`: predictions, protocols, receipts and reusable example input.

The full suite passes 222 tests in 17.84 seconds; scoped Ruff passes. Twelve new
tests cover closure, causal time validation, area preservation, boundary motion,
rotation symmetry and coarse aggregation. A half-pixel signed-distance issue was
caught and fixed before study scoring. Real-data inference replay and input
rejection results are recorded in `inference_verification.json` alongside the
hybrid outputs. The inference command validates shapes and rejects outcome fields;
it does not independently certify upstream mask admission or comparator provenance.

Example (use a fresh output path):

```sh
.venv/bin/python scripts/predict_boundary_hybrid.py \
  --input results/boundary_hybrid_20261201/example_prefix_input.npz \
  --output results/my_boundary_hybrid_prediction
```

The example contains a real SKOV-3 causal prefix and its unchanged numerical
forecast; it contains no target array. The hybrid is a new development candidate
for independent testing, not a promoted replacement.
