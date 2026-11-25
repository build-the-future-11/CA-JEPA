# External endpoint development benchmark and image ablation

Date: 25 November 2026.

## Protocol

The benchmark uses only HUVEC/SKOV-3 endpoint rows that are marked analyzable
and pass the exact immutable-image join. Each outer fold holds out every series
from one deposited `analysis_unit`. The ridge penalty is selected by a second
leave-one-analysis-unit-out loop using only the outer training units. Errors are
averaged first within analysis unit and then across units.

The fixed baselines are persistence, unconstrained linear extrapolation,
nonincreasing linear extrapolation and nonincreasing exponential extrapolation.
The learned numerical arm is a ridge correction to the linear forecast using
prefix-only area features. The image ablation adds 25 deterministic descriptors
per prefix image: grayscale intensity quantiles, gradient summaries and a 4×4
thumbnail. Image bytes are SHA-256 checked against the admitted manifest before
feature extraction. No target-time image is used.

Cluster bootstrap intervals are descriptive. They resample deposited analysis
units but cannot establish that those identifiers are independent biological
preparations.

## Results

| Task | Series | Units | Linear MAE | Numerical ridge MAE | Image + numerical ridge MAE | Image − numerical ridge |
|---|---:|---:|---:|---:|---:|---:|
| HUVEC 0/8 → 12 h | 25 | 17 | 2.9571 | 2.0280 | 3.8089 | +1.7809 [0.8016, 2.9044] |
| HUVEC 0/8/12 → 24 h | 15 | 11 | 3.2043 | 0.8764 | 3.6024 | +2.7260 [1.1865, 4.3493] |
| SKOV-3 0/24 → 48 h | 6 | 6 | 4.1893 | 5.8020 | 7.2238 | +1.4218 [−0.7287, 3.5067] |

MAE is in wound-area percentage points. The HUVEC numerical residual result is
promising development evidence, but it does not transfer to the six-unit SKOV-3
task. The tested image descriptors worsen both HUVEC tasks and are inconclusive
but directionally worse on SKOV-3. This is a negative image-utility ablation for
the declared descriptors, not a proof that all image representations fail.

## Evidence and claim boundary

- Numerical benchmark: `results/external_endpoint_20261125/`.
- Image ablation: `results/external_endpoint_image_ablation_v2_20261125/`.
- Immutable features: `data_registry/huvec_skov3_image_features.json`.
- Admission and rejected rows: `data_registry/huvec_skov3_admission_audit.json`
  and `data_registry/huvec_skov3_endpoint_join.csv`.

These public outcomes were already examined in the source study. The results are
development-only and cannot support a confirmatory, prospective, biomaterial or
clinical claim.
