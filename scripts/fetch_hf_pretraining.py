#!/usr/bin/env python3
"""Acquire only license-audited QPI train/validation fields at a pinned revision."""
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import time
from urllib.request import urlopen


REVISION='ed89d1d0e2761e3fe650593fd4a87a937cfeb981'
BASE=f'https://huggingface.co/datasets/einarolafsson/live-cell-segmentation-dataset/resolve/{REVISION}/'


def main():
    root=Path('data/external/hf_qpi_20261126');root.mkdir(parents=True,exist_ok=True)
    metadata=json.loads(Path('data_registry/qpi_source_20261126.json').read_text())
    if metadata['metadata']['license']['id']!='cc-by-4.0':raise ValueError('Original license changed')
    splits={r['name']:r for r in csv.DictReader(open('data_registry/hf_splits_20261126.csv'))
            if r['source']=='qpi_phase_adherent' and r['split'] in ('train','valid')}
    files=json.loads(Path('data_registry/hf_qpi_files_20261126.json').read_text())
    selected=[f for f in files if Path(f['path']).stem in splits]
    if len(selected)!=len(splits):raise ValueError('Incomplete pinned file/split join')
    if sum(f['size'] for f in selected)>800_000_000:raise ValueError('Declared resource budget exceeded')
    def fetch(item):
        destination=root/Path(item['path']).name
        digest=item['lfs']['oid']
        if destination.exists() and hashlib.sha256(destination.read_bytes()).hexdigest()==digest:payload=None
        else:
            for attempt in range(3):
                try:
                    with urlopen(BASE+item['path'],timeout=45) as response:payload=response.read(item['size']+1)
                    if len(payload)!=item['size'] or hashlib.sha256(payload).hexdigest()!=digest:raise ValueError('Content hash/size mismatch')
                    destination.write_bytes(payload);break
                except Exception:
                    if attempt==2:raise
                    time.sleep(1)
        return {**splits[Path(item['path']).stem], 'path':str(destination),'sha256':digest,'bytes':item['size'],'revision':REVISION,'license':'CC-BY-4.0'}
    receipts=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for row in pool.map(fetch,selected):
            receipts.append(row)
            if len(receipts)%25==0:print(f'verified {len(receipts)}/{len(selected)}',flush=True)
    groups={}
    for row in receipts:groups.setdefault(row['group'],set()).add(row['split'])
    if any(len(v)>1 for v in groups.values()):raise ValueError('Acquisition split leakage')
    report={'status':'download_verified','revision':REVISION,'source_doi':'10.5281/zenodo.5153251',
            'license':'CC-BY-4.0','test_images_downloaded':0,'rows':receipts,'bytes':sum(r['bytes'] for r in receipts)}
    (root/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))


if __name__=='__main__':main()
