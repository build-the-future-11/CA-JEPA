#!/usr/bin/env python3
"""Write an evidence-bound account of executed work and unresolved research."""
import json
from pathlib import Path

import numpy as np

from evaluate_external_future_shape import digest, write


def main():
    out = Path("results/automation_closeout_20261203")
    study = json.loads(Path("results/raw_automation_mps_20261203/summary.json").read_text())
    evaluation = json.loads(Path("results/raw_automation_evaluation_20261203/summary.json").read_text())
    audit = json.loads((out / "audit.json").read_text())
    tests = json.loads((out / "test_receipt.json").read_text())
    if audit["status"] != "passed" or study["completed_fits"] != 12 or tests["status"] != "passed":
        raise ValueError("Incomplete or failed evidence cannot be closed out")
    rows = []
    for robust, area, label in [(False, False, "Matched control"), (True, False, "Robust augmentation"),
                                (False, True, "Area loss"), (True, True, "Both (declared primary)")]:
        fits = [f for f in study["fits"] if (f["robust"], f["area"]) == (robust, area)]
        dice = [f["reports"]["skov3_transfer"]["group_mean_dice"] for f in fits]
        mae = [100 * f["reports"]["skov3_transfer"]["group_area_mae"] for f in fits]
        raw = evaluation[f"seed11_robust{int(robust)}_area{int(area)}"]["forecast"]["identity"]["automatic_front"]
        rows.append(f"| {label} | {np.mean(dice):.4f} [{min(dice):.4f}, {max(dice):.4f}] | {np.mean(mae):.2f} | {raw['issued_cases']}/6 | [{raw['all_case_mae_bounds'][0]:.5f}, {raw['all_case_mae_bounds'][1]:.5f}] |")
    table = "\n".join(rows)
    report = f"""# Raw-image automation execution report — 3 December 2026

The requested raw-image automation revision is implemented and evaluated on the
PRO-BLADE hard drive. The complete manuscript, code, compact checkpoints,
per-image masks, forecasts, rejected cases and reproducibility materials are
retained. Research completion and publication are **not established**. The
declared combined improvement failed and is not promoted. Numerical remains
the existing default; raw inference requires an explicit experimental checkpoint.

## Executed study and results

All 12 declared fits completed: 4 factor arms × 3 seeds × 12 epochs, with 29,777
parameters and 128-pixel inputs. Training uses 805 HUVEC images; source validation
uses 225 images. SKOV-3 segmentation evaluation uses 333 images from 118
acquisition IDs. The six longitudinal forecast cases form a different population.
No target labels select weights, thresholds, QC or the primary candidate.

| Arm | Mean Dice [seed min, max] | Mean area MAE (pp) | Seed-11 front issued | Seed-11 all-case MAE bounds |
|---|---:|---:|---:|---:|
{table}

The full-factor arm is worse than the matched control in every paired seed.
The area-only seed-11 gain reverses in the other two seeds. These are observed
outcomes under the declared budget, not a proof against all augmentation or
area-aware training. Seven of 12 fits select the final epoch, so convergence
is not established. Seed ranges are not confidence intervals or biological
replicates. Conditional scores cannot rank systems that reject different cases.

The frozen historical v4 model issues 6/6 original forecasts: automatic front
MAE 0.095533 and automatic hybrid MAE 0.089638. The latter exactly replays the
earlier bridge result. Historical v4 used a different training/selection schedule
and is not the matched factor comparator. There is no new automatic-model adoption.

The evaluation scores 13 models on 56 BBBC019v2 images (24 TScratch, 20 Melanoma,
12 HEK293), retaining 31 alternate annotations. It also scores all six original
forecasts under seven imaging conditions and five diagnostic forecast branches.
That is 455 six-case forecast arrays, not 2,730 independent experiments.
These external images are a segmentation challenge; their longitudinal clocks
and biological parents are not admitted as a new forecasting cohort.

## Concrete implementation gains and repaired defects

- Exact distance-transform optimization: 408/408 historical arrays unchanged,
  maximum error zero; 8.39× median component speedup over three alternating-order
  passes. Concurrent same-host work limits throughput interpretation. It is not
  an 8.39× gain for the whole raw-image pipeline.
- Acquisition weighting repairs frame-count imbalance in training and checkpoint
  selection. Its efficacy is not isolated from the other common control changes.
- Invalid/fractional masks are rejected before Boolean conversion. Raw input
  rejects malformed channels, empty/constant images, normalized-constant images,
  unsupported bit depth and transparency. Accepted closed prefixes have a valid
  zero forecast. Checkpoint hashes are checked before deserialization.
- QC retains rejection reasons, pre-suppression uncertainty and suppression
  flags. Source QC thresholds do not guarantee target-domain coverage.
- Mass-preserving partial selection avoids a full distance sort; a source-only
  damping/geometry grid selects ordinary linear erosion in every fold. Added
  damping is a negative result, not an accuracy improvement.
- Metrics retain all admitted cases, bounded failure risk, mass and centered
  spatial errors, paired acquisition harm, and worst-tail contrasts. They are
  transparent diagnostics, not novel validated proper scores or uncertainty bands.

## Verification and resource accounting

The final suite passes **{tests['tests']} tests**, with **{tests['coverage_percent']:.2f}%**
aggregate statement-plus-branch coverage. Scoped Ruff and whitespace checks
pass. Hosted CI has not run on this uncommitted revision.
The evidence audit recomputes {audit['segmentation_masks_recomputed']:,} source/transfer
segmentation masks and {audit['bbbc_masks_recomputed']} external masks, verifies
{audit['verified_artifacts']} artifact hashes, recomputes {audit['forecast_arrays_recomputed']}
forecast arrays, and checks {audit['raw_api_replays']} actual API forecasts/rejections
against the evaluator. These are same-host engineering checks.

Completed-fit elapsed times sum to {sum(f['elapsed_seconds'] for f in study['fits'])/60:.2f}
minutes; this is not the entire project compute cost. The interrupted CPU attempt
retains seven epochs and at least 430 seconds of logged fitting. Its replacement
MPS matrix reports a nondeterministic accumulation operation; fixed seeds do not
promise bitwise refits. Every saved checkpoint passes its retained CPU reload check.
The 13-model evaluation totals {sum(r['elapsed_seconds'] for r in evaluation.values()):.2f}
seconds excluding initial preparation. Failed and successful qualification logs
are retained separately. No energy, peak hardware utilization or cloud cost is
invented. Free disk space increased from roughly 0.6 GiB to over 18 GiB during work.

Both full-width official architecture definitions pass two synthetic batch-16
optimizer steps: SimVP 38,292,868 parameters, PredFormer 25,396,224. SimVP's first
20% allocator-cap attempt fails; a 50% cap passes with observed driver allocation
3.66 GB. PredFormer passes under 20% with 1.89 GB. All 162 recovered source
files were checked. Only three verified-unused profiling imports are omitted
for PredFormer. Upstream framework trainers are not reproduced. **Zero of the
planned 36 full-width scientific fits ran.** Qualification does not close that gap.

## Remaining work that cannot be represented as completed

1. Longer source-only budget/convergence ablations, full official fits and an
   independent runtime/refit review. The present 12-epoch results remain valid
   at their executed budget; optimal-model claims are unsupported.
2. A genuinely untouched raw-image forecasting cohort with laboratory, biological
   preparation, day, plate, well and field IDs, blinded future masks and independent
   custody. Existing acquisition grouping cannot certify biological independence.
3. Controlled 32-sequence dataset access requires owner/DTA action; no contact or
   permission is implied. WHAD requires authoritative time/well joins. BBBC near
   duplicates and parentage remain unresolved. See the linked data plan.
4. Independent pilot-based power design for the new full pipeline, a frozen
   failure policy, practical harm margin, domain-shift evaluation and review.
5. Author review, declarations, code licensing, venue choice and submission.
   The complete local paper is not an accepted or published article.

## Review and reproduction

- Paper: `output/pdf/CA_JEPA_Raw_Automation_20261203.pdf`.
- Manuscript: `manuscript/automation_20261203/`; tables generated from receipts.
- Full local package: `output/raw_automation_20261203/research_package.tar.gz`.
- Code/inference: `src/ca_jepa/automated_forecast.py`,
  `scripts/predict_raw_automation.py`, and `docs/RAW_AUTOMATION_IMPLEMENTATION_20261203.md`.
- Dataset admission and future design: `docs/RAW_AUTOMATION_DATA_PLAN_20261203.md`.
- Primary experiment: `results/raw_automation_mps_20261203/`.
- Every external/stress outcome: `results/raw_automation_evaluation_20261203/`.
- Tests, audit, build and environment: `results/automation_closeout_20261203/`.

The package excludes recovered third-party source, credentials and correspondence.
It retains source attribution, exact causal image bytes, derived training caches,
all executed runner snapshots and failures. The included reproduction guide
distinguishes checkpoint replay, cache refitting and raw-data rebuilding.
"""
    Path("docs/RAW_AUTOMATION_REPORT_20261203.md").write_text(report)
    sources = [Path("results/raw_automation_mps_20261203/summary.json"),
               Path("results/raw_automation_evaluation_20261203/receipt.json"),
               out / "audit.json", out / "test_receipt.json", Path(__file__),
               Path("docs/RAW_AUTOMATION_REPORT_20261203.md")]
    write(out / "execution_receipt.json", {"status": "completed_scoped_development_revision",
        "research_complete": False, "model_promoted": False, "new_compact_fits": 12,
        "official_scientific_fits": 0, "protected_confirmation": False, "submitted": False,
        "sources": {str(p): digest(p) for p in sources}})
    print("Wrote development report and evidence receipt")


if __name__ == "__main__":
    main()
