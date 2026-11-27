# Preprint completion ledger - 26 November 2026

The local preprint-preparation work is completed: a rewritten 11-page manuscript, new filename-series sensitivity, separately recomputed forecast tables, isolated dependency installation, complete corrected-study refits, feature rebuilding, replay checks, and a full local review bundle. This establishes a reproducible exploratory investigation. It does not establish reliable image superiority, independent biological validation, or completion of every optional architecture in the broader research roadmap.

## Completed work

| Work item | Evidence / result |
|---|---|
| Author identity confirmed | Ryan Gomez is the sole author; omit affiliation for now, as explicitly confirmed by the author. The existing PDF already matches. |
| Replace obsolete Fourier-focused paper | `manuscript/preprint_20261126/main.tex`; PDF under `output/pdf/` |
| Reconcile estimands and denominators | Five historical movies/eight outcomes; 28 eligible acquisitions/47 outcomes; three without targets retained in inventory |
| Recompute current results from forecasts | `results/preprint_completion_20261126/evidence_audit.json`; duplicate out-of-fold and split-separation checks included |
| Condition, horizon, deletion and seed/repeat sensitivity | Same audit JSON; generated manuscript tables; deletion of any one movie leaves all three grouped image-minus-numerical averages positive |
| Address unknown higher-level grouping | New `results/series_sensitivity_20261126`: three outer series, two inner series, 486 actual kernel solves, six models |
| Retain favorable and unfavorable evidence | New series image MAE 0.110415 vs numerical 0.113695; mean-image replacement 0.109963 prevents attributing the gain to actual image content |
| Declare missing image-analysis dependency | `research` optional dependency includes scikit-image; historical pins preserved separately |
| Create current hash lock | `requirements-preprint.in`, `requirements-preprint.lock`; 35 packages independently installed from the lock |
| Qualify original and new runtime | All 13,065 hash-bearing torch files match installed RECORD in each; same boundary derivatives; `original_runtime.json`, `clean_runtime.json` |
| Full suite in fresh packages | 190 tests passed in 137.83 seconds; same host; `clean_tests.json` |
| Replay corrected models | 60 neural plus 58 kernel checkpoints; `full_replay/all_checkpoints.json`; all preceding receipt hashes verified |
| Refit complete corrected experiments | 60 neural fits plus 8,132 kernel solves; all 3,460 forecast rows exactly reproduced; `refit_parity.json` |
| Rebuild feature inputs | Kernel, motion, pixel arrays all exact; teacher/encoder supplied; `feature_rebuild_parity.json` |
| Repair incomplete artifact dependency closure | Full review bundle adds feature caches, teacher/encoder weights and all 31 processed arrays; raw archive and upstream-QPI omissions documented |
| Verify scientific presentation | All 11 rendered pages inspected; seven generated tables, one two-panel figure; no unresolved citations or overfull boxes |
| Preserve historical evidence | Existing frozen studies, superseded attempts and previous release archives retained; new analyses have separate paths |
| Check dataset correspondence | No replies from the three approved contacts at this turn's check; no additional emails sent |

The new primary scripts pass scoped Ruff checks. Repository-wide legacy formatting and typing debt is not reclassified as fixed. Local checks do not imply hosted CI execution. Same-host fresh-environment reproduction is not external reproduction.

The full earlier roadmap remains mapped in `docs/EVOLUTION_SCOPE_20261126.md`. Its historical statements that optical-flow models, a new manuscript and a fresh package environment were unrun are superseded by the current evidence. Its other limits still apply: generic ImageNet/DINO/VideoMAE, neural ODE/temporal-transformer, mixed-effects/boosting, independently cross-fitted gates, anatomy-based masking, label-randomization, molecular association, container/hosted-CI and energy/carbon studies are not silently marked complete. They are additional studies, not prerequisites for accurately reporting the current exploratory result. The present manuscript narrows its claim accordingly; independent data and a declared new hypothesis should determine which to run next.

## Scientific disposition

Keep the retained numerical model as the default. The new numerical kernel's 1.83% historical gain and motion model's 0.37% gain are observed development improvements with intervals crossing zero. Acquisition-grouped comparisons favor numerical controls in all three families. The new series sensitivity is favorable to an image-capable kernel but its mean-image control performs better still. No model was promoted by picking its test score. The new paper reports this mixed/negative evidence and the engineering diagnosis, without a state-of-the-art, clinical, or material-healing claim.

## Work requiring outside information or a human decision

| Item | Status and concrete next action |
|---|---|
| Author declarations | Author must confirm contributions, funding, conflicts, acknowledgments, and responsibility for AI-assisted code/analysis/text. No absence of funding or conflicts was invented. |
| Human scientific review | Draft and full evidence are ready for review. Neither self-audit nor tool checks are represented as independent review. |
| Public release | No submission or upload occurred. Choose destination and license, resolve dataset redistribution caveats, approve exact final text, then authorize submission. The current package is local review material. |
| Controlled 32-sequence cohort | Approved inquiry sent earlier; source access/DTA response and any required institutional authority remain unavailable. No agreement signed or access fabricated. |
| WHAD biological and annotation mapping | Authoritative experiment/well/field mapping and mask semantics remain unresolved despite the completed archive/image/mask audits. No WHAD forecasting is claimed. |
| Porcine data | Official download/access and endpoint/calibration requests remain unresolved. No image forecasting or RNA result is claimed. |
| Independent confirmation | Requires source-admitted new data, verified biological units, declared benefit margin and frozen analysis before test exposure. More tuning on these reused movies cannot supply it. |

The last four data/validation items are needed for stronger biological or image-efficacy claims; they are not falsely described as necessary to write a transparent exploratory preprint. The manuscript is ready for author review, not represented as ready for unreviewed submission.
