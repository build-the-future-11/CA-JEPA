#!/usr/bin/env python3
"""Assemble a local review bundle with the complete current replay input closure.

No credentials, correspondence, restricted data, environment binaries or publication
actions. A supplied archive is checked file-by-file before delivery.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    source=Path(__file__).resolve().parents[1]
    destination=args.output.resolve()
    destination.mkdir(parents=True,exist_ok=False)
    bundle=destination/'bundle'
    bundle.mkdir()

    def copy(relative, target=None):
        path=source/relative
        dest=bundle/(target or relative)
        dest.parent.mkdir(parents=True,exist_ok=True)
        if path.is_dir():
            shutil.copytree(path,dest,ignore=shutil.ignore_patterns('__pycache__','.DS_Store','*.zip','*.log'),dirs_exist_ok=True)
        else:
            shutil.copy2(path,dest)

    for name in ['pyproject.toml','requirements-preprint.in','requirements-preprint.lock','src','scripts','tests','configs','manuscript/preprint_20261126']:
        copy(name)
    for name in ['PREPRINT_REPRODUCTION_20261126.md','PREPRINT_COMPLETION_20261126.md','MODEL_CARD_PREPRINT_20261126.md','DATA_ATTRIBUTION_PREPRINT_20261126.md']:
        copy('docs/'+name)
    copy('docs/PREPRINT_REPRODUCTION_20261126.md','REPRODUCE.md')
    copy('docs/DATA_ATTRIBUTION_PREPRINT_20261126.md','DATA_ATTRIBUTION.md')
    copy('output/pdf/CA_JEPA_Incremental_Image_Audit_20261126.pdf')
    copy('data/public/processed_index_256')
    for name in ['download_manifest.json','gigadb_files.json','gigadb_dataset.json','source_integrity_resolution.json']:
        copy('data/public/source/'+name)
    for name in ['gigadb_rights_recheck_20261126.json','qpi_source_20261126.json','hf_manifest_20261126.csv','hf_splits_20261126.csv','hf_sources_20261126.md']:
        copy('data_registry/'+name)
    for name in ['image_rescue_20261126','motion_rescue_20261126','pixel_rescue_20261126','motion_rescue_v2_20261126','pixel_rescue_v2_20261126','series_sensitivity_20261126']:
        copy('results/'+name)
    # Old studies are upstream dependencies, not a claim to include the entire evolution matrix.
    copy('results/evolution_20261126/splits.json')
    copy('results/evolution_20261126/microscopy_pretraining')
    copy('results/evolution_20261126/matrix_repaired_v2/bounded_numerical')
    for seed in [11,23,37,51,71]:
        prefix=f'results/evolution_20261126/matrix_repaired_v2/bounded_temporal_ca_jepa/seed_{seed}/'
        for name in ['history.json','predictions_select_clean.json','predictions_calibration_clean.json','predictions_test_clean.json']:
            copy(prefix+name)
    for name in ['REPORT.md','summary.json','verification.json','gradient_amendment.json','environment.json','tests_final.log']:
        copy('results/image_improvement_20261126/'+name)
    # Current verification evidence only, excluding environments and duplicate refit weights/caches.
    audit=source/'results/preprint_completion_20261126'
    for path in audit.glob('*.json'):
        copy(str(path.relative_to(source)))
    copy('results/preprint_completion_20261126/full_replay')
    for family in ['kernel','motion','pixel']:
        prefix=f'results/preprint_completion_20261126/refit/{family}/'
        for name in ['receipt.json','fit_started.json']:
            copy(prefix+name)
        for name in (['fixed_split/predictions.json','nested/predictions.json'] if family=='kernel' else ['predictions.json','run_records.json']):
            copy(prefix+name)
        copy(f'results/preprint_completion_20261126/refit/{family}.log')
    (bundle/'README.md').write_text('''# CA-JEPA image-utility investigation - local review bundle

Read `output/pdf/CA_JEPA_Incremental_Image_Audit_20261126.pdf`, then `REPRODUCE.md`.
The paper is an author-review draft. No public upload, external replication, or biological confirmation is claimed.

This bundle contains corrected and superseded study evidence, source snapshots, 31 processed source acquisitions, causal feature caches, five numerical-teacher checkpoints, and the QPI encoder. It repairs the earlier lightweight supplement's missing replay dependencies. The complete original 50-run evolution campaign, raw acquisition archives, raw QPI pretraining images, and environment binaries are not included. Selected teacher and diagnostic dependencies are included; refit receipts describe local refits whose duplicate weights are omitted. See the reproduction guide for exact boundaries.

`SHA256SUMS.json` binds every delivered file except itself. `bundle_replay/` records replay from this relocated bundle. Fresh environment refits and feature rebuilds are documented under `results/preprint_completion_20261126/`. Do not count reproduction jobs as new scientific evidence.

Data retain their original source terms and attribution in `DATA_ATTRIBUTION.md`. No public software or manuscript license has been selected on the author's behalf. Author declarations and dataset redistribution caveats must be resolved before public release. Credentials, correspondence, access agreements and restricted data are excluded.
''')
    # Force imports from the relocated code, then verify every model and evidence table.
    import os
    env=dict(os.environ,PYTHONPATH=str(bundle/'src'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    with (destination/'bundle_replay.log').open('w') as log:
        subprocess.run([sys.executable,str(bundle/'scripts/replay_preprint.py'),'--output',str(bundle/'bundle_replay')],
                       cwd=bundle,env=env,check=True,stdout=log,stderr=subprocess.STDOUT)
    manifest={str(p.relative_to(bundle)):sha(p) for p in sorted(bundle.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
    (bundle/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
    archive=destination/'CA_JEPA_Preprint_Review_20261126.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name in [*manifest,'SHA256SUMS.json']:
            z.write(bundle/name,name)
    with zipfile.ZipFile(archive) as z:
        assert len(z.namelist())==len(manifest)+1
        for name,expected in manifest.items():
            with z.open(name) as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest()==expected,name
        assert json.loads(z.read('SHA256SUMS.json'))==manifest
    receipt={'status':'verified_local_review_bundle','archive':str(archive),'archive_sha256':sha(archive),
             'archive_bytes':archive.stat().st_size,'files_verified':len(manifest),'zip_members':len(manifest)+1,
             'relocated_replay':json.loads((bundle/'bundle_replay/all_checkpoints.json').read_text())['status'],
             'scope':'Author-review draft and local reproducibility, not publication or independent biological confirmation'}
    (destination/'delivery_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    (audit/'delivery_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    main()
