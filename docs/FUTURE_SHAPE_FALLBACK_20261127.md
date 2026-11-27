# Future-shape fallback result

## Verdict

The current future-shape result is mixed at the development level. The frozen
parameter-free exponential fallback beats the numerical comparator on GigaDB
and HUVEC, but loses in a subsequent no-retuning SKOV-3 check. It is not
independently confirmed or a universal transfer default.

| Evaluation | Units | Fallback MAE | Numerical MAE | Difference |
|---|---:|---:|---:|---:|
| GigaDB repeated movie-held-out development | 28 movies | 0.052551 | 0.115506 | -0.062955 |
| HUVEC retrospective external transfer | 11 acquisition units, 15 series | 0.050643 | 0.075718 | -0.025075 |
| SKOV-3 no-retuning transfer | 6 acquisition units, 6 series | 0.082480 | 0.068849 | +0.013631 |

On GigaDB, 24/28 movies improve and the descriptive movie bootstrap interval is
[-0.084323, -0.043085]. On HUVEC, 7/11 acquisition units improve and the
descriptive bootstrap interval is [-0.052281, -0.001721]. The HUVEC exact
one-sided sign-flip diagnostic is 0.0625, so the small cohort should not be
described as statistically confirmed.

On SKOV-3, three of six units improve and three are harmed. The descriptive
interval for fallback-minus-numerical MAE is [-0.011151, 0.041697], and the exact
one-sided sign-flip diagnostic is 0.78125. This negative result was obtained
after the fallback was frozen and is retained without further tuning.

## What changed

The learned anatomy kernel remains implemented and retains its positive GigaDB
development score, but its frozen HUVEC transfer is negative: 0.094036 MAE
versus 0.075718 numerical. After preserving that failure, a separate protocol
declared a causal fallback that keeps the last observed 8x8 wound support and
scales its occupancy by

`min(1, last_area / previous_area) ** (forecast_horizon / observation_interval)`.

The rule has no fitted parameters and never reads a future mask. A secondary
late-linear rule was more favorable on HUVEC (0.045251) but is not the packaged
default because it was not the predeclared primary fallback.

## Evidence boundary

GigaDB is reused development data with unresolved biological parentage. HUVEC
is a public retrospective cohort previously used for scalar-area development,
contains only 11 acquisition units for this endpoint, and has no blinded outcome
custodian. The package therefore freezes a candidate for future confirmation; it
does not establish independent replication, treatment effects, healing biology,
clinical utility, or scalar-area superiority.

The evidence-complete frozen package is
`results/future_shape_fallback_candidate_v3_20261127`.
Independent confirmation still requires 67 complete authoritative biological
parents, or 79 recruited at 15% attrition, with code and outcomes separately
held before the one-shot analysis.

## Reproduce

```sh
.venv/bin/python scripts/evaluate_external_future_shape.py --output results/my_external_transfer
.venv/bin/python scripts/diagnose_external_shape_fallbacks.py --external-study results/my_external_transfer --output results/my_external_fallbacks
.venv/bin/python scripts/audit_future_shape_fallback_gigadb.py --output results/my_gigadb_fallback
.venv/bin/python scripts/evaluate_skov3_future_shape.py --output results/my_skov3_transfer
.venv/bin/python scripts/package_future_shape_fallback.py --external results/my_external_fallbacks --gigadb results/my_gigadb_fallback --skov3 results/my_skov3_transfer --output results/my_fallback_candidate
```

Every output path must be new. The external reference-standard archive must
match SHA-256
`77b5c98f5cce4baabc3bfd6c15e89493d36dbf75c6c4e7b316f751f5c2194a53`.
