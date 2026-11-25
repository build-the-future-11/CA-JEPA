# External forecasting protocol v1 — admission draft

Date drafted: 25 November 2026.

Status: **not frozen and not authorized for final-test evaluation**.

## Scientific question

Does an image-enabled model improve future well-level wound-area prediction over
the strongest numerical-only model on biological experiments not used for model,
preprocessing, endpoint or protocol development?

The existing GigaDB 100118 corpus is development-only. Its five repeatedly used
test movies cannot be reused as confirmatory evidence.

## Public-data feasibility tasks

The HUVEC/SKOV-3 v2 deposit is assigned to pipeline development and endpoint
validation. Requiring every input and target timepoint to join to an immutable
deposited image leaves only:

- HUVEC 0/8/12 to 24 hours: 15 series across 11 documented analysis units.
- HUVEC 0/8 to 12 hours: 25 series across 17 analysis units.
- SKOV-3 0/24 to 48 hours: 6 series across 6 analysis units.
- SKOV-3 0/24/48 to 72 hours: no eligible analyzable series.

These counts are too small for a strong confirmatory model comparison. They may
be used to verify data joins, segmentation, simple baselines, failure behavior
and cross-cell-line transport. They must not be described as an adequately
powered biological validation.

The executed group-held-out development benchmark is mixed: a numerical ridge
residual improves both HUVEC tasks but is worse than linear extrapolation on the
six-unit SKOV-3 task. A deterministic prefix-image descriptor ablation is worse
than the numerical ridge on all three tasks. These inspected results may guide
development but cannot be used as the future confirmatory decision rule.

## Candidate primary endpoint

Normalized wound-gap area at one prespecified future horizon, evaluated at the
highest documented independent experimental unit. The exact unit remains
blocked until the deposit's `analysis_unit`, acquisition field and well
relationships are resolved from source documentation.

## Required baselines

1. Persistence.
2. Constant-rate extrapolation.
3. Regularized linear residual model.
4. A nonlinear closure-curve model.
5. Numerical GRU.
6. A model using validated wound-area trajectories but no raw pixels.

Image models are evaluated only after these baselines and their tuning budgets
are frozen.

## Image comparison

At most three predeclared image arms:

1. Simple CNN-temporal residual model.
2. Residual CA-JEPA.
3. Evidence-gated residual CA-JEPA, only if its historical matrix is resolved.

Required controls are image absence, initialization-preserving image shuffle,
metadata-only, and validated wound-mask features. A model is not credited with
image utility merely for outperforming the historical original CA-JEPA.

## Primary analysis

- Well/experiment-balanced MAE of normalized wound area.
- Paired improvement over the strongest numerical-only baseline.
- Cluster bootstrap at the documented biological unit.
- Every eligible outcome remains in the denominator; failures are explicit.
- Per-experiment effects, corruption outcomes and calibration are secondary.
- Seeds quantify optimization variation, not biological replication.

The practical improvement margin and sample-size calculation must be fixed from
development/pilot variance before a final test exists.

`scripts/plan_paired_sample_size.py` provides the paired-unit calculation. Its
standard deviation input must be computed from independent well/experiment-level
paired model differences, never from frames, fields, horizons or random seeds.

## Split rules

- No frame, crop, field, well or experiment may cross splits.
- Group at the highest documented common biological parent.
- Segmentation-training data cannot enter the final forecasting test if its
  images or annotations influenced preprocessing or threshold choice.
- The final external-test outcomes remain unread until code, endpoint,
  preprocessing, exclusions, models, checkpoint selection and analysis are
  frozen at a tagged commit.

## Stop rules

- Reject the dataset if grouping cannot establish disjoint experimental units.
- Stop image-model development if validated wound-area features do not beat the
  numerical baseline on development data.
- Do not run a final external test without enough independent units to estimate
  the prespecified practical margin.
- A negative or inconclusive result is retained without opening a new model
  search on the same test set.

## Blocking admissions

1. Resolve the independent-unit interpretation; archive and exact join checks are
   complete, with 11 endpoint rejections retained.
2. Audit WHAD's 12.6 GB archive and grouping before assigning it a role.
3. Obtain controlled-access dataset authorization if it is to be the locked test.
4. Conduct power analysis at the true well/experiment level.

Only after those items resolve can this document become a frozen protocol.
