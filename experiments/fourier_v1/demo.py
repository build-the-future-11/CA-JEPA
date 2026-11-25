"""Visualize a real fitting-prefix frame; no training or test-set selection."""
from pathlib import Path
import hashlib
import json
import numpy as np
import torch
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import ChannelFrequencyComposer


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    root = Path(__file__).resolve().parents[2]
    out = Path(__file__).resolve().parent / 'output'
    out.mkdir(exist_ok=True)
    dataset = root / 'data/public/processed_index_256'
    split_path = root / 'results/continuation_20261119/splits.json'
    split = json.loads(split_path.read_text())
    manifest_path = dataset / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    group = split['fit'][0]
    record = next(r for r in manifest['records'] if r['experiment_id'] == group)
    source = dataset / record['file']
    assert digest(source) == record['sha256']
    with np.load(source, allow_pickle=False) as arrays:
        eligible = np.flatnonzero(arrays['image_mask'] & (arrays['times'] <= 12))
        frame = int(eligible[0])
        x = torch.from_numpy(arrays['images'][frame:frame + 1].copy()).float()
        coordinate = float(arrays['times'][frame])
    torch.manual_seed(101)
    torch.set_num_threads(1)
    model = ChannelFrequencyComposer(('measured_grayscale',)).eval()
    with torch.no_grad():
        result = model(x)
    reconstruction_error = float((result['reconstruction'] - x).abs().max())
    assert reconstruction_error < 2e-6
    images = [x[0, 0].numpy(), *[result['bands'][0, k, 0].numpy() for k in range(3)],
              result['reconstruction'][0, 0].numpy(),
              (result['reconstruction'] - x)[0, 0].numpy()]
    titles = ['Measured grayscale input', 'Coarse spatial band', 'Intermediate spatial band',
              'Fine spatial band', 'Sum of all bands', 'Reconstruction error']
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})
    fig, axes = plt.subplots(2, 3, figsize=(11, 7.4), constrained_layout=True)
    for i, (ax, im, title) in enumerate(zip(axes.flat, images, titles)):
        if i in (0, 4):
            art = ax.imshow(im, cmap='gray', vmin=images[0].min(), vmax=images[0].max())
        else:
            limit = max(float(np.abs(im).max()), 1e-9)
            art = ax.imshow(im, cmap='RdBu_r', vmin=-limit, vmax=limit)
        ax.set_title(title)
        ax.axis('off')
        fig.colorbar(art, ax=ax, shrink=.72, format='%.2g')
    fig.suptitle(f'{group}, acquisition index {coordinate:g}: one measured channel\n'
                 'Spatial bands use individual signed color scales; no biological layers inferred', fontsize=12)
    fig.savefig(out / 'decomposition.png', dpi=160)
    fig.savefig(out / 'decomposition.pdf')
    plt.close(fig)
    core = hashlib.sha256()
    for path in sorted((root / 'src/ca_jepa').glob('*.py')):
        core.update(path.name.encode()); core.update(path.read_bytes())
    expected = json.loads((root / 'results/continuation_20261119/repair_v3/plan.json').read_text())['source_sha256']
    assert core.hexdigest() == expected
    receipt = {
        'status': 'verified_decomposition_demo', 'training_performed': False,
        'group': group, 'split_role': 'fit', 'acquisition_index': coordinate,
        'image_shape': list(x.shape), 'actual_measured_channels': 1,
        'maximum_absolute_reconstruction_error': reconstruction_error,
        'initial_gain_range': [float(result['gains'].min()), float(result['gains'].max())],
        'cutoffs_cycles_per_pixel': result['cutoffs_cycles_per_pixel'].tolist(),
        'model_parameters': sum(p.numel() for p in model.parameters()),
        'released_CA_source_unchanged': True, 'released_source_sha256': core.hexdigest(),
        'input_sha256': {str(p.relative_to(root)): digest(p) for p in
                         (source, manifest_path, split_path, Path(__file__), Path(__file__).with_name('model.py'))},
        'claim_boundary': 'Real grayscale fitting-prefix demonstration and synthetic multichannel software tests only. No measured multichannel corpus, trained Fourier forecaster, or accuracy gain is claimed.'}
    (out / 'demo_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'input_sha256'}, indent=2))


if __name__ == '__main__':
    main()
