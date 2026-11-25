#!/usr/bin/env python3
"""Re-decode original microscopy at a new resolution, one archive at a time."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from prepare_public_data import convert

p=argparse.ArgumentParser();p.add_argument('--size',type=int,required=True);p.add_argument('--output',required=True);args=p.parse_args()
source=Path('data/public/source');reference=Path('data/public/processed_index');out=Path(args.output)
out.mkdir(parents=True,exist_ok=True)
if (out/'manifest.json').exists():raise FileExistsError('Retain existing resolution dataset')
catalog={r['file_name']:r for r in json.loads((source/'gigadb_files.json').read_text())['data']['data'] if r['file_name'].endswith('.tar.gz')}
old=json.loads((reference/'manifest.json').read_text());records=[];audits=[]
for i,record in enumerate(old['records']):
    name=record['experiment_id']+'.tar.gz';tr,audit=convert(source/name,catalog[name],args.size,'index')
    with np.load(reference/record['file'],allow_pickle=False) as ref:
        for key in ('times','target','target_mask','image_mask','metadata'):
            if not np.array_equal(getattr(tr,key),ref[key]):raise RuntimeError(f'Resolution changed {name}:{key}')
    filename=f'trajectory_{i:05d}.npz';path=out/filename
    np.savez_compressed(path,**{k:getattr(tr,k) for k in ('times','images','target','target_mask','image_mask','metadata')})
    records.append({**record,'file':filename,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()});audits.append(audit)
    print(tr.experiment_id,args.size,'verified unchanged labels/clocks/masks',flush=True)
(out/'manifest.json').write_text(json.dumps({'schema_version':1,'records':records},indent=2)+'\n')
(out/'acquisition_audit.json').write_text(json.dumps({'expected_movies':31,'converted_movies':len(records),'failures':[],'movies':audits,'resolution':args.size,'redecoded_from_original_archives':True,'labels_clocks_masks_equal_64px':True},indent=2)+'\n')
