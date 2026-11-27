# Future wound-shape development benchmark — 27 November 2026

The causal prefix-anatomy model improves the separately declared future-shape
endpoint in repeated movie-held-out development evaluation.

| Model or intervention | Shape MAE | Thresholded IoU |
|---|---:|---:|
| Numerical history | 0.115506 | 0.286676 |
| Real prefix anatomy | 0.087489 | 0.410919 |
| Static first-prefix anatomy | 0.091621 | 0.403301 |
| Training-mean anatomy | 0.126494 | 0.169656 |
| Shuffled anatomy | 0.129169 | 0.196494 |

Real anatomy reduces MAE by 0.028017 relative to numerical history. Twenty-four
of 28 outcome-bearing acquisition movies improve. The descriptive movie-level
bootstrap interval is [-0.038811, -0.017694], and the paired sign-flip diagnostic
is 0.00003. Real temporal anatomy also improves over static anatomy by 0.004132
MAE with descriptive interval [-0.006810, -0.001568]. All 235 retained forecasts
reproduce exactly.

This is a positive **development** result for future spatial shape, not for the
original scalar-area endpoint. Published prefix ROI masks are predictors, future
ROIs are outcomes only, and every movie stays within a single outer fold. The
movie IDs are not verified independent biological parents, so repeated folds,
bootstrap intervals and sign-flip diagnostics are not independent biological
confirmation. The final development-trained package must be tested once on an
untouched, custodian-held cohort before making an efficacy claim.

Evidence: `summary.json`, `../future_shape_controls_20261127/summary.json`,
`../future_shape_controls_20261127/contrasts.json`, and
`../future_shape_candidate_20261127/receipt.json`.
