#!/usr/bin/env python3
"""Conservative image-only overlap screening; retain every exclusion explicitly."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
from PIL import Image
import tifffile

from ca_jepa.biological import perceptual_hash
from ca_jepa.data import load_trajectories


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    receipt=json.loads(args.receipt.read_text());references=[]
    for tr in load_trajectories('data/public/processed_index'):
        for i,image in enumerate(tr.images):
            if tr.image_mask[i]:references.append((f'giga::{tr.field_id}::{i}',perceptual_hash((image[0]*255).clip(0,255).astype('uint8'))))
    manifest=list(csv.DictReader(open('data_registry/huvec_skov3_segmentation_manifest.csv')))
    archives=list(Path('data/external/source').rglob('dataset.zip'))
    if len(archives)!=1:raise ValueError('Expected one already admitted HUVEC image archive')
    raw_hashes={r['image_sha256'] for r in manifest}
    with zipfile.ZipFile(archives[0]) as archive:
        for row in manifest:
            payload=archive.read(row['image_path'].split('!/',1)[1])
            if hashlib.sha256(payload).hexdigest()!=row['image_sha256']:raise ValueError('Forecast image digest changed')
            references.append((row['image_sha256'],perceptual_hash(np.asarray(Image.open(io.BytesIO(payload)).convert('L')))))
    refints=[(name,int(h,16)) for name,h in references]
    included=[];excluded=[]
    for row in receipt['rows']:
        raw=tifffile.imread(row['path']).astype(float);low,high=np.percentile(raw,[1,99])
        scaled=np.clip((raw-low)/max(high-low,1e-6)*255,0,255).astype('uint8')
        phash=perceptual_hash(scaled);value=int(phash,16)
        matches=[{'reference':name,'hamming_distance':(value^ref).bit_count()} for name,ref in refints if (value^ref).bit_count()<=4]
        if row['sha256'] in raw_hashes:matches.append({'reference':row['sha256'],'exact':True})
        if matches:excluded.append({**row,'reason':'conservative_overlap_candidate','matches':matches})
        else:included.append({**row,'perceptual_hash':phash})
    result={**receipt,'rows':included,'excluded':excluded,'overlap_screen':{'references':len(references),'distance_threshold':4,
            'excluded_fields':len(excluded),'source_receipt_sha256':hashlib.sha256(args.receipt.read_bytes()).hexdigest(),
            'limitation':'Exact hashes plus dHash screen; no proof of absence of all transformed duplicates.'}}
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result['overlap_screen'],indent=2))


if __name__=='__main__':main()
