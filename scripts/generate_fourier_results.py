#!/usr/bin/env python3
"""Render manuscript tables from completed, hash-bound Fourier evidence."""
from pathlib import Path
import hashlib,json
import numpy as np
from analyze_fourier import LABELS

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'results/fourier_20261119'
report=json.loads((D/'comparison.json').read_text())
diagnostic=json.loads((D/'encoder_diagnostics.json').read_text())
for record in (report,diagnostic):
    if record['status']!='complete':raise RuntimeError('Complete evidence required')
    for name,expected in record['input_sha256'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=expected:raise RuntimeError('Stale evidence: '+name)
study=report['study'];methods=study['methods'];completion=study['completion']
fmt=lambda x,p=6:'--' if x is None else f'{x:.{p}f}'
def small_difference(x):
    if x and abs(x)<5e-7:
        exponent=int(np.floor(np.log10(abs(x))))
        return f'${x/10**exponent:.3f}\\times10^{{{exponent}}}$'
    return fmt(x)
def difference_interval(values):
    magnitude=max(abs(x) for x in values)
    if 0<magnitude<5e-7:
        exponent=int(np.floor(np.log10(magnitude)))
        return f'$[{values[0]/10**exponent:.3f}, {values[1]/10**exponent:.3f}]\\times10^{{{exponent}}}$'
    return f'[{values[0]:.6f}, {values[1]:.6f}]'
lines=[r'\section{Fourier integration: executed comparison}\label{sec:fourier-results}',
       f"The frozen matrix resolved all {completion['planned_runs']} declared seed slots: {completion['completed_runs']} completed and {len(completion['failed_runs'])} failed. The same five test movies provide eight eligible outcomes. Table~\\ref{{tab:fourier-main}} reports exact equal-seed mixture summaries; averaging seed errors would be a different estimand."]
lines.append('Infrastructure interruptions are recorded separately from numerical failures. After an external-drive disconnect, archived checkpoints were verified before resumption. A subsequent confirmed host restart lost one completed but unarchived composition-control seed and two active Fourier attempts. The lost completion had observed rounded MAE 0.082045, but its original checkpoint and distributions are unavailable. The affected slots were rerun with unchanged settings and persistent outputs. Final ensembles contain only retained, source-bound completed receipts; the lost completion is not counted twice.')

def table(caption,columns,headers,rows,label=None):
    lines.extend([r'\begin{table}[ht]\centering\small',r'\caption{'+caption+'}'])
    if label:lines.append(r'\label{'+label+'}')
    lines.extend([r'\begin{tabularx}{\textwidth}{@{}'+columns+r'@{}}\toprule',headers+r'\\\midrule'])
    lines.extend(' & '.join(map(str,row))+r'\\' for row in rows)
    lines.append(r'\bottomrule\end{tabularx}\end{table}')

rows=[]
for method,label in LABELS.items():
    item=methods[method];m=item['conditions']['test_clean']
    rows.append([label,f"{item['ensemble_members']}/5",fmt(m['mae']),fmt(m['nll'],3),fmt(m['coverage90'],3),fmt(m['interval_width'],3)])
rows.append(['Constant rate','--',fmt(study['baselines']['constant_rate']['mae']),'--','--','--'])
table('Full-resolution comparison. Lower MAE and NLL are better. Coverage and width refer to nominal 90\\% model intervals, not distribution-free simultaneous group intervals.',
      'Xrrrrr',r'Model & Seeds & MAE & NLL & Cov. & Width',rows,'tab:fourier-main')
for method in ('fourier_fixed_ca','fourier_learned_ca'):
    messages=[]
    for other in ('residual_ca_jepa','residual_numerical','composition_control_ca'):
        c=report['contrasts'][method+'_minus_'+other]
        if 'mean_difference' in c:
            direction='lower' if c['mean_difference']<0 else 'higher'
            messages.append(f"{direction} than {LABELS[other]} by {abs(c['mean_difference']):.6f}")
    lines.append(LABELS[method]+' has observed ensemble MAE '+', '.join(messages)+'.' if messages else LABELS[method]+' has no completed seeds; its accuracy is not estimable.')
rows=[]
for name,c in report['contrasts'].items():
    a,b=name.split('_minus_')
    if 'mean_difference' in c:rows.append([LABELS[a]+' $-$ '+LABELS[b],small_difference(c['mean_difference']),difference_interval(c['interval'])])
table('Declared movie-MAE contrasts, first minus second; negative favors the first. Most values round to six decimals; the very small learned-minus-fixed contrast uses scientific notation. A displayed zero need not be exact equality. Intervals are descriptive paired movie bootstraps on five previously examined identities. No multiplicity correction or independent confirmation is implied.',
      'Xrr',r'Contrast & Difference & 95\% interval',rows,'tab:fourier-contrasts')
lines.extend([r'\begin{figure}[ht]\centering',r'\includegraphics[width=\textwidth]{../results/fourier_20261119/comparison.pdf}',
              r'\caption{Exact ensemble MAE and all completed single-seed errors (black dots), followed by the declared corruption checks. Seeds describe optimization variation, not biological replication.}',r'\label{fig:fourier}\end{figure}',
              r'\subsection{Horizon, availability and selection diagnostics}'])
rows=[]
for method,label in LABELS.items():
    c=methods[method]['conditions'];h=c['test_clean']['by_horizon']
    rows.append([label,fmt(h['24.0']['mae']),fmt(h['36.0']['mae']),fmt(c['test_image_absent']['mae']),fmt(c['test_blur']['mae'])])
table('Horizon-specific and corrupted-input movie MAE. Index 24 has five eligible movies; index 36 has three.',
      'Xrrrr',r'Model & Index 24 & Index 36 & Images absent & Blur',rows)
lines.append('Removing images changes fusion branches and availability indicators as well as content. Image availability is also an input to the numerical pathway, so even the numerical-only model can change under this condition while remaining invariant to image-pixel replacement. This tests robustness of the fitted system, not the isolated causal effect of a frequency band. Blur and missing-image outcomes remain in the record even when they contradict the clean ranking. Both-absent inputs produce an explicit failure. Five calibration movies give an unbounded distribution-free 90\\% simultaneous group interval.')
rows=[]
for method,label in LABELS.items():
    runs=methods[method]['seed_runs'];values=[r['test_mae'] for r in runs]
    spread=f"{np.mean(values):.5f} $\\pm$ {np.std(values,ddof=1):.5f}" if len(values)>1 else '--'
    rows.append([label,spread,f"{sum(r['seconds'] for r in runs)/60:.2f}",', '.join(str(r['selected_epoch']) for r in sorted(runs,key=lambda r:r['seed']))])
table('Seed selection and compute. Epoch indices start at zero. Times sum completed-seed wall-clock durations, including training and eight evaluation conditions. Two workers overlap for the Fourier arms; changing host load prevents a controlled latency comparison.',
      r'XrrL{0.25\textwidth}',r'Model & Seed MAE mean $\pm$ SD & Minutes & Selected epochs',rows)
replay=report['baseline_replay'];exact=sum(r['same_selected_epoch'] and r['bitwise_identical_distributions'] for r in replay)
lines.append(f"Raw-image and numerical baseline replays reproduced selected epochs and every stored distribution array bit for bit in {exact} of {len(replay)} seed pairs, across all eight evaluation conditions. The analysis retains common-completed-seed contrasts if failures produce unequal ensemble membership.")
lines.append(r'\subsection{Did the composition module learn?}')
rows=[]
for method in ('composition_control_ca','fourier_fixed_ca','fourier_learned_ca'):
    rr=[r for r in diagnostic['records'] if r['method']==method]
    if rr:rows.append([LABELS[method],f"[{min(r['gain_min'] for r in rr):.4f}, {max(r['gain_max'] for r in rr):.4f}]",
                       f"{np.mean([r['feature_projection_frobenius_norm'] for r in rr]):.4f}",f"{max(r['maximum_absolute_reconstruction_error'] for r in rr):.2e}"])
table('Selected encoder diagnostics on observed test prefixes. Gain ranges span all frames and completed seeds. Projection norm is the seed mean; the control has no frequency separation.',
      'Xrrr',r'Model & Gain range & Mean $\|P\|_F$ & Max. reconstruction error',rows)
rr=[r for r in diagnostic['records'] if r['method']=='fourier_learned_ca']
if rr:
    a=np.array([r['cutoffs_cycles_per_pixel'] for r in rr])
    lines.append(f"Selected learned cutoffs span [{a[:,0].min():.6f}, {a[:,0].max():.6f}] and [{a[:,1].min():.6f}, {a[:,1].max():.6f}] cycles per pixel, from initial values 0.060000 and 0.180000. Per-movie gains, attention, EMA cutoffs and relative composition changes are retained. Movement from identity demonstrates an active module; it does not identify a biological process or prove forecast utility.")
for method in ('composition_control_ca','fourier_fixed_ca','fourier_learned_ca'):
    rr=[r for r in diagnostic['records'] if r['method']==method]
    if rr:
        composition=[r['relative_composition_l2_change'] for r in rr]
        feature=[r['relative_feature_projection_l2'] for r in rr]
        latent=[r['relative_wrapper_latent_l2_change'] for r in rr]
        lines.append(f"For {LABELS[method]}, the selected wrapper changes observed input pixels by {100*min(composition):.3f}--{100*max(composition):.3f}\\% in relative $L_2$ norm across seeds. Its added feature path has norm {100*min(feature):.3f}--{100*max(feature):.3f}\\% of the same checkpoint's raw-backbone representation; the complete wrapper changes that representation by {100*min(latent):.3f}--{100*max(latent):.3f}\\%. These post hoc descriptive checks isolate the wrapper at fixed selected weights, without retraining or testing a new accuracy endpoint.")
lines.append('The 117-test suite covers signed reconstruction, DC and sinusoid routing, phase, cutoff gradients, missing channels, shared initialization, end-to-end meta-gradients, EMA updates and future-target invariance. A full-resolution batch-four probe also produced finite gradients. Multichannel checks use synthetic inputs; efficacy runs use actual grayscale images. Small group counts, repeated test exposure, pixel-scale frequencies and limited optimization remain material constraints.')
(ROOT/'manuscript/fourier_results.tex').write_text('\n\n'.join(lines)+'\n')
print(ROOT/'manuscript/fourier_results.tex')
