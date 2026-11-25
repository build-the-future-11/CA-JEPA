# Numerical baseline audit

Date: 25 November 2026.

The expanded numerical baseline set was executed on the existing 31-movie
256-pixel development corpus using the retained continuation split. No image
model was trained and no new biological data were introduced.

| Baseline | Test group MAE |
|---|---:|
| Constant rate | 0.051518 |
| Ridge residual | 0.095919 |
| Exponential decay | 0.104757 |
| Gaussian-process prefix model | 0.132117 |
| Persistence | 0.315219 |

Constant-rate extrapolation remains the strongest of these simple numerical
comparators. Neither the regularized residual correction nor the nonlinear
exponential closure curve improved the observed test score.

This is a development-only comparison on the repeatedly examined GigaDB corpus.
It does not constitute an untouched external evaluation, a powered biological
comparison, or evidence about biomaterial ranking. Exact protocol hashes,
predictions, selection trials and metrics are retained under
`results/baseline_protocol_20261125/`.
