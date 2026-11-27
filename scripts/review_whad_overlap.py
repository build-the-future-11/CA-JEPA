#!/usr/bin/env python3
"""Make a source-bound visual review of the completed WHAD overlap screen."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import zipfile

os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/ca_jepa_mplcache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import tifffile


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root = Path('data_registry/whad_image_audit_20261126')
    summary = json.loads((root / 'summary.json').read_text())
    for source, key in [('scripts/audit_whad_image_overlap.py', 'script_sha256'),
                        ('src/ca_jepa/biological.py', 'fingerprint_module_sha256')]:
        if sha(source) != summary[key]:
            raise ValueError('Audit source changed before preservation')
        destination = root / 'source_snapshot' / source
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    rows = {r['member']: r for r in map(json.loads, (root / 'image_quality.jsonl').read_text().splitlines())}
    candidate, = summary['cross_source_candidates']
    match, = candidate['dhash_matches']
    duplicate = next(g for g in summary['within_whad_equal_comparison_pixels'] if not rows[g[0]]['constant'])
    archive_path = Path('data/external/whad_camad/whad_camad.zip')
    reference_name = match['reference'].split('!/', 1)[1]
    huvec, = Path('data/external/source').rglob('dataset.zip')
    members = [candidate['member'], *duplicate]
    panels = []
    with zipfile.ZipFile(archive_path) as archive:
        for name in members:
            payload = archive.read(name)
            if hashlib.sha256(payload).hexdigest() != rows[name]['raw_sha256']:
                raise ValueError('Reviewed WHAD image differs from audit')
            panels.append(tifffile.imread(io.BytesIO(payload)))
    with zipfile.ZipFile(huvec) as archive:
        payload = archive.read(reference_name)
        reference = next(r for r in json.loads((root / 'reference_index.json').read_text()) if r['id'] == match['reference'])
        if hashlib.sha256(payload).hexdigest() != reference['raw_sha256']:
            raise ValueError('Reviewed HUVEC image differs from audit')
        with Image.open(io.BytesIO(payload)) as image:
            reference_pixels = np.asarray(image.convert('L'))
    fig, axes = plt.subplots(2, 2, figsize=(12, 10), constrained_layout=True)
    titles = ['WHAD: near-hash candidate', f'HUVEC: dHash distance {match["distance"]}/64',
              'WHAD: folder p4, acquisition index 0', 'WHAD: folder p5, acquisition index 0']
    for axis, pixels, title in zip(axes.flat, [panels[0], reference_pixels, panels[1], panels[2]], titles):
        axis.imshow(pixels, cmap='gray', vmin=0, vmax=255)
        axis.set_title(title, fontsize=11)
        axis.axis('off')
    fig.suptitle('WHAD overlap review: perceptual candidate and exact pixel duplicate\n'
                 'Source microscopy images; identity and biological-parent mapping unresolved', fontsize=13)
    fig.savefig(root / 'overlap_review.png', dpi=140)
    plt.close(fig)
    record = {'status': 'visual_review_pending', 'summary_sha256': sha(root / 'summary.json'),
              'script_sha256': sha(__file__), 'figure_sha256': sha(root / 'overlap_review.png'),
              'whad_members': members, 'huvec_reference': match['reference'],
              'duplicate_maximum_absolute_pixel_difference': int(np.abs(panels[1].astype(int) - panels[2].astype(int)).max()),
              'claim_boundary': 'Visual overlap review only; no automatic admission, exclusions, biological identity or new forecasting result.'}
    (root / 'overlap_review.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
