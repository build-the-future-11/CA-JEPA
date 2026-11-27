# CA-JEPA: independently recomputed development snapshot

The read-only reconciliation verifies **26 of 50 declared valid seed runs**.
All 26 checkpoint hashes, frozen source identities, configuration/protocol
bindings and prediction-derived scores agree. The separate matched-case check
verifies 260 condition tables, including the same ten test cases with eight
eligible outcomes across five movies. No worker, model, outcome or native
campaign summary was changed. This is a same-assistant independent calculation,
not independent biological replication or external execution attestation.

| Complete five-seed arm | Mean seed, movie-balanced MAE | Difference from provisional numerical comparator |
|---|---:|---:|
| Numerical residual | 0.05262135 | 0 |
| Frozen-transfer bounded temporal | 0.04854622 | -0.00407513 |
| CNN-GRU | 0.23366348 | +0.18104213 |
| ConvLSTM | 0.17181044 | +0.11918909 |

The frozen-transfer arm's error is 7.74% lower in this snapshot, but two of five
movies worsen. Its image-absence intervention raises MAE by only 0.00014091;
image shuffling changes it by -0.00002148 and repeated-first-frame input by
-0.00000109. Consequently, this result does not establish that the improvement
comes from informative image content or motion. The legacy numerical model is
the currently complete selection-chosen comparator; final comparator and image
candidate selection remain provisional until the amended matrix is complete.

Incomplete arms remain unranked: evolved-safe 2/5, safe-residual 0/5, repaired
temporal 1/5, repaired static 3/5, repaired numerical 0/5, fine-tuned transfer
0/5. Invalidated original anchor arms are excluded and retained. These counts
describe the captured files, not future worker completion.

The result averages seed errors, not predictive-mixture ensemble forecasts.
Previously exposed development outcomes and uncertain biological independence
prevent confirmation or efficacy claims. Raw image bytes were not rehashed in
this pass; their dataset identity was checked against the existing protocol.
No confidence interval, p-value, new model search, or protected evaluation was
performed. The next scientific requirement is completion of the unchanged
50-slot campaign, followed by the declared final reconciliation and matched
controls; independent-cohort validation remains a separate unmet requirement.

Evidence: `ca_reconciliation/RECONCILIATION.json`,
`ca_reconciliation/MATCHED_TARGET_CHECK.json`, the retained small input files,
and `reconcile_ca_readonly.py`.
