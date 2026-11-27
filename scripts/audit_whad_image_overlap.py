#!/usr/bin/env python3
"""Stream WHAD image quality and overlap candidates; never infer biological identity."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import zipfile

import numpy as np
from PIL import Image
import tifffile

from ca_jepa.biological import perceptual_hash


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(pixels):
    pixels = np.asarray(pixels)
    if pixels.ndim != 2 or not pixels.size or not np.isfinite(pixels).all():
        raise ValueError('Finite nonempty grayscale image required')
    return {'comparison_shape': list(pixels.shape),
            'comparison_pixel_sha256': digest(str(pixels.shape).encode() + pixels.tobytes()),
            'dhash': perceptual_hash(pixels), 'constant': bool(pixels.min() == pixels.max())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--archive-audit', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    audit = json.loads(args.archive_audit.read_text())
    if (audit['status'] != 'raw_archive_verified_not_admitted'
            or args.archive.stat().st_size != audit['bytes']
            or str(args.archive.resolve()) != audit['archive']):
        raise ValueError('A completed integrity audit for this archive is required')
    args.output.mkdir(parents=True, exist_ok=False)
    references, containers = [], []
    for path in sorted(Path('data/public/processed_index').glob('*.npz')):
        sha = digest(path.read_bytes())
        containers.append({'path': str(path), 'sha256': sha})
        with np.load(path, allow_pickle=False) as data:
            images, valid = data['images'], data['image_mask']
            for index in np.flatnonzero(valid):
                raw = images[index, 0]
                if not np.isfinite(raw).all():
                    raise ValueError('Nonfinite admitted GigaDB reference image')
                pixels = (raw * 255).clip(0, 255).astype('uint8')
                references.append({'id': f'giga::{path.name}::{index}', 'source': 'giga',
                                   'container_sha256': sha, **fingerprint(pixels)})
    manifest = Path('data_registry/huvec_skov3_segmentation_manifest.csv')
    with manifest.open() as stream:
        rows = list(csv.DictReader(stream))
    archives = list(Path('data/external/source').rglob('dataset.zip'))
    if len(archives) != 1:
        raise ValueError('Expected one admitted HUVEC image archive')
    with zipfile.ZipFile(archives[0]) as archive:
        for row in rows:
            payload = archive.read(row['image_path'].split('!/', 1)[1])
            if digest(payload) != row['image_sha256']:
                raise ValueError('HUVEC reference changed')
            with Image.open(io.BytesIO(payload)) as image:
                pixels = np.asarray(image.convert('L'))
            references.append({'id': 'huvec::' + row['image_path'], 'source': 'huvec',
                               'raw_sha256': row['image_sha256'], **fingerprint(pixels)})
    hf_path = Path('data/external/hf_qpi_20261126/receipt.json')
    hf = json.loads(hf_path.read_text())
    for row in hf['rows']:
        payload = Path(row['path']).read_bytes()
        if digest(payload) != row['sha256']:
            raise ValueError('QPI pretraining reference changed')
        raw = tifffile.imread(io.BytesIO(payload)).astype(float)
        if not np.isfinite(raw).all():
            raise ValueError('Nonfinite QPI image')
        low, high = np.percentile(raw, [1, 99])
        pixels = np.clip((raw - low) / max(high - low, 1e-6) * 255, 0, 255).astype('uint8')
        references.append({'id': 'qpi::' + row['name'], 'source': 'qpi_pretraining',
                           'raw_sha256': row['sha256'], **fingerprint(pixels)})
    (args.output / 'reference_index.json').write_text(json.dumps(references, indent=2) + '\n')
    candidates = [(r['id'], int(r['dhash'], 16)) for r in references if not r['constant']]
    raw_index, pixel_index = defaultdict(list), defaultdict(list)
    for row in references:
        if row.get('raw_sha256'):
            raw_index[row['raw_sha256']].append(row['id'])
        if not row['constant']:
            pixel_index[row['comparison_pixel_sha256']].append(row['id'])
    failures, overlap, constants, duplicates = [], [], [], defaultdict(list)
    print(f'Prepared {len(references)} reference fingerprints', flush=True)
    with zipfile.ZipFile(args.archive) as archive, (args.output / 'image_quality.jsonl').open('w') as output:
        members = sorted(n for n in archive.namelist() if n.startswith('whad/images/') and n.endswith('.tif')
                         and not any(p.startswith('._') or p == '__MACOSX' for p in PurePosixPath(n).parts))
        for index, name in enumerate(members):
            payload = archive.read(name)
            row = {'member': name, 'raw_sha256': digest(payload)}
            try:
                with tifffile.TiffFile(io.BytesIO(payload)) as image:
                    if len(image.pages) != 1:
                        raise ValueError('Expected one page per image file')
                    pixels = image.pages[0].asarray()
                if pixels.dtype != np.uint8:
                    raise ValueError(f'Unexpected WHAD dtype: {pixels.dtype}')
                row.update(fingerprint(pixels), pixel_minimum=int(pixels.min()), pixel_maximum=int(pixels.max()))
                duplicates[row['comparison_pixel_sha256']].append(name)
                if row['constant']:
                    constants.append(name)
                    matches = []
                else:
                    value = int(row['dhash'], 16)
                    matches = [{'reference': identity, 'distance': (value ^ code).bit_count()}
                               for identity, code in candidates if (value ^ code).bit_count() <= 4]
                byte_matches = raw_index[row['raw_sha256']]
                pixel_matches = pixel_index.get(row['comparison_pixel_sha256'], []) if not row['constant'] else []
                if matches or byte_matches or pixel_matches:
                    overlap.append({'member': name, 'dhash_matches': matches,
                                    'exact_raw_byte_matches': byte_matches,
                                    'comparison_pixel_matches': pixel_matches})
                row['status'] = 'constant_image_quality_flag' if row['constant'] else 'decoded'
            except Exception as error:
                row.update(status='decode_or_format_failure', error=f'{type(error).__name__}: {error}')
                failures.append(row)
            output.write(json.dumps(row, allow_nan=False) + '\n')
            if (index + 1) % 250 == 0:
                output.flush()
                print(f'Screened {index + 1}/{len(members)} WHAD images', flush=True)
    result = {'status': 'complete_image_screen_requires_admission_review',
              'utc': datetime.now(timezone.utc).isoformat(), 'archive_sha256': audit['local_sha256'],
              'archive_audit_sha256': digest(args.archive_audit.read_bytes()),
              'script_sha256': digest(Path(__file__).read_bytes()),
              'fingerprint_module_sha256': digest(Path('src/ca_jepa/biological.py').read_bytes()),
              'reference_count': len(references), 'reference_sources': dict(Counter(r['source'] for r in references)),
              'reference_constant_images': sum(r['constant'] for r in references), 'giga_reference_containers': containers,
              'huvec_manifest_sha256': digest(manifest.read_bytes()), 'qpi_receipt_sha256': digest(hf_path.read_bytes()),
              'reference_index_sha256': digest((args.output / 'reference_index.json').read_bytes()),
              'image_quality_sha256': digest((args.output / 'image_quality.jsonl').read_bytes()),
              'screened_images': len(members), 'constant_images': len(constants), 'constant_members': constants,
              'decode_or_format_failures': failures, 'cross_source_candidate_images': len(overlap),
              'cross_source_candidates': overlap,
              'within_whad_equal_comparison_pixels': [names for names in duplicates.values() if len(names) > 1],
              'dhash_distance_threshold': 4,
              'transformations': 'GigaDB: admitted64px arrays scaled to uint8; HUVEC: decoded grayscale; QPI: source1st/99th percentiles to uint8; WHAD: source uint8. All dHash fingerprints resize to9x8. Constant images are flagged separately and excluded from uninformative near-match screening.',
              'claim_boundary': 'Overlap candidates and image-quality flags only; not proof that all transformed duplicates are absent, no biological identity inferred, no automatic exclusions or model refits, no confirmation outcomes accessed.'}
    (args.output / 'summary.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ['constant_members', 'cross_source_candidates',
                      'within_whad_equal_comparison_pixels', 'giga_reference_containers', 'decode_or_format_failures']}, indent=2))


if __name__ == '__main__':
    main()
