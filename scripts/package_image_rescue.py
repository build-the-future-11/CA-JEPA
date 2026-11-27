#!/usr/bin/env python3
"""Package completed experiments without altering immutable study artifacts."""
import hashlib
import importlib.metadata
import json
import platform
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from prepare_image_rescue import sha, write


def main():
    project=Path(__file__).resolve().parents[1]
    audit=project/'results/image_improvement_20261126'
    delivery=Path('/Users/ryan/.codex/visualizations/2026/11/26/01a215ce-4ae9-7630-a421-c38646e2f407/ca_jepa_image_improvement_20261126')
    delivery.mkdir(exist_ok=False)
    assert json.loads((audit/'verification.json').read_text())['status']=='passed'
    assert '190 passed in 14.56s' in (audit/'tests_final.log').read_text()
    write(audit/'visual_review.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':'visually_reviewed',
          'figure_sha256':sha(audit/'performance_comparison.png'),
          'checks':['All five historical model bars/values legible','Grouped numerical/image values match summaries',
                    'Legend separated from bars and annotations','Different estimands/designs and reused-outcome limitations visible']})
    write(audit/'environment.json',{'python':sys.version,'platform':platform.platform(),
          'packages':{n:importlib.metadata.version(n) for n in ['torch','numpy','scipy','scikit-image','matplotlib','pytest']},
          'threads':1,'device':'cpu','scope':'Observed local runtime, not a clean-machine reproduction'})
    # Document updates are outside every immutable model/source package.
    prior=audit/'documentation_before'
    changes={}
    def update(name,transform):
        path=project/name
        before=path.read_text()
        after=transform(before)
        assert before!=after
        copy=prior/name
        copy.parent.mkdir(parents=True,exist_ok=True)
        copy.write_text(before)
        path.write_text(after)
        changes[name]={'before_sha256':sha(copy),'after_sha256':sha(path)}
    update('README.md',lambda s:s.replace('# CA-JEPA\n','# CA-JEPA\n\n**Image-model follow-up completed:** three new model families and 60 corrected neural\nfits were evaluated. The corrected motion candidate has a small historical-test\ngain (0.043831 versus 0.043995 MAE), but loses in grouped evaluation; no reliable\nimage advantage is established. A numerical residual candidate reaches 0.043190.\nSee the [diagnosis and full experiment report](results/image_improvement_20261126/REPORT.md).\n',1))
    update('research_state/HANDOFF.md',lambda s:s.replace('# Resumable handoff\n','# Resumable handoff\n\n## Completed image-improvement follow-up, 26 November 2026\n\nThree new families were evaluated: spatial kernel, motion-feature neural heads,\nand a task-trained pixel CNN. All 60 corrected neural fits are complete, with\n60 original attempts preserved after repairing the closed-anchor gradient issue.\nThe image candidate improves historical MAE by only 0.37% and does not generalize\nin grouped evaluation. Numerical default retained; no worker restart required.\nSee `results/image_improvement_20261126/REPORT.md`, `summary.json`,\n`gradient_amendment.json` and `verification.json`. All corrected checkpoints\nwere reloaded and reproduced; 190 tests pass. Further tuning on reused outcomes\nis exploratory and cannot establish independent image benefit.\n',1))
    update('docs/CODE_QUALITY_STATUS.md',lambda s:s.replace('Date: 26 November 2026.\n','Date: 26 November 2026.\n\nThe subsequent image-model investigation passes **190 tests in 14.56 seconds**.\nAll 60 corrected neural checkpoints reproduce saved predictions after reloading.\nSee `results/image_improvement_20261126/verification.json` and `tests_final.log`.\nThe original zero-gradient regression failure and affected attempts are preserved\nin `gradient_amendment.json`; both neural studies were rerun after correction.\nCoverage and clean-machine reproduction were not refreshed for this follow-up.\n',1))
    def registry(s):
        obj=json.loads(s)
        entries=[
            ('image-spatial-kernel-rescue-20261126','image_rescue_20261126','8132 closed-form fits;52 retained models. Historical numerical gain1.83%; image generalization negative.'),
            ('motion-residual-v2-20261126','motion_rescue_v2_20261126','40 corrected neural fits. Historical image MAE0.043831 versus anchor0.043995; grouped image0.128071 versus numerical0.118044.'),
            ('pixel-residual-v2-20261126','pixel_rescue_v2_20261126','20 corrected neural fits. Historical image MAE0.044081; grouped image0.120461 versus numerical0.103868.')]
        for identifier,directory,result in entries:
            assert all(x['id']!=identifier for x in obj['studies'])
            obj['studies'].append({'id':identifier,'designation':'post-hoc historical public development',
                'status':'COMPLETE_NO_RELIABLE_IMAGE_GAIN','result':result,
                'evidence':[f'results/{directory}/receipt.json','results/image_improvement_20261126/REPORT.md'],
                'limitations':['Repeated historical outcomes','Biological parent hierarchy unresolved','Point forecasts without calibrated intervals']})
        obj['updated_utc']=datetime.now(timezone.utc).isoformat()
        return json.dumps(obj,indent=2)+'\n'
    update('research_state/EXPERIMENT_REGISTRY.json',registry)
    write(audit/'documentation_update.json',changes)
    bundle=delivery/'bundle'
    bundle.mkdir()
    studies=['image_rescue_20261126','motion_rescue_20261126','pixel_rescue_20261126',
             'motion_rescue_v2_20261126','pixel_rescue_v2_20261126','image_improvement_20261126']
    excluded=[]
    paths=[]
    for study in studies:
        for path in sorted((project/'results'/study).rglob('*')):
            if not path.is_file() or '__pycache__' in path.parts:
                continue
            if path.name=='features.npz':
                excluded.append({'path':str(path),'sha256':sha(path),'reason':'Large causal feature/image cache retained in project; regeneration sources and hashes included'})
                continue
            if path.name=='inference_example_motion.json':
                # Its old metadata incorrectly said outcome fields were not loaded;
                # corrected replay explicitly states that those fields are ignored.
                excluded.append({'path':str(path),'sha256':sha(path),'reason':'Superseded replay wording; inference_example_motion_v2.json is the current replay'})
                continue
            paths.append(path)
    paths.extend(p for p in (project/'src/ca_jepa').glob('*.py'))
    names=['prepare_image_rescue.py','run_image_rescue.py','prepare_motion_rescue.py','run_motion_rescue.py',
           'run_pixel_rescue.py','run_rescue_amendment.py','verify_rescue_delivery.py','report_image_rescue.py',
           'predict_rescue.py','package_image_rescue.py','run_window_equivalent.py']
    paths.extend(project/'scripts'/n for n in names)
    paths.extend(project/'tests'/n for n in ['test_image_residual.py','test_motion_residual.py'])
    for path in paths:
        target=bundle/path.relative_to(project)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(path,target)
        assert sha(target)==sha(path)
    readme='''# CA-JEPA image improvement investigation

Three candidate families were built and evaluated. The corrected motion image
model has a small observed historical gain (MAE0.043831 versus0.043995), but fails
to beat its numerical control in grouped evaluation. No reliable image advantage
is established. The numerical residual candidate reaches0.043190 historically.

Read results/image_improvement_20261126/REPORT.md and summary.json first.
All60 corrected neural checkpoints,52 selected kernel models,60 superseded neural
attempts, predictions, histories, protocols and frozen source snapshots are
included. The corrected runs are in motion_rescue_v2_20261126 and
pixel_rescue_v2_20261126. Earlier neural attempts retain the zero-gradient defect.

This is a research supplement, not a self-contained runtime or raw-data bundle.
Large feature caches, raw microscopy data, the prior numerical teacher and QPI
pretraining weights remain in the original project. Excluded cache paths/hashes
are listed in dependencies.json. All local dependencies must be available to
regenerate features or replay forecasts. No independent biological validation or
calibrated new uncertainty distribution is supplied.

In the original project, replay the numerical candidate with a new output path:

    PYTHONPATH=src .venv/bin/python scripts/predict_rescue.py --study results/image_rescue_20261126 --family kernel --role numerical --groups SN29_L5 --output results/my_new_numerical_replay.json

Replay the corrected image candidate:

    PYTHONPATH=src .venv/bin/python scripts/predict_rescue.py --study results/motion_rescue_v2_20261126 --family motion --role image --groups SN29_L5 --output results/my_new_image_replay.json

These commands ignore outcome fields and use the verified causal feature cache.
They replay trained candidates, not a fresh external-cohort evaluation. Archived
point ensembles average all declared seeds; they are not predictive mixtures.
The prior verified numerical package remains the default.
'''
    (bundle/'README.md').write_text(readme)
    write(bundle/'dependencies.json',{'excluded_feature_caches':excluded,
          'teacher_root':str(project/'results/evolution_20261126/matrix_repaired_v2/bounded_numerical'),
          'qpi_encoder':str(project/'results/evolution_20261126/microscopy_pretraining/encoder.pt'),
          'raw_dataset':str(project/'data/public/processed_index_256'),
          'environment':'results/image_improvement_20261126/environment.json'})
    manifest={str(p.relative_to(bundle)):sha(p) for p in sorted(bundle.rglob('*')) if p.is_file()}
    write(bundle/'SHA256SUMS.json',manifest)
    archive=delivery/'CA_JEPA_Image_Investigation_20261126.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for path in sorted(bundle.rglob('*')):
            if path.is_file():
                z.write(path,str(path.relative_to(bundle)))
    with zipfile.ZipFile(archive) as z:
        for name,digest in manifest.items():
            with z.open(name) as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest()==digest,name
        assert json.loads(z.read('SHA256SUMS.json'))==manifest
    external=audit/archive.name
    shutil.copy2(archive,external)
    assert sha(external)==sha(archive)
    for name in ['REPORT.md','summary.json','verification.json','performance_comparison.png','performance_comparison.pdf']:
        shutil.copy2(audit/name,delivery/name)
    receipt={'utc':datetime.now(timezone.utc).isoformat(),'status':'verified_research_supplement',
             'archive':str(archive),'external_replica':str(external),'archive_sha256':sha(archive),
             'archive_bytes':archive.stat().st_size,'files_verified':len(manifest),'zip_members':len(manifest)+1,
             'scope':'Includes all new checkpoint/source/evidence records; excludes raw data,feature caches,old teacher and QPI weights',
             'result':'Small historical gains, no reliable image generalization gain',
             'report_sha256':sha(delivery/'REPORT.md'),'checkpoints_reloaded':60,'tests_passed':190}
    write(delivery/'delivery_receipt.json',receipt)
    write(audit/'delivery_receipt.json',receipt)
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    main()
