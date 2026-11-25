#!/usr/bin/env python3
"""Update manuscript summary prose from the complete corrected comparison."""
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
report = json.loads((root / 'results/continuation_20261119/comparison_v3.json').read_text())
if report['status'] != 'complete':
    raise RuntimeError('Final corrected results are required')
studies = report['studies']
A, B, C, D = ('public_256_legacy_finetune_v2', 'public_256_residual_v3',
              'public_256_original_aux_v3', 'public_64_residual_v3')
score = lambda suite, method: studies[suite]['methods'][method]['conditions']['test_clean']['mae']
original = score(A, 'ca_jepa')
ca = score(B, 'residual_ca_jepa')
fixed = score(B, 'residual_fixed_role_matched')
numerical = score(B, 'residual_numerical')
rate = studies[B]['baselines']['constant_rate']['mae']
ca64 = score(D, 'residual_ca_jepa')
contrast = report['contrasts']['residual256_CA_minus_residual_fixed_role_matched']
low, high = contrast['interval']
abstract = f'''Small microscopy datasets can make a multimodal neural forecast less accurate than a simple numerical trend. We implement CA-JEPA, a probabilistic image--history model whose bilevel controller allocates auxiliary-loss weights while outcome and anti-collapse coefficients remain fixed. A causal residual extension anchors both predictive components to observed constant-rate extrapolation and learns bounded corrections. We evaluate exact five-seed predictive mixtures on five public scratch-assay movies with eight eligible outcomes. Original-encoder 256-pixel fine-tuning yields group mean absolute error {original:.4f}. The revised residual CA model scores {ca:.4f}, compared with {fixed:.4f} for role-matched fixed weights, {numerical:.4f} for a numerical residual model and {rate:.4f} for unchanged constant-rate extrapolation. Matched 64-pixel residual CA scores {ca64:.4f}, so higher resolution does not improve its observed point accuracy under this budget. The CA-minus-matched-fixed difference is {contrast['mean_difference']:.4f}, with descriptive 95\\% movie-bootstrap interval [{low:.4f}, {high:.4f}]. Four of five matched seed pairs nevertheless differ by less than $10^{{-4}}$ in test error, and the largest difference accompanies different selected checkpoints. A reproduced meta-learning overflow arose from evaluating a disabled loss term; all 40 residual-study slots were rerun after correction, with original failures retained. Ninety-two software tests, source-bound checkpoints and independent mixture checks support computational verification. All 31 movies were redecoded at the 256-pixel working resolution, but update budgets are limited and the test movies were previously examined. Acquisition coordinates remain indices because physical metadata conflict. The numerical residual comparator has the lowest observed error; these results do not establish incremental image value, general controller superiority or biomaterial utility.'''
contribution = '''The contribution is an executable residual forecaster and an investigation of why its original image--history formulation loses to numerical controls. Earlier compact and full-capacity evaluations are retained, including unsuccessful tuning, shift, morphology and adaptation results. The 256-pixel continuation tests an explicit numerical anchor, role-matched adaptive and fixed weights, a numerical-only residual comparator, an unanchored control, an objective-package ablation and matched 64-pixel inputs. It also reproduces and repairs a numerical meta-gradient failure before rerunning every residual slot. The resulting improvement over the original network is substantial, but the numerical residual comparator remains strongest in the observed test scores. A favorable adaptive-versus-fixed ensemble contrast must be read alongside its seed sensitivity and repeated use of five test movies. Sections~\\ref{sec:results} and~\\ref{sec:continuation-results} separate the retained studies from this exploratory continuation; no prospective biomaterial validation is claimed.'''
conclusion = f'''Anchoring CA-JEPA to an observed numerical trend reduces its 256-pixel group MAE from {original:.4f} under the original-encoder fine-tuning protocol to {ca:.4f} under the revised architecture and training package. This combined change is not an isolated resolution effect. The matched 64-pixel residual CA ensemble scores {ca64:.4f}; increasing resolution to 256 pixels does not improve its observed accuracy under the declared budget. Residual adaptive weighting has lower ensemble error than the matched fixed configuration ({fixed:.4f}), with a favorable descriptive movie-bootstrap interval, but four of five paired seed errors are nearly identical and the largest difference accompanies checkpoint-selection divergence. The numerical residual comparator scores {numerical:.4f}, below both residual CA-JEPA and the constant-rate baseline ({rate:.4f}); added image complexity has not demonstrated incremental predictive value in this experiment. Correcting a reproduced disabled-term overflow improves execution reliability, while failures under the original active objective remain part of the record. These results support a narrower research direction: establish useful departures from a strong causal numerical forecast before attributing gains to image representations or adaptive auxiliaries. Independent trajectories, reconciled physical-time provenance, broader optimization and a longitudinal biomaterial corpus are required for confirmation and biological transfer.'''
path = root / 'manuscript/main.tex'
text = path.read_text()
for pattern, replacement in [
    (r'(?<=\\begin\{abstract\}\n).*?(?=\n\\end\{abstract\})', abstract),
    (r'The contribution is an executable model.*?(?=\n\n\\section\{Related work)', contribution),
    (r'(?<=\\section\{Conclusion\}\n).*?(?=\n\n)', conclusion),
]:
    # Also allow idempotent regeneration of the introduction.
    if pattern.startswith('The contribution'):
        pattern = r'The contribution is an executable (?:model|residual forecaster).*?(?=\n\n\\section\{Related work)'
    text, count = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError('Cannot locate manuscript summary boundary: ' + pattern)
path.write_text(text)

old_completed = 10 + sum(s['completed_runs'] for s in report['retained_original_attempts'].values())
old_failed = sum(len(s['failed_runs']) for s in report['retained_original_attempts'].values())
new_completed = sum(studies[s]['completion']['completed_runs'] for s in (B, C, D))
new_failed = sum(len(studies[s]['completion']['failed_runs']) for s in (B, C, D))
path = root / 'docs/EXPERIMENT_COMPLETENESS.md'
text = path.read_text().split('## Full-resolution residual continuation')[0]
text += f'''## Full-resolution residual continuation

Both declared matrices are resolved. The original 50 slots produced **{old_completed} completed runs and {old_failed} numerical failures**. The separately corrected 40-slot matrix produced **{new_completed} completed runs and {new_failed} numerical failures**. Thus 90 new seed slots yielded {old_completed + new_completed} completions and {old_failed + new_failed} numerical failures; infrastructure interruptions are separately recorded and are not counted as additional seeds. Original attempts and failures remain retained.

The corrected 256-pixel exact ensembles score {ca:.6f} MAE for residual CA, {fixed:.6f} for matched fixed weighting and {numerical:.6f} for the numerical residual comparator, versus {rate:.6f} for constant rate. `results/continuation_20261119/comparison_v3.json` binds the final comparison to its inputs and retains per-horizon errors, controller activity, common-completed-seed package comparisons and corruption outcomes. The disabled outer-loss overflow was independently reproduced and fixed; all 92 software tests passed. See `docs/CONTINUATION_PROTOCOL_20261119.md` for the architecture, matched-role, numerical, objective-package and resolution controls. These remain exploratory comparisons on the same five test movie identities, with limited update budgets and no independent biological confirmation.
'''
path.write_text(text)
path = root / 'README.md'
text = path.read_text()
summary = f'''<!-- CONTINUATION_SUMMARY -->
**256-pixel follow-up:** original CA MAE {original:.4f}; residual CA {ca:.4f}; matched fixed {fixed:.4f}; numerical residual {numerical:.4f}; constant rate {rate:.4f}. The numerical residual comparator has the lowest observed error in this comparison. The two declared matrices resolved 90 seed slots ({old_completed + new_completed} completed, {old_failed + new_failed} numerical failures retained). All 92 software tests passed. Results reuse five test movies with eight eligible outcomes and remain exploratory.
<!-- END_CONTINUATION_SUMMARY -->'''
if '<!-- CONTINUATION_SUMMARY -->' in text:
    text = re.sub(r'<!-- CONTINUATION_SUMMARY -->.*?<!-- END_CONTINUATION_SUMMARY -->',
                  lambda _: summary, text, flags=re.S)
else:
    text = text.replace('## Start here', summary + '\n\n## Start here', 1)
text = text.replace('`results/continuation_20261119/REPORT_v3.md` when execution completes.',
                    '`results/continuation_20261119/REPORT_v3.md`.')
path.write_text(text)
print('Updated manuscript abstract, introduction, conclusion and execution scope.')
