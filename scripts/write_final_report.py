#!/usr/bin/env python3
"""Write the final human-readable report from completed, verified artifacts."""
from pathlib import Path
import json

root=Path(__file__).resolve().parents[1];directory=root/'results/continuation_20261119'
load=lambda p:json.loads((root/p).read_text())
report=load('results/continuation_20261119/comparison_v3.json')
if report['status']!='complete':raise RuntimeError('Corrected matrix is not complete')
software=load('results/continuation_20261119/software_verification.json')
quantiles=load('results/continuation_20261119/quantile_verification_v3.json')
inference=load('results/continuation_20261119/inference_verification_v3.json')
if any(r['status']!='passed' for r in (software,quantiles,inference)):raise RuntimeError('Verification is incomplete')
A='public_256_legacy_finetune_v2';B='public_256_residual_v3';C='public_256_original_aux_v3';D='public_64_residual_v3'
studies=report['studies'];base=studies[B]['baselines']['constant_rate']['mae']
metric=lambda s,m:studies[s]['methods'][m]['conditions']['test_clean']['mae']
ca=metric(B,'residual_ca_jepa');numerical=metric(B,'residual_numerical')
original=report['retained_original_attempts']
old_completed=10+sum(s['completed_runs'] for s in original.values())
old_failed=sum(len(s['failed_runs']) for s in original.values())
new_completed=sum(studies[s]['completion']['completed_runs'] for s in (B,C,D))
new_failed=sum(len(studies[s]['completion']['failed_runs']) for s in (B,C,D))
lines=['# Final execution and findings', '', 'Date: 19 November 2026.', '',
       f'Original-encoder CA-JEPA at 256 pixels scored **{metric(A,"ca_jepa"):.6f}** group MAE. The corrected residual CA model scored **{ca:.6f}**; the numerical-only residual model scored **{numerical:.6f}**, compared with **{base:.6f}** for constant-rate extrapolation. These are exploratory results on the same five public test movies, not independent biological confirmation.', '',
       '## Actual comparisons', '', '| Model | Input/protocol | Completed seeds | Exact ensemble group MAE |', '|---|---|---:|---:|']
for s,m,label in [(A,'ca_jepa','Original CA'),(A,'fixed_jepa','Original fixed'),
                   (B,'residual_ca_jepa','Residual CA'),(B,'residual_fixed_role_matched','Residual fixed, matched'),
                   (B,'residual_fixed_jepa','Residual fixed, pooled'),(B,'residual_numerical','Numerical residual'),
                   (B,'ca_jepa','Unanchored CA'),(C,'residual_ca_jepa','Residual CA, original loss'),
                   (D,'residual_ca_jepa','Residual CA, 64 pixels'),(D,'residual_fixed_role_matched','Residual fixed, 64 pixels')]:
    value=metric(s,m);score='not estimable' if value is None else f'{value:.6f}'
    lines.append(f'| {label} | {s} | {studies[s]["methods"][m]["ensemble_members"]} | {score} |')
lines += [f'| Constant rate | Unchanged numerical baseline | not applicable | {base:.6f} |', '',
          'The exact predictive mixture median is used; averaging seed MAEs is a different estimand. Per-movie/horizon errors, uncertainty scores, corruption tests, paired bootstrap intervals and seed histories are in `results/continuation_20261119/comparison_v3.json`. Package comparisons additionally use the common completed seeds, while all failures remain visible.', '',
          '## Why the original model lost, and what changed', '',
          '- The original network had to learn a trend that constant-rate extrapolation supplies directly. The new model starts from that causal numerical forecast and learns bounded corrections. The unanchored control tests this change under the same revised training package.',
          '- Higher resolution alone did not close the original gap: the eight-update 256-pixel original-encoder fine-tunes remained substantially worse than the rate baseline. This is a limited fine-tuning result, not a convergence claim.',
          f'- Under the matched residual architecture and schedule, CA scores {metric(D,"residual_ca_jepa"):.6f} at 64 pixels versus {ca:.6f} at 256 pixels. More input pixels did not improve observed point accuracy under this budget; this does not establish performance after convergence.',
          f'- Selection-set difficulty differs sharply: rate MAE is {report["rate_baseline_by_role"]["roles"]["select"]["mae"]:.6f} on three selection movies but {base:.6f} on five test movies. A better selection score need not produce a better test ranking here.',
          '- Four of five earlier full-capacity 64-pixel CA checkpoints were selected during warm-up. The revised comparison requires post-warm-up selection and matches fitting minibatches through separate fit/meta random generators.',
          '- A disabled outer mean-error term still computed an overflowing float32 log-normal mean. The failure was reproduced at a virtual scale of 35.487, then fixed by omitting disabled terms before computation. Identical virtual outputs yielded a finite score and meta-gradient after correction. Only `protected_score` changed between the original and corrected residual source snapshots.',
          f'- Survivor selection mattered: the original three completed residual CA seeds had ensemble MAE {report["original_CA_survivor_ensemble"]["mae"]:.6f}, slightly below constant rate. Restoring all five declared seeds changes that score to {ca:.6f}, above constant rate. The final result includes every recovered seed.',
          '- The training package also changes the fixed component-median point score, auxiliary budget, normalizer floor, ramp and collapse coefficients. Its ablation changes these jointly; it does not isolate a single cause. Failures under the original active objective are reported as such.', '',
          '## Execution and verification', '',
          f'- Original 50-slot continuation: **{old_completed} completed, {old_failed} numerical failures**.',
          f'- Corrected 40-slot rerun, including every fixed control: **{new_completed} completed, {new_failed} numerical failures**.',
          f'- Across these 90 declared new seed slots: **{old_completed+new_completed} completed, {old_failed+new_failed} numerical failures**. The ten original-encoder runs are counted once.',
          '- Two RTK wrapper crashes were separately diagnosed from macOS crash reports. A later external-drive disconnect interrupted an empty corrected numerical slot. After remount, the 15 completed corrected checkpoints and frozen source/configuration/manifest hashes were verified before resuming. Both interrupted empty training slots were retried; one wrapper crash occurred before corrected training began. Completed results and numerical failure records were not overwritten.',
          f'- **{software["tests"]} software tests passed** on the released frozen source. The numerical-only residual forecast is invariant to image-pixel replacement even with nonzero hurdle-head weights.',
          f'- Independent checks verified **{quantiles["quantiles_checked"]} ensemble quantiles**, explicit failure unions and group MAE; maximum CDF error was {quantiles["maximum_absolute_CDF_error"]:.3g}.',
          '- Standalone corrected-checkpoint inference passed comparison with retained forecasts; see `inference_verification_v3.json` for the observed error and tolerance.',
          '- The final repository audit and archive receipt provide artifact counts, checksums, retained failures and source/data/protocol bindings. Hosted CI, a remote push and journal submission are not claimed.', '',
          '## Scope that remains limited', '',
          'There are five test movie identities and eight eligible outcomes, with biological preparation independence unverified. Physical acquisition metadata remain inconsistent, so the public task uses indices 12 to 24/36, not common verified hours. Five calibration movies give an unbounded 90% group-conformal correction.', '',
          'All 31 movies were redecoded from original images at 256 pixels; no 64-pixel frame was upscaled. The revised model uses a learned stride-four stem. The original encoder received only eight additional updates; the revised protocols allow at most 40 epochs with two updates each. Neither protocol establishes convergence, 128/512-pixel performance or a broad hyperparameter optimum.', '',
          'The historical synthetic, shift, count and adaptation results remain retained, including negative findings, earlier numerical failures and invalidated original descriptor-shuffle arms. The proposed biomaterial corpus, wet-laboratory validation, validated nuclei segmentation and trained integration of every standalone utility remain absent. No molecular, healing or material-ranking claim follows.', '',
          '## Deliverables', '',
          '- Revised paper: `output/pdf/CA_JEPA_Revised_v2.pdf`; editable manuscript in `manuscript/`.',
          '- Full code, processed datasets, checkpoints, predictions, logs and source snapshots: `output/CA_JEPA_Research_Repository_v2.zip`.',
          '- Exact run results: `results/continuation_20261119/REPORT_v3.md` and `comparison_v3.json`.',
          '- Previous release PDF, archive and manuscript sources remain retained separately.']
(root/'docs/FINAL_REPORT.md').write_text('\n'.join(lines)+'\n')
print(root/'docs/FINAL_REPORT.md')
