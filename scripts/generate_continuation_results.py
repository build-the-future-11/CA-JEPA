#!/usr/bin/env python3
"""Generate manuscript tables only after all declared continuation suites finish."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / 'results/continuation_20261119/comparison_v3.json'
report = json.loads(path.read_text())
if report['status'] != 'complete':
    raise RuntimeError('A partial analysis cannot become the final continuation results section')
for name, expected in report['input_sha256'].items():
    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
        raise RuntimeError('Analysis is stale for ' + name)
studies = report['studies']; contrasts = report['contrasts']
A, B, C, D = ['public_256_legacy_finetune_v2', 'public_256_residual_v3',
              'public_256_original_aux_v3', 'public_64_residual_v3']
labels = {'ca_jepa': 'Unanchored CA', 'fixed_jepa': 'Original fixed',
          'residual_ca_jepa': 'Residual CA', 'residual_fixed_role_matched': 'Residual fixed, matched',
          'residual_fixed_jepa': 'Residual fixed, pooled', 'residual_numerical': 'Numerical residual'}


def metric(suite, method): return studies[suite]['methods'][method]['conditions']['test_clean']


def interval(key):
    item = contrasts[key]
    if 'mean_difference' not in item:return 'not estimable because no complete matched ensemble is available'
    return f"${item['mean_difference']:.5f}$, interval $[{item['interval'][0]:.5f},{item['interval'][1]:.5f}]$"


def fmt(value, digits=5): return '--' if value is None else f'{value:.{digits}f}'


completed = sum(s['completion']['completed_runs'] for s in studies.values())
planned = sum(s['completion']['planned_runs'] for s in studies.values())
failed = sum(len(s['completion']['failed_runs']) for s in studies.values())
parts = [r'\section{Full-resolution results}\label{sec:continuation-results}',
         f'The final comparison resolved all {planned} declared seed slots: {completed} completed and {failed} failed. It combines the ten original-encoder fine-tunes with the separately versioned 40-slot corrected residual matrix. The original 40 residual attempts remain retained. The public test population remains five movie identities with eight eligible outcomes, comprising five labels at index 24 and three at index 36. No new independent biological sample was acquired. Neural results below use the exact equal-seed predictive mixture; training seeds are not counted as test groups. An ensemble with fewer than five members is explicitly conditional on successful completion.',
         r'\begin{table}[htbp]\centering\small',
         r'\caption{Full-resolution continuation. MAE averages horizons within each movie and then movies. Horizon-specific columns have different eligible movie populations. The residual numerical comparator uses numerical history and shared metadata/availability features, but no image pixels; its implementation retains unused image modules.}',
         r'\label{tab:continuation-point}',
         r'\begin{tabularx}{\textwidth}{@{}YL{0.14\textwidth}rrrr@{}}\toprule',
         r'Model & Protocol & Seeds & Pooled & Index 24 & Index 36\\\midrule']
base = studies[B]['baselines']['constant_rate']
parts.append(f"Constant rate & Unchanged & -- & {base['mae']:.5f} & {base['by_horizon']['24.0']['mae']:.5f} & {base['by_horizon']['36.0']['mae']:.5f} " + r'\\')
for s, protocol in [(A, '256 original'), (B, '256 new'), (C, '256 old loss'), (D, '64 new')]:
    for method, entry in studies[s]['methods'].items():
        name = labels[method]
        if s == A and method == 'ca_jepa': name = 'Original CA'
        m = metric(s, method)
        parts.append(f"{name} & {protocol} & {entry['ensemble_members']} & {fmt(m['mae'])} & {fmt(m['by_horizon']['24.0']['mae'])} & {fmt(m['by_horizon']['36.0']['mae'])} " + r'\\')
parts += [r'\bottomrule\end{tabularx}\end{table}',
          'The original-encoder 256-pixel fine-tune has CA minus fixed error difference ' + interval('legacy256_CA_minus_fixed') + '. Its CA minus constant-rate difference is ' + interval('legacy256_CA_minus_rate') + '. Relative to the retained original 64-pixel CA ensemble, its difference is ' + interval('legacy256_CA_minus_legacy64_CA') + '. These eight-update fine-tunes execute the original high-resolution architecture, but do not establish its converged performance or isolate resolution from the added updates and changed batch size.',
          r'\subsection{What the controlled residual comparisons show}',
          'For the revised 256-pixel architecture, residual CA minus role-matched fixed error is ' + interval('residual256_CA_minus_residual_fixed_role_matched') + '; residual CA minus pooled fixed is ' + interval('residual256_CA_minus_residual_fixed_jepa') + '. The matched comparison uses identical fitting minibatches and shared initialization, addressing a direct adaptive-weighting claim within this protocol.',
          'Residual CA minus the numerical residual comparator is ' + interval('residual256_CA_minus_residual_numerical') + ', and residual CA minus the unchanged rate baseline is ' + interval('residual256_CA_minus_rate') + '. The numerical residual comparator minus the rate baseline is ' + interval('model256_residual_numerical_minus_rate') + '. These comparisons, rather than improvement against the earlier unanchored network alone, determine whether the added model has demonstrated incremental predictive value.',
          'Holding the new architecture and revised training package fixed, the residual versus unanchored CA difference is ' + interval('residual256_CA_minus_ca_jepa') + '. For the training-package ablation, the matched ensemble uses only seeds that completed under both packages; its revised minus original difference is ' + interval('training_package_matched_completed_seeds') + '. This comparison is conditional on shared completion and cannot remove the other package failures. It evaluates the combined loss, normalizer and ramp changes rather than identifying a single cause. The all-available ensemble rows in Table~\\ref{tab:continuation-point} can have different member counts and must not be read as a matched-seed efficacy contrast.',
          'For matched residual protocols, 256 minus 64-pixel error is ' + interval('resolution256_minus64_residual_ca_jepa') + ' for CA and ' + interval('resolution256_minus64_residual_fixed_role_matched') + ' for fixed weighting. The intervals are descriptive paired movie bootstraps after test exposure. Their small sample size and the number of exploratory comparisons preclude confirmatory mechanism or biological claims.',
          r'\begin{figure}[htbp]\centering\includegraphics[width=\textwidth]{../results/continuation_20261119/comparison_v3.pdf}',
          r'\caption{Revised 256-pixel models and constant-rate extrapolation. Left: group MAE of exact seed ensembles. Right: retained errors for each of the five test movie identities. Individual movies, rather than training seeds or frames, define these paired comparisons.}\label{fig:continuation}\end{figure}',
          r'\subsection{Controller activity, variability and uncertainty}',
          r'\begin{table}[htbp]\centering\small',
          r'\caption{Uncertainty and optimization variability for the revised 256-pixel study. Predictive coverage is an available-label average within movies, then across movies; it is not simultaneous group coverage. Seed SD describes optimization variability, not biological sampling uncertainty.}',
          r'\label{tab:continuation-uncertainty}',
          r'\begin{tabularx}{\textwidth}{@{}Yrrrr@{}}\toprule',
          r'Method & NLL & Coverage 90\% & Width & Seed MAE SD\\\midrule']
for method, entry in studies[B]['methods'].items():
    m = metric(B, method)
    sd = studies[B]['completion']['methods'].get(method,{}).get('seed_sd')
    parts.append(f"{labels[method]} & {fmt(m['nll'],3)} & {fmt(m['coverage90'],3)} & {fmt(m['interval_width'],3)} & {fmt(sd)} " + r'\\')
parts += [r'\bottomrule\end{tabularx}\end{table}']
pairs = report.get('paired_seed_diagnostics', [])
if pairs:
    closest = sum(abs(p['difference']) < 1e-4 for p in pairs)
    largest = max(pairs, key=lambda p: abs(p['difference']))
    parts.append(f'In the matched 256-pixel comparison, {closest} of {len(pairs)} seed pairs differ by less than $10^{{-4}}$ in test MAE. The largest paired difference is {largest["difference"]:.5f} at seed {largest["seed"]}; CA and fixed weighting select epochs {largest["adaptive_selected_epoch"]} and {largest["fixed_selected_epoch"]}, respectively. This concentration in one optimization trajectory limits a broad controller-benefit interpretation. It does not invalidate that trajectory or permit dropping it from the ensemble.')
for s, label in [(A, 'original 256-pixel'), (B, 'revised residual 256-pixel'), (C, 'original-loss residual 256-pixel'), (D, 'revised residual 64-pixel')]:
    method = 'ca_jepa' if s == A else 'residual_ca_jepa'
    runs = studies[s]['methods'][method]['seed_runs']
    if not runs:
        parts.append(f'No {label} CA seed completed; its forecast contrast is not estimable. The failures remain in the execution record.')
        continue
    active = sum(r['selected_nonzero_meta_updates'] > 0 for r in runs)
    epochs = ', '.join(str(r['selected_epoch']) for r in runs)
    updates = ', '.join(str(r['selected_meta_updates']) for r in runs)
    parts.append(f'The {label} CA arm selected zero-based epochs {epochs}; its corresponding cumulative controller-update counts are {updates}. {active} of {len(runs)} selected checkpoints include a nonzero controller gradient. This establishes executed controller activity, not a useful contribution to forecast accuracy.')
parts += ['All five calibration movies are retained. At 90 percent simultaneous group coverage, the finite-sample split-conformal correction is unbounded; nominal predictive interval coverage cannot replace that limitation. Full input-corruption results, failed eligible-label counts, per-movie differences and source-bound seed histories remain in the machine-readable comparison record. The original-objective runs retain a nonzero outer mean-error coefficient, so the disabled-term correction does not guarantee finite virtual updates under that ablation. No failed or unfavorable seed is removed from the declared completion counts.']
initial=report['retained_original_attempts']
initial_completed=sum(s['completed_runs'] for s in initial.values())
initial_failed=sum(len(s['failed_runs']) for s in initial.values())
replays=report.get('completed_seed_replay_checks',[])
replay_exact=sum(r['bitwise_identical_distribution_arrays'] for r in replays)
replay_epochs=sum(r['same_selected_epoch'] for r in replays)
survivor=report['original_CA_survivor_ensemble']
selection_rate=report['rate_baseline_by_role']['roles']['select']['mae']
selection_unanchored=studies[B]['methods']['ca_jepa']['conditions']['select_clean']['mae']
selection_residual=studies[B]['methods']['residual_ca_jepa']['conditions']['select_clean']['mae']
parts += [r'\subsection{Selection-set difficulty and ranking reversal}',
          f'Constant-rate MAE is {selection_rate:.5f} on the three selection movies, compared with {base["mae"]:.5f} on the five test movies. The corrected unanchored CA ensemble has selection MAE {fmt(selection_unanchored)} and test MAE {fmt(metric(B,"ca_jepa")["mae"])}; residual CA has selection MAE {fmt(selection_residual)} and test MAE {fmt(metric(B,"residual_ca_jepa")["mae"])}. Thus a substantially better score on this small selection set need not produce a better test ranking. This observed difference in task difficulty helps explain why optimizing a flexible unanchored predictor can lose to a fixed trend on the retained test movies. It is not proof of a particular biological shift, and no model or selection rule was changed using this diagnostic.']
parts += [r'\subsection{Numerical failure and corrected reruns}',
          f'The original 40-slot residual matrix retained {initial_completed} completed runs and {initial_failed} failed runs. In its revised 256-pixel CA seed 23, a diagnostic reproduced the second controller update with finite predictive parameters but a nonfinite outer score. The virtual scale reached 35.487; computing the log-normal mean in float32 overflowed even though its coefficient in the configured outer objective was zero. Multiplication by zero did not remove the resulting NaN from automatic differentiation.',
          'The corrected implementation omits disabled terms before evaluating them. With the same queried tensors and virtual outputs, the previously failing update produced score 1.74836 and finite controller-gradient norm 0.001608. A regression test independently reproduces the overflow case and checks finite first and second derivatives after correction. All 92 software tests pass. Every one of the 40 residual slots, including the fixed controls, was rerun under the corrected frozen source without changing coefficients, model architecture, data or splits. The correction addresses an implementation failure; it does not itself demonstrate a forecasting improvement.',
          f'Among the {len(replays)} seed slots that completed both before and after the correction, {replay_exact} retain bitwise-identical predictive-distribution arrays across all eight evaluation conditions, and {replay_epochs} retain the same selected epoch. Recovered formerly failing seeds enter the final ensembles rather than being excluded through survivor selection.',
          f'The original residual CA ensemble, conditional on its {survivor["ensemble_members"]} surviving seeds, scored {survivor["mae"]:.5f}. The corrected complete five-seed ensemble scores {metric(B,"residual_ca_jepa")["mae"]:.5f}. Thus excluding failed seeds would have changed the apparent ranking against constant rate ({base["mae"]:.5f}). The final result uses all declared seeds, and does not present the survivor-only score as the completed model result.',
          r'\begin{figure}[htbp]\centering\includegraphics[width=\textwidth]{../results/continuation_20261119/forecast_diagnostics_v3.pdf}',
          r'\caption{All five test trajectories. Solid blue observations end at the registered cutoff; later reference annotations are shown only for post-run diagnosis. Forecast markers are restricted to eligible evaluation indices. Comparing the original 64-pixel and residual 256-pixel models combines several declared changes; it does not isolate an image-resolution effect.}\label{fig:forecast-diagnostic}\end{figure}']
(ROOT / 'manuscript/continuation_results.tex').write_text('\n\n'.join(parts) + '\n')
print('manuscript/continuation_results.tex')
