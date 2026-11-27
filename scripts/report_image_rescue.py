#!/usr/bin/env python3
"""Produce evidence tables and a scientific figure from completed rescue runs."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from prepare_image_rescue import sha, write
from run_image_rescue import contrast


def main():
    root=Path(__file__).resolve().parents[1]
    results=root/'results'
    out=results/'image_improvement_20261126'
    kernel=json.loads((results/'image_rescue_20261126/fixed_split/summary.json').read_text())
    nested_kernel=json.loads((results/'image_rescue_20261126/nested/summary.json').read_text())
    motion=json.loads((results/'motion_rescue_v2_20261126/summary.json').read_text())
    pixel=json.loads((results/'pixel_rescue_v2_20261126/summary.json').read_text())
    diagnosis=json.loads((results/'image_rescue_20261126/diagnosis.json').read_text())
    coverage=json.loads((results/'image_rescue_20261126/selection_coverage_audit.json').read_text())
    verification=json.loads((out/'verification.json').read_text())
    assert verification['status']=='passed'
    assert '190 passed' in (out/'tests_final.log').read_text()
    anchor=motion['historical_test']['mean_seed_movie_mae']['anchor']
    new_image=motion['historical_test']['mean_seed_movie_mae']['image_clean']
    new_numerical=kernel['roles']['test']['movie_mae']['numerical_clean']
    rows=json.loads((results/'image_rescue_20261126/fixed_split/predictions.json').read_text())
    rows=[r for r in rows if r['role']=='test']
    def key(r):
        return (r['group'],r['target_time'])
    num={key(r):r for r in rows if r['method']=='numerical_clean'}
    old={key(r):r for r in rows if r['method']=='retained_numerical_mixture'}
    order=sorted(num)
    numerical_contrast=contrast(np.array([num[k]['target'] for k in order]),np.array([num[k]['prediction'] for k in order]),
                               np.array([old[k]['prediction'] for k in order]),np.array([k[0] for k in order]))
    summary={'status':'completed_development_no_reliable_image_gain',
             'corrected_neural_fits':60,'superseded_neural_attempts_preserved':60,'kernel_linear_system_fits':8132,
             'historical_test':{'retained_numerical_exact_mixture_mae':anchor,'numerical_kernel_mae':new_numerical,
                                'numerical_kernel_relative_improvement':1-new_numerical/anchor,
                                'motion_image_mean_seed_mae':new_image,'motion_image_relative_improvement':1-new_image/anchor,
                                'motion_image_minus_anchor':motion['historical_test']['image_minus_anchor'],
                                'numerical_kernel_minus_anchor':numerical_contrast,
                                'pixel_image_mean_seed_mae':pixel['historical_test']['mean_seed_movie_mae']['image_clean']},
             'nested':{'kernel':nested_kernel['movie_mae'],'motion':motion['nested']['mean_seed_movie_mae'],'pixel':pixel['nested']['mean_seed_movie_mae']},
             'decision':'Retain numerical default. New candidates are exploratory, not a proven image upgrade.',
             'diagnosis':diagnosis,'selection_coverage':coverage,
             'validation':'190 tests passed; all60 corrected checkpoints reloaded;573 retained artifact hashes reverified; numerical kernel reload exact.'}
    write(out/'summary.json',summary)
    plot_values=[anchor,new_numerical,kernel['roles']['test']['movie_mae']['image_clean'],new_image,pixel['historical_test']['mean_seed_movie_mae']['image_clean']]
    names=['Retained numerical ensemble','New numerical kernel','Spatial image kernel','Motion image head v2','Task-trained image CNN v2']
    colors=['#596579','#21845d','#cf7953','#397cb8','#397cb8']
    fig,axes=plt.subplots(1,2,figsize=(12.8,5.3),gridspec_kw={'width_ratios':[1.1,1]})
    axes[0].barh(names,plot_values,color=colors,height=.62)
    axes[0].invert_yaxis()
    axes[0].axvline(anchor,color='#313b49',linestyle='--',lw=1)
    axes[0].set_xlim(0,.062)
    for i,v in enumerate(plot_values):
        axes[0].text(v+.001,i,f'{v:.5f}',va='center',fontsize=9)
    axes[0].set_title('Historical test: five reused movies',loc='left',fontweight='bold',fontsize=12)
    axes[0].set_xlabel('Movie-balanced MAE (lower is better)')
    stages=[('Kernel: 5 repeats × 5 folds',nested_kernel['movie_mae']),('Motion v2: 5 folds × 3 seeds',motion['nested']['mean_seed_movie_mae']),('Pixel v2: 5 folds × 1 seed',pixel['nested']['mean_seed_movie_mae'])]
    y=np.arange(3)
    axes[1].barh(y-.17,[v['numerical_clean'] for _,v in stages],height=.3,color='#21845d',label='Matched numerical')
    axes[1].barh(y+.17,[v['image_clean'] for _,v in stages],height=.3,color='#397cb8',label='Image')
    axes[1].set_yticks(y,[n for n,_ in stages])
    axes[1].invert_yaxis()
    axes[1].set_xlim(0,.15)
    for i,(_,v) in enumerate(stages):
        axes[1].text(v['numerical_clean']+.002,i-.17,f"{v['numerical_clean']:.4f}",va='center',fontsize=9)
        axes[1].text(v['image_clean']+.002,i+.17,f"{v['image_clean']:.4f}",va='center',fontsize=9)
    axes[1].set_title('Grouped evaluation: 28 eligible movies',loc='left',fontweight='bold',fontsize=12)
    axes[1].set_xlabel('Compare image/numerical within each row')
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc='upper right',
               bbox_to_anchor=(.98,.88), ncol=2, fontsize=9)
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='x',alpha=.15)
        ax.set_axisbelow(True)
    fig.suptitle('A small historical gain did not generalize',fontsize=16,fontweight='bold',x=.03,ha='left')
    fig.text(.03,.025,'Historical image-head bars average five seed errors. Numerical anchor is the retained exact predictive mixture.\nGrouped designs and anchors differ from the historical split; repeated seeds/windows do not add biological units.',fontsize=9,color='#444444')
    fig.tight_layout(rect=(0,.11,1,.92),w_pad=2.5)
    fig.savefig(out/'performance_comparison.png',dpi=180)
    fig.savefig(out/'performance_comparison.pdf')
    plt.close(fig)
    table='\n'.join(f'| {n} | {v:.6f} |' for n,v in zip(names,plot_values))
    report=f'''# Image-model diagnosis and executed improvements — 26 November 2026

**The corrected motion model achieved a small observed historical-test gain, but no reliable image advantage was established.** Its MAE is {new_image:.6f}, compared with {anchor:.6f} for the retained numerical ensemble: {100*(1-new_image/anchor):.2f}% lower. The paired descriptive 95% interval for its MAE difference is [−0.001875, 0.001888], and two of five movies are harmed. It performs worse than the matched numerical control in grouped evaluation. The numerical default remains in place.

The numerical residual candidate reaches {new_numerical:.6f} historical-test MAE ({100*(1-new_numerical/anchor):.2f}% lower than the retained ensemble). This is an observed development gain, not independent confirmation. Its paired difference interval is [{numerical_contrast['descriptive_interval95'][0]:.6f}, {numerical_contrast['descriptive_interval95'][1]:.6f}].

## What was wrong, and what the new evidence says

1. **The original model strongly suppresses images.** Across all 700 fitting steps in the five corrected temporal runs, the median image correction gate was 0.007517. Applied image corrections across eligible selection/calibration/test forecasts had median absolute size 0.001409 and maximum 0.002262, versus a permitted correction of 0.125. The temporal path additionally starts with a small gate and zero projection. These are measured restrictions; removing them did not by itself produce generalizing image gains.
2. **Closed numerical forecasts block image corrections.** The original model structurally cannot reopen its numerical hurdle. Five false-closed eligible predictions correspond to one calibration movie/target repeated across seeds. Separately, the first new neural implementations exposed a local PyTorch issue: `clamp_min` has zero derivative at exact zero in this environment. The regression check caught it. Both affected neural studies were rerun with an unprojected forecast loss and inference-only nonnegative projection. Original attempts remain preserved; their reopening claim is withdrawn.
3. **The original optimization is poorly matched to a tiny point-forecast task.** All 700 recorded fitting steps were clipped at gradient norm1; the median unclipped norm was 13.75. The original distribution loss competes with the MAE-based checkpoint score. This is evidence of constrained optimization, not proof that clipping alone caused poor generalization. The new heads use direct smooth-L1 forecast loss and an explicit residual bound.
4. **Effective supervision and selection coverage are limited.** Only 15 of 18 fitting/meta movies have fixed-horizon labels. The three selection movies cover two of six training conditions. Four of the five historical test movies are control conditions absent from selection. The motion/pixel experiments use 88 training windows and 161 target observations from those same 15 movies, while keeping evaluation movies entirely outside fitting. Additional windows do not create independent biological units.
5. **Images still fail the generalization checks after those repairs.** Spatial features, local motion, direct residual learning, extra causal windows and end-to-end task-trained encoding were tried. In grouped evaluation, replacing/shuffling images often reduces error. This supports weak generalizing incremental image signal under this data/protocol; it does not establish that microscopy images are intrinsically useless.

## Actual experiments and performance

Three stages were executed: spatial/temporal kernel residuals; motion plus frozen-microscopy feature neural heads; and a task-trained spatial CNN with image-only observed-area supervision. The neural stages each include a matched numerical control. There are **60 corrected neural fits**, plus **60 preserved superseded attempts**. The kernel search executed **8,132 small closed-form linear-system fits**, retaining 52 selected models; these are not 8,132 neural training jobs.

The same five historical movies and eight eligible outcomes are used below. Kernel models are deterministic. Neural rows average errors across all five declared seeds. The anchor is the exact retained numerical predictive-mixture median; it is not the older 0.047781 mean-of-seed-errors estimand. New heads supply point forecasts, not calibrated probability distributions.

| Model | Historical test MAE |
|---|---:|
{table}

For the corrected motion image model, the arithmetic point-ensemble MAE is also 0.043831. For the corrected pixel model it is 0.044081. The image models are reported as candidates; choosing the best row after inspecting test scores would be post-hoc model selection, so no image candidate replaces the numerical default.

| Grouped design | Numerical MAE | Image MAE |
|---|---:|---:|
| Kernel, five repeats × five folds | {nested_kernel['movie_mae']['numerical_clean']:.6f} | {nested_kernel['movie_mae']['image_clean']:.6f} |
| Motion v2, five folds × three seeds | {motion['nested']['mean_seed_movie_mae']['numerical_clean']:.6f} | {motion['nested']['mean_seed_movie_mae']['image_clean']:.6f} |
| Pixel v2, five folds × one seed | {pixel['nested']['mean_seed_movie_mae']['numerical_clean']:.6f} | {pixel['nested']['mean_seed_movie_mae']['image_clean']:.6f} |

All 28 acquisitions with eligible original-horizon outcomes contribute; three of 31 acquisitions have none. Both horizons remain with their movie. Kernel tuning refits every transformation within each inner fold. Neural early-stopping groups are separate from fitting and outer evaluation; all sliding windows follow their source movie. Grouped runs use a freshly computed causal linear anchor, never the legacy teacher trained on overlapping movies. Compare image/numerical within each row: these three designs use different partitions or seed counts and are not a single common leaderboard. All outcomes were already development-exposed.

## Reproducibility and delivered artifacts

All 60 corrected neural checkpoints were reloaded and their saved predictions reproduced. All 573 receipt-bound artifacts across the five study directories were rehashed; numerical-kernel reloading reproduces predictions exactly. The suite passes 190 tests. Tests validate implementation and leakage guards; the efficacy conclusions above come from actual forecasts.

- [Machine-readable summary](summary.json), [checkpoint/artifact verification](verification.json), [gradient correction record](gradient_amendment.json).
- [Kernel study](../image_rescue_20261126/receipt.json), [motion v2 study](../motion_rescue_v2_20261126/receipt.json), [pixel v2 study](../pixel_rescue_v2_20261126/receipt.json).
- [Performance figure](performance_comparison.png), [PDF figure](performance_comparison.pdf), [test log](tests_final.log).
- Frozen source, protocols, all selection searches, checkpoints, histories, clean predictions and image interventions remain in each study directory. The historical evolution package is unchanged.

Inference uses saved model weights and training-only transforms. Motion/pixel fixed-split models depend on the previously verified numerical teacher and QPI feature extraction; the new numerical kernel likewise amends that teacher. They are research candidates, not standalone clinically validated models. Optical-flow descriptors use the [official scikit-image iLK implementation](https://scikit-image.org/docs/stable/api/skimage.registration.html#skimage.registration.optical_flow_ilk), with source/version and parameters recorded. They estimate image displacement, not validated cell trajectories or physical migration velocities.

## Remaining requirement for a convincing image gain

A larger source-admitted cohort with authoritative biological grouping and broader condition coverage is still needed. WHAD metadata/annotation admission, controlled access/DTA, and porcine endpoints remain unresolved. Tuning repeatedly on these reused outcomes cannot establish independent benefit. The present work adds tested model changes, actual fitting and small observed development gains, while preserving the stronger negative grouped-evaluation evidence.
'''
    (out/'REPORT.md').write_text(report)
    write(out/'report_provenance.json',{'generator_sha256':sha(__file__),
          'inputs':{str(p.relative_to(results)):sha(p) for p in [results/'image_rescue_20261126/fixed_split/summary.json',results/'image_rescue_20261126/nested/summary.json',results/'motion_rescue_v2_20261126/summary.json',results/'pixel_rescue_v2_20261126/summary.json',out/'verification.json']},
          'report_sha256':sha(out/'REPORT.md'),'figure_sha256':sha(out/'performance_comparison.png')})
    print(json.dumps({'report':str(out/'REPORT.md'),'historical_image_gain_percent':100*(1-new_image/anchor),
                      'historical_numerical_gain_percent':100*(1-new_numerical/anchor),'numerical_contrast':numerical_contrast}))


if __name__=='__main__':
    main()
