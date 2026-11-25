#!/usr/bin/env python3
"""Update the paper's headline claims from the completed Fourier comparison."""
from pathlib import Path
import hashlib
import json
import re
from analyze_fourier import LABELS

ROOT=Path(__file__).resolve().parents[1]
report=json.loads((ROOT/'results/fourier_20261119/comparison.json').read_text())
if report['status']!='complete':raise RuntimeError('Complete Fourier comparison required')
for name,expected in report['input_sha256'].items():
    if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=expected:raise RuntimeError('Stale comparison: '+name)
study=report['study'];methods=study['methods'];completion=study['completion']
mae={m:e['conditions']['test_clean']['mae'] for m,e in methods.items()}
raw=mae['residual_ca_jepa'];num=mae['residual_numerical'];control=mae['composition_control_ca'];fixed=mae['fourier_fixed_ca'];learned=mae['fourier_learned_ca']
rate=study['baselines']['constant_rate']['mae']
winner=min((m for m in mae if mae[m] is not None),key=mae.get)
def format_mae(v):
    return 'not estimable (no completed seeds)' if v is None else f'{v:.6f}'

primary=f"Fixed-band Fourier CA-JEPA scores {format_mae(fixed)} group MAE and learned-band Fourier CA-JEPA {format_mae(learned)}, compared with {format_mae(raw)} for raw-image CA-JEPA, {format_mae(control)} for the composition control and {format_mae(num)} for numerical residual."
winner_sentence=f"{LABELS[winner]} has the lowest observed error among these five arms."
if fixed is not None and learned is not None and fixed>=raw and learned>=raw:
    winner_sentence+=' Neither Fourier variant improves observed MAE over raw-image CA-JEPA.'
abstract=f'''We investigate whether spatial-frequency decomposition improves forecasting beyond a strong numerical history. CA-JEPA combines image and numerical pathways, anchors its forecast to a causal constant-rate trend, and allocates auxiliary-loss weights through a bilevel controller. We integrate a phase-preserving Fourier partition, learned channel--band composition and feature fusion into the full image encoder. Fixed and learned frequency cutoffs are compared with raw-image CA-JEPA, a composition control without frequency separation, and a numerical residual model. The frozen comparison resolves {completion['planned_runs']} seed slots ({completion['completed_runs']} completed, {len(completion['failed_runs'])} failed) at 256-pixel resolution. Exact equal-seed predictive mixtures are evaluated on five public scratch-assay movies with eight eligible outcomes. {primary} Unchanged constant-rate extrapolation scores {rate:.6f}. {winner_sentence} A separate public HUVEC/SKOV-3 development study finds mixed numerical transfer and worse scores after adding deterministic prefix-image descriptors. Earlier published releases and failures are retained; documented infrastructure losses were rerun. A 148-test suite, full-resolution gradient probe, source-bound checkpoints and independent probability checks support computational verification. The experiments use limited independent units, one grayscale channel and previously examined outcomes. Consequently, neither spectral attention nor a favorable observed contrast establishes biological layers, multi-wavelength utility, independent image value or biomaterial efficacy.'''
p=ROOT/'manuscript/main.tex';s=p.read_text()
s=re.sub(r'\\begin\{abstract\}.*?\\end\{abstract\}',lambda _:r'\begin{abstract}'+'\n'+abstract+'\n'+r'\end{abstract}',s,flags=re.S)
s=s.replace('CA-JEPA: Context-Adaptive Residual Forecasting of Cellular Image Trajectories','CA-JEPA: Residual Forecasting with Channel--Frequency Composition')
if r'\input{fourier_results}' not in s:s=s.replace(r'\input{continuation_results}',r'\input{continuation_results}'+'\n\n'+r'\input{fourier_results}')
if r'\input{fourier_interpretation}' not in s:s=s.replace(r'\input{fourier_results}',r'\input{fourier_results}'+'\n\n'+r'\input{fourier_interpretation}')
s=s.replace('The revised code passed 92 software tests,','The current code passed 148 software tests,')
s=s.replace('The current code passed 117 software tests,','The current code passed 148 software tests,')
conclusion=f'''A causal numerical anchor substantially improves the original CA-JEPA formulation under the retained training protocols. The new Fourier comparison then asks whether frequency separation contributes beyond that anchor and an equally sized composition control. {primary} Constant-rate extrapolation scores {rate:.6f}. {winner_sentence} The separate HUVEC/SKOV-3 development study is also mixed: nested numerical ridge helps the HUVEC tasks but not SKOV-3, while the tested prefix-image descriptors worsen all three observed scores. These values describe inspected public development data, not independent confirmation. The full comparison retains unfavorable outcomes, uncertainty, seed and checkpoint sensitivity, image-corruption behavior and every failed slot. Reconstruction and nonzero parameter updates establish that the Fourier module executes; they are not evidence of meaningful biological layers. The real corpus has only one grayscale channel, so measured multi-wavelength composition remains unvalidated. Independent trajectories with reconciled physical metadata, adequate calibration groups and broader optimization are required before generalizing the observed ranking or claiming biomaterial utility.'''
s=re.sub(r'\\section\{Conclusion\}.*?\\appendix',lambda _:r'\section{Conclusion}'+'\n'+conclusion+'\n\n'+r'\appendix',s,flags=re.S)
intro='The additional frozen Fourier experiment in Sections~\\ref{sec:fourier-methods} and~\\ref{sec:fourier-results} tests explicit spatial-frequency separation against both raw images and a parameter-matched composition control. It also repeats the numerical residual comparator and preserves the prior experiments as distinct evidence.'
marker='The additional frozen Fourier experiment'
if marker not in s:s=s.replace(r'\section{Related work and contribution boundary}',intro+'\n\n'+r'\section{Related work and contribution boundary}')
if r'\texttt{spectral.py} &' not in s:s=s.replace(r'\texttt{model.py} &',r'\texttt{spectral.py} & Signed Fourier bands, bounded channel--band composition, matched raw-share control\\'+'\n'+r'\texttt{model.py} &')
p.write_text(s)
summary=f'''<!-- FOURIER_SUMMARY_START -->
**Fourier integration, 256 pixels:** {primary} {winner_sentence} The frozen matrix resolved {completion['planned_runs']} slots: {completion['completed_runs']} completed and {len(completion['failed_runs'])} failed. All 148 software tests passed. These exploratory results use five previously examined test movies, eight eligible outcomes and one grayscale channel.

- Current paper: `output/pdf/CA_JEPA_Revised_v4.pdf`; complete archive: `output/CA_JEPA_Research_Repository_v4.zip`.
- Results: [Fourier report](results/fourier_20261119/REPORT.md), `results/fourier_20261119/comparison.json`, and retained runs in `results/public_256_fourier_v1/`.
- Model: `src/ca_jepa/spectral.py`; protocol: [Fourier comparison](docs/FOURIER_PROTOCOL_20261119.md); configuration: `configs/public_256_fourier_v1.yaml`.
- Reproduce into a fresh directory with `make fourier FOURIER_OUT=results/my_fourier_run`. The numerical baseline uses its established pooled supervised training; the four image arms have matched fitting roles and schedules.
- Multiple measured channels are supported by the composer, but actual multi-wavelength efficacy has not been tested.
<!-- FOURIER_SUMMARY_END -->'''
p=ROOT/'README.md';s=p.read_text()
if '<!-- FOURIER_SUMMARY_START -->' in s:s=re.sub(r'<!-- FOURIER_SUMMARY_START -->.*?<!-- FOURIER_SUMMARY_END -->',lambda _:summary,s,flags=re.S)
else:
    first,rest=s.split('\n',1);s=first+'\n\n'+summary+'\n'+rest
s=s.replace('- Current revised paper: `output/pdf/CA_JEPA_Revised_v2.pdf`; previous release:', '- Retained residual paper: `output/pdf/CA_JEPA_Revised_v2.pdf`; first release:')
p.write_text(s)
p=ROOT/'docs/FINAL_REPORT.md';s=p.read_text()
new='## Fourier integration\n\n'+primary+' '+winner_sentence+f'\n\nThe frozen 25-slot comparison completed {completion["completed_runs"]} runs and retained {len(completion["failed_runs"])} failures. The raw and numerical replay checks, exact distributions, all eight evaluation conditions, paired movie contrasts, uncertainty and encoder diagnostics are retained under `results/fourier_20261119/`. The current source passes 148 tests. This does not establish multi-wavelength or biological validity.\n\nCurrent deliverables: `output/pdf/CA_JEPA_Revised_v4.pdf` and `output/CA_JEPA_Research_Repository_v4.zip`. Earlier releases remain unchanged.\n\n## Retained residual continuation\n'
if '## Fourier integration' not in s:s=s.replace('Date: 19 November 2026.','Date: 19 November 2026.\n\n'+new)
p.write_text(s)
print(primary+' '+winner_sentence)

p=ROOT/'experiments/fourier_v1/README.md'
s=p.read_text()
if 'Historical prototype record' not in s:
    s='> **Historical prototype record.** This directory retains the earlier untrained demo and its software checks. The integrated CA-JEPA implementation is in [spectral.py](../../src/ca_jepa/spectral.py), with completed forecasting comparisons in the [Fourier report](../../results/fourier_20261119/REPORT.md).\n\n'+s
    p.write_text(s)
