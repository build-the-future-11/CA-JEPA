#!/usr/bin/env python3
"""Show all test trajectories and retained forecasts; never used for model selection."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
directory = root / 'results/continuation_20261119'
split = json.loads((directory / 'splits.json').read_text())
manifest = json.loads((root / 'data/public/processed_index/manifest.json').read_text())
records = {r['experiment_id']: r for r in manifest['records']}
new = json.loads((root / 'results/public_256_residual_v3/ensembles/residual_ca_jepa_test_clean.json').read_text())
numerical = json.loads((root / 'results/public_256_residual_v3/ensembles/residual_numerical_test_clean.json').read_text())
old = json.loads((root / 'results/public_full_capacity_v1/ensembles/ca_jepa_test_clean.json').read_text())
with np.load(root / 'results/public_256_residual_v3/constant_rate_predictions.npz', allow_pickle=False) as a:
    rate = {str(g): a['prediction'][i] for i, g in enumerate(a['groups'])}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8,
                     'axes.spines.top': False, 'axes.spines.right': False})
fig, axes = plt.subplots(2, 3, figsize=(10, 5.2), sharex=True, sharey=True)
for ax, group in zip(axes.flat, sorted(split['test'])):
    with np.load(root / 'data/public/processed_index' / records[group]['file'], allow_pickle=False) as a:
        times, target, mask = a['times'], a['target'], a['target_mask']
        prefix = mask & (times <= 12)
        suffix = mask & (times >= 12) & (times <= 36)
        ax.plot(times[prefix], target[prefix], color='#184c6a', lw=2, label='Observed prefix')
        ax.plot(times[suffix], target[suffix], color='#333333', lw=1.5, label='Later reference')
    ax.axvline(12, color='#999999', ls=':', lw=1)
    eligible = {r['target_time'] for r in new if r['group'] == group and r['eligible']}
    keep = [i for i, t in enumerate([24, 36]) if t in eligible]
    ax.plot(np.array([24, 36])[keep], rate[group][keep], 's--', color='#7c7c7c', ms=4, label='Constant rate')
    for rows, color, marker, label in [(old, '#ce8b2c', 'x', 'Original CA, 64 px'),
                                       (new, '#b94343', 'o', 'Residual CA, 256 px'),
                                       (numerical, '#39835b', '^', 'Numerical residual')]:
        selected = [r for r in rows if r['group'] == group and r['eligible'] and not r['failure']]
        ax.plot([r['target_time'] for r in selected], [r['prediction'] for r in selected],
                marker, color=color, ms=5, linestyle='none', label=label)
    ax.set_title(group); ax.set_xlim(0, 38); ax.set_ylim(-.03, 1.15)
    ax.set_xticks([0, 12, 24, 36]); ax.grid(alpha=.12)
axes[1, 2].axis('off')
handles, labels = axes[0, 0].get_legend_handles_labels()
axes[1, 2].legend(handles, labels, loc='center left', frameon=False)
for ax in axes[1, :2]: ax.set_xlabel('Acquisition index')
for ax in axes[:, 0]: ax.set_ylabel('Normalized wound area')
fig.tight_layout()
fig.savefig(directory / 'forecast_diagnostics_v3.pdf')
fig.savefig(directory / 'forecast_diagnostics_v3.png', dpi=180)
plt.close(fig)
print(directory / 'forecast_diagnostics_v3.pdf')
