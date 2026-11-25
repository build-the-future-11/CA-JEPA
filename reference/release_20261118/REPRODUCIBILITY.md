# Reproduction contract

The repository distinguishes software tests, controlled synthetic experiments, public assay development, and a future biomaterial confirmation. Only executed receipts establish completion. A configuration, passing test, or downloaded archive does not establish efficacy.

## Environment

Use Python 3.11 and a fresh virtual environment. Install `pip install -e '.[dev]'`; the local tested package versions are listed in `requirements-tested.txt`. The local environment inherits installed PyTorch from a pre-existing environment to avoid a duplicate large installation; reproduction on another machine does not depend on that path. All reported local training uses CPU, one PyTorch thread, deterministic algorithms, and the five seeds recorded in the configuration. Tectonic compiles the editable LaTeX manuscript. No GPU or hosted job is implied.

## Records and reruns

Each suite writes its configuration, group-role manifest, content hash of the actual trajectory arrays, source hash, raw dataset manifest, and data provenance before training. Each seed retains its checkpoint, SHA-256, selection history, elapsed time, parameter counts, preprocessing fit, issued predictions, issue cutoff, target times, eligibility masks, and failures. Selection uses only selection groups. Calibration and test outcomes never select checkpoints. Existing protocols cannot be changed in place. Use a new result directory for a changed source, configuration, dataset, or failed-run repair. Keep old failed and smoke runs.

The initial `engineering_smoke_v1` directory is an implementation smoke test; it used only three epochs and is excluded from substantive results. `engineering_v1` runs the frozen compact five-seed matrix. Its source snapshot matches the source hash at launch. Synthetic results are not biological experiments.

The earliest smoke records predate the complete provenance scheme and lack the retained source snapshot and per-receipt protocol/data/source bindings used by later suites. Tuning receipts are verified against their enclosing tuning protocol and source snapshot; their provenance is derived rather than asserted through absent per-receipt hashes. The final audit classifies these distinctions explicitly. A legacy record is not silently promoted to a fully bound modern receipt.

`summary.json` reports mean seed errors and their dispersion. `ensemble_summary.json` is a separate exact mixture of the seed predictive distributions; its point estimate is the full mixture median. Seed means and ensemble medians are not interchangeable. `scripts/summarize_suite.py` also reports horizon-specific metrics. A paired bootstrap uses independent grouping keys, never seed counts or frames as the sample size. Public movie independence is unverified; public intervals remain descriptive.

## Probability and missingness

The scratch forecast has a point mass at zero and a positive lognormal mixture. Valid zero labels contribute a hurdle likelihood. Missing labels are masked; late missing contours are never imputed as wound closure. Raw-scale NLL includes the density Jacobian. Missing evidence removes its branch before mixture normalization. When both branches are absent, a failure row remains in the output and all-case MAE is null, even if a conditional-on-success metric exists. All-case denominators remain available.

Conformal supplements in the reporting script use a raw-scale maximum absolute residual per calibration group, including zeros. This is a separate, explicitly named extension from the proposed log-scale biomaterial calibration. Empty target sets receive score zero and are counted. Insufficient order-statistic rank yields an unbounded interval (`radius: null`, `unbounded: true`). Guaranteed coverage is not asserted under condition or batch shift.

## Comparator definitions

All neural methods use the same training/selection access and update count limit. Fixed JEPA can sample the entire development pool; the role-matched static arm follows the same rotating inner-role schedule as the controller. Global and context controllers use the same held-out meta roles. Actual runtime is reported: a differentiable look-ahead costs more than one static update. No twenty-trial hyperparameter search is claimed; these are locked starting configurations. The numerical Gaussian process alone has three selection-only kernel-scale candidates, recorded explicitly.

The `gradnorm` arm is a protected, simplex-constrained GradNorm variant: task-gradient norms are measured on the shared image encoder, weights target relative training rates with exponent 1.5, and primary/collapse terms are fixed. The `uncertainty` arm minimizes a bounded auxiliary weighted loss with a 0.1 log-weight barrier. It is an uncertainty-inspired constrained comparator, not an exact reproduction of Kendall's homoscedastic likelihood. Those labels must not be used to claim a definitive comparison against unrestricted original algorithms.

The compact supervised visual and numerical variants share the CA-JEPA implementation but disable auxiliary/collapse terms and mask the other branch. Their reported total parameter count includes inactive modules and the target encoder; the optimized parameter count is also reported. ConvLSTM is a separate small spatial recurrent forecaster. These comparators do not establish performance against tuned state-of-the-art implementations.

The separately versioned public full-capacity study retains the 64-pixel data and primary split while changing model capacity and batch size to four groups. It uses the same five declared seeds and original 30-epoch/two-step maximum. It began after compact test inspection and is an exploratory combined capacity/batch study, not a clean attribution to capacity, independent confirmation, or 256-pixel training.

## Release integrity

`scripts/audit_repository.py` verifies declared run matrices, artifact hashes, protocol bindings, retained failures, and invalidation records. It reports execution completeness separately from artifact integrity. `scripts/package_release.py` requires a passing complete audit, rechecks its bound file inventory, requires the canonical final PDF, and verifies each archived entry against the package's SHA-256 contents manifest before publishing the local ZIP. Scientific acquisition and failure logs are retained in the archive. These checks concern traceability, not biological validity or model superiority.

## Prospective biomaterial study

`configs/full_model.yaml` records the intended architecture and assay clock. It cannot substitute for paired longitudinal images, material metadata, endpoint annotations, acquisition-group identity, practical improvement margin, and sufficient independent calibration/test groups. No wet-laboratory assay, material-ranking study, or healing experiment has been performed by this repository.

The final working-source change after the full study only corrects a data-builder docstring from hours to dataset time units. `results/final_source_note.json` records both source digests and a successful non-docstring AST comparison. Strict checkpoint inference uses the frozen source snapshot, as shown in the README.
