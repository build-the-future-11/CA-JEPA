# CA-JEPA retained evidence reconciliation — 26 November 2026

Disposition: historical continuation reconciled; adaptive/image advantage remains unsupported. No tuning or training was launched.

The attached JSON enumerates all 90 slots from the seven declared suites, checks the current configuration hashes against their retained ledgers, and reconciles 79 ledger-complete slots with 11 numerical failures. All 11 failures occur in `residual_ca_jepa` and report a non-finite gradient norm. The first continuation has 42/50 complete slots; corrected v3 has 37/40. Failed seeds remain explicit. v3 reuse of existing baselines is not a new independent fit. The audit does not deserialize checkpoints or prove successful tensor replay.

| Suite | Complete/declared | Failed seeds | Interpretation |
|---|---:|---|---|
| 256 legacy fine-tune v2 | 10/10 | none | Exploratory legacy comparison |
| 256 residual v2 | 23/25 | 23, 71 | Adaptive mean conditions on successful runs |
| 256 original auxiliary v2 | 2/5 | 23, 51, 71 | 60% numerical failure; survivor mean cannot establish advantage |
| 64 residual v2 | 7/10 | 23, 51, 71 | Adaptive arm incomplete |
| 256 residual v3 | 25/25 | none | Numerical residual 0.045503 versus adaptive 0.062373 MAE |
| 256 original auxiliary v3 | 2/5 | 23, 51, 71 | Original auxiliary failure persists |
| 64 residual v3 | 10/10 | none | Fixed role-matched 0.061326 versus adaptive 0.062247 MAE |

The newer November 25 external endpoint study supersedes the attachment's older status. I independently recomputed 18 cluster-balanced MAEs from 276 retained prediction rows. Every prediction error and aggregate matches within 1e-10; methods use identical series and target values within each task. Rows are averaged within the declared analysis unit before averaging units. Bootstrap intervals were not recomputed.

| External task | Units / series | Linear | Numerical ridge | Image ridge | Image minus numerical ridge |
|---|---:|---:|---:|---:|---:|
| HUVEC 0,8 → 12 h | 17 / 25 | 2.9571 | 2.0280 | 3.8089 | +1.7809 |
| HUVEC 0,8,12 → 24 h | 11 / 15 | 3.2043 | 0.8764 | 3.6024 | +2.7260 |
| SKOV external task | 6 / 6 | 4.1893 | 5.8020 | 7.2238 | +1.4218 |

Units are percentage points; lower is better. The exact task identity and all six methods per task are in the receipt. These tasks overlap in source cohorts and are not three independent biological replications. Descriptive image features lose to numerical ridge in every task. Numerical extrapolation is competitive, but does not establish a CA-JEPA mechanism or prospective biological validity.

The current `docs/FINAL_REPORT.md` already reflects the later evidence. No numerical manuscript change is justified by this reconciliation. Recommended consolidated wording: “Retained development evidence favors simple numerical extrapolation over the proposed adaptive image mechanism. Numerical failures are retained in the assigned-run denominator. External endpoint reanalysis does not show an image-feature benefit; prospective biological validation remains unperformed.” Keep the narrower fine-tuning comparison separate from the stronger baseline comparison. Do not relabel engineering-terminal completion as scientific completion.

Next admissible scientific step: a new, prespecified biological hypothesis and genuinely independent cohort, with practical margin and prospective evaluation boundaries. Additional tuning on these same cohorts is not an independent validation.
