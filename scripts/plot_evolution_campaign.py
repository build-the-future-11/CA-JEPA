#!/usr/bin/env python3
"""Plot the reconciled historical development campaign, without seed-as-N inference."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


LABELS = {
    'matrix/evolved_safe_ca_jepa': 'Legacy temporal safe',
    'matrix/safe_residual_ca_jepa': 'Legacy static safe',
    'matrix/residual_numerical': 'Pooled numerical residual',
    'matrix/cnn_gru': 'CNN–GRU',
    'matrix/convlstm': 'ConvLSTM',
    'matrix_repaired_v2/bounded_temporal_ca_jepa': 'Bounded temporal / scratch',
    'matrix_repaired_v2/bounded_static_ca_jepa': 'Bounded static / scratch',
    'matrix_repaired_v2/bounded_numerical': 'Matched numerical anchor',
    'transfer_frozen_v2/bounded_temporal_ca_jepa': 'Bounded temporal / frozen QPI',
    'transfer_finetuned_v2/bounded_temporal_ca_jepa': 'Bounded temporal / tuned QPI',
}


def group_average(seed, condition):
    groups = seed['conditions'][condition]['group_mae']
    return None if groups is None else float(np.mean(list(groups.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    summary = json.loads((args.root / 'campaign_summary.json').read_text())
    if summary['status'] != 'complete_development_only':
        raise RuntimeError('Final scientific figure requires all declared valid runs')
    models = summary['models']
    chosen = summary['selected_image_candidate']
    numeric = summary['selected_numerical_comparator']
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False,
                         'axes.spines.right': False, 'pdf.fonttype': 42})
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), layout='constrained')
    ax = axes[0, 0]
    keys = list(LABELS)
    for i, key in enumerate(keys):
        errors = [group_average(seed, 'test_clean') for seed in models[key]['seeds']]
        if any(x is None for x in errors):
            raise RuntimeError(f'Eligible failed predictions in {key}: plot must not silently drop them')
        color = '#007a78' if key == chosen else '#945b10' if key == numeric else '#75808b'
        ax.scatter(errors, i + np.linspace(-.13, .13, len(errors)), s=20, color=color, alpha=.7)
        ax.scatter(np.mean(errors), i, marker='D', s=55, color=color, edgecolor='white', zorder=3)
    ax.set_yticks(range(len(keys)), [LABELS[k] for k in keys])
    ax.invert_yaxis()
    ax.set(xlabel='Movie-balanced test MAE (normalized gap area)',
           title='A  All ten arms: five seed fits each')
    ax.grid(axis='x', alpha=.15)

    ax = axes[0, 1]
    comparison = summary['comparisons'][chosen]['against_selection_chosen_numerical']
    differences = comparison['group_differences']
    ax.barh(list(differences), list(differences.values()),
            color=['#007a78' if x <= 0 else '#b45536' for x in differences.values()])
    ax.axvline(0, color='#333333', lw=1)
    ax.set_title('B  Selection-chosen models: each historical movie')
    ax.set_xlabel('Image minus numerical MAE; negative favors images\n'
                  f"Mean {comparison['mean_difference']:+.5f}; descriptive movie bootstrap 95% interval\n"
                  f"{comparison['interval95'][0]:+.5f} to {comparison['interval95'][1]:+.5f}", fontsize=9)

    ax = axes[1, 0]
    conditions = ['test_clean', 'test_image_absent', 'test_image_shuffled', 'test_temporal_static']
    condition_labels = ['Clean', 'Images absent', 'Donor shuffle', 'Repeated first frame']
    for i, condition in enumerate(conditions):
        errors = [group_average(seed, condition) for seed in models[chosen]['seeds']]
        ax.scatter(np.repeat(i, len(errors)), errors, color='#007a78', s=24, alpha=.65)
        ax.scatter(i, np.mean(errors), marker='D', s=55, color='#007a78', edgecolor='white', zorder=3)
    ax.set_xticks(range(len(conditions)), condition_labels, rotation=14)
    ax.set(ylabel='Movie-balanced test MAE', title='C  Image interventions in the selected image arm')
    ax.grid(axis='y', alpha=.15)

    ax = axes[1, 1]
    horizon_values = {}
    for key in [chosen, numeric]:
        if key not in models:
            raise RuntimeError('Plotting a selected non-neural comparator requires its retained horizon predictions')
        seeds = models[key]['seeds']
        horizons = list(seeds[0]['conditions']['test_clean']['per_horizon_mae'])
        horizon_values[key] = [float(np.mean([s['conditions']['test_clean']['per_horizon_mae'][h]
                                            for s in seeds])) for h in horizons]
        ax.plot([float(h) for h in horizons], horizon_values[key], 'o-',
                color='#007a78' if key == chosen else '#945b10', label=LABELS[key])
    ax.set_xticks([24, 36])
    ax.set(xlabel='Forecast acquisition index (cutoff = 12)', ylabel='Mean seed movie MAE',
           title='D  Forecast horizon; indices are not verified hours')
    ax.legend(fontsize=9)
    ax.grid(alpha=.15)
    fig.suptitle('CA-JEPA: completed development experiments, no independent confirmation', fontsize=16)
    fig.supxlabel('Five reused acquisition movies; eight eligible outcomes. Preparation/plate/well hierarchy is unresolved.\n'
                  'Dots show seed fits, diamonds show their mean. Seeds are not independent biological replicates.',
                  fontsize=10)
    output = args.root / 'figures'
    output.mkdir(exist_ok=True)
    for extension in ['png', 'pdf']:
        fig.savefig(output / f'development_campaign.{extension}', dpi=180)
    (output / 'figure_provenance.json').write_text(json.dumps({
        'source': 'campaign_summary.json', 'selected_image': chosen,
        'selected_numerical': numeric, 'estimand': 'mean seed movie-balanced MAE',
        'group_contrast': comparison, 'horizon_values': horizon_values,
        'claim_boundary': summary['claim_boundary'],
    }, indent=2) + '\n')
    plt.close(fig)
    print(output)


if __name__ == '__main__':
    main()
