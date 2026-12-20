# Consolidated development paper and code delivery

Prepared 20 December 2026. The user explicitly requested the model, experiments,
paper, and a GitHub push. That request authorizes publishing the reviewed branch
to the existing origin and updating draft PR #1. It does not supply paid GPU
capacity, independent reviewer evidence, an untouched cohort, or a successful
result for a failed experiment.

## Paper

- PDF: `output/pdf/CA_JEPA_Consolidated_Development_20261220.pdf` (26 pages).
- Editable source: `manuscript/evidence_20261220/main.tex` and its local inputs.
- Portable TeX bundle: `output/paper/CA_JEPA_Consolidated_Development_20261220_TeX.zip`.
- Numerical and source bindings: `manuscript/evidence_20261220/evidence_bindings.json`.
- Current build and visual inspection receipt: `results/conference_ready_20261207/P0/model_hardening_20261220/paper_validation.json`.

The paper preserves the earlier experiments and adds the registered forecasting
architecture, all five reconstruction seeds, the unsuccessful P3 transfer slot,
the post-freeze numerical qualification, and the complete current program accounting. It corrects the earlier grouping
description using the source-attributed 31-experiment admission while retaining
uncertainty about dates, plates, wells, external biological parents, and physical
time. No historical result is relabeled as independent confirmation.

The completed pretraining has mean selected validation MSE 0.0153225689 and
sample standard deviation 0.0001646624. These are selection-set reconstruction
metrics, not forecasting performance. The failed transfer has zero completed
shadows or final refits and no outer-test opening. Non-finite controller gradients
occurred in all three source rotations after 7/6/6 epochs. No same-protocol retry
or new efficacy claim accompanies this revision.

## Reproduce the manuscript

From the repository root, with the locked Python environment and Tectonic:

```sh
rtk proxy make paper-current
```

Alternatively, extract the portable TeX bundle, change into its directory, and run
`rtk proxy tectonic --keep-logs main.tex`. All TeX and figure inputs needed to
compile the PDF are included. The generator uses retained JSON evidence rather
than opening held-out predictions; it refuses a changed scientific state that
would make the dated prose inaccurate. PDF byte hashes can differ because of
compiler metadata even when the TeX and rendered content agree.

## Verification

The fresh local suite passes 465 tests in 107.68 seconds. Aggregate statement and
branch coverage is 84.179%, above the 80% threshold. Maintained-source Ruff and
full-package mypy pass (40 source files). The paper generator has its own Ruff,
syntax, evidence-consistency, and deterministic source-regeneration checks.
The earlier same-day repository integrity audit passes with zero problems, 485 verified
training receipts, and no missing declared historical runs. It retains failed
attempts and does not certify unexecuted conference-program fits.

Pretraining is revalidated against the exact five frozen source files from
`4aa1997a7ef4287cb95ce43f1d82daf6c7ca1b4d`, all 499 bound local data entries,
the retained five runs, and their best/last checkpoint hashes. A temporary
input tree, used only for hashing, supplies the historical source and hard-linked data;
the current source is not substituted for the original training implementation.
The first attempt to check current source correctly refused two changed files;
a symlinked data tree was also refused by the root-containment check. Neither
refusal was a training failure or changed any research result. The final exact
input revalidation succeeds. The transfer export validator returns the expected
`failed_attempt_retained` status (exit 2), preserving the scientific failure.

The latest numerical qualification and test transcripts are retained under
`results/conference_ready_20261207/P0/model_hardening_20261220/`; the earlier
same-day scientific revalidation and original paper build remain under
`results/conference_ready_20261207/P0/final_review_20261220/` and apply to
commit `9bc44ad`. The [implementation guide](REPOSITORY_READINESS_20261220.md)
records 24 passing synthetic configurations, 102 paired updates, and the
unchanged frozen dispatch guards. Same-host
verification is not P0.11 independent restoration or biological replication.

## Work that remains

The canonical ledger remains 24 passed, 49 planned, 11 externally blocked, and
one failed. Task counts are not a scientific completion percentage.

| Work | Remaining evidence or resource |
| --- | --- |
| P0 | Independent clean-host restore, followed by author baseline freeze |
| P1 | Admitted private provider capacity and a spending cap for 375 shadows plus 125 final fits; the shadow floor is 112.329 T4 GPU-hours with contingency, before refits |
| P2/P4/P5 | Required baseline and upstream decisions, then the frozen scientific matrices |
| P3 | Separate reviewed successor decision after the terminal failed protocol; no retry is implied |
| P6 | Authoritative PredFormer rights and dependencies, then the gated official-model benchmark |
| P7 | Suitable untouched cohort, governance, parent mapping, independent custody/statistics, blinded annotation, and confirmation |
| P8 | Scientific claims, independent artifact review, author declarations, release approval, and submission |

The 20 December GitHub query found the PredFormer license inquiry still open
with no comments or owner response. The previous $0 compute authorization has
not been replaced by a provider-specific budget. No new scientific jobs were
launched, no paid resources were acquired, and no paper was submitted.

## GitHub destination

Repository: <https://github.com/build-the-future-11/CA-JEPA> (public).
Branch: `codex/framework-followthrough-20261202`.
Existing draft PR: <https://github.com/build-the-future-11/CA-JEPA/pull/1>.

The push includes the retained P3 failure and verification commits and this
manuscript revision. It does not merge to `main` or mark the PR ready. The actual
remote head and hosted check observations are recorded after publication in
`output/paper/github_delivery_model_hardening_20261220.json`; preparation alone is not a push
receipt. Raw data and large weights remain excluded by the existing rules.
