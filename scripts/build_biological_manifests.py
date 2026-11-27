#!/usr/bin/env python3
"""Materialize known source metadata without inventing biological parents.

This migrates the existing HUVEC image mapping and the verified QPI pretraining
receipt. It does not infer absent forecasting outcomes or independent wells.
"""
import csv
import hashlib
import json
from pathlib import Path
import zipfile

from ca_jepa.biological import BiologicalUnit, validate_units, write_units


def main():
    output=Path('data_registry/canonical_20261126')
    output.mkdir(parents=True,exist_ok=False)
    records={}
    hf_path=Path('data/external/hf_qpi_20261126/admitted_receipt.json')
    hf=json.loads(hf_path.read_text());units=[]
    for row in hf['rows']:
        if hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()!=row['sha256']:
            raise ValueError('Pretraining image no longer matches receipt')
        units.append(BiologicalUnit(dataset_id='hf_pretraining',laboratory_id='unverified:qpi_source',
            experiment_id=row['group'],animal_id='',plate_id='',well_or_wound_id='',
            field_id=row['name'],frame_id=row['name'],timestamp_hours=None,
            cell_line=row['group'],treatment='unknown',modality='microscopy',image_path=str(Path(row['path']).resolve()),
            image_sha256=row['sha256'],outcome_source='',biological_parent_id='',
            grouping_evidence='Pinned HF splits.csv group field; cell-line labels, not verified biological replicates',
            grouping_verified=False,task='segmentation',role='pretraining',license_id=row['license'],
            source_version=row['revision'],acquisition_id=row['group'],clock_unit='not_applicable',
            perceptual_hash=row['perceptual_hash']))
    audit=validate_units(units,verify_files=True)
    manifest_hash=write_units(output/'hf_pretraining.json',units)
    records['hf_pretraining']={'manifest_sha256':manifest_hash,'input_sha256':hashlib.sha256(hf_path.read_bytes()).hexdigest(),
        'audit':audit,'source_partition':'Source train/valid retained in original receipt; every record here is representation-pretraining role',
        'forecasting_labels_available':False}
    source=Path('data_registry/huvec_skov3_segmentation_manifest.csv')
    archives=list(Path('data/external/source').rglob('dataset.zip'))
    if len(archives)!=1:raise ValueError('Expected exactly one verified HUVEC image archive')
    units=[]
    with zipfile.ZipFile(archives[0]) as archive:
        for row in csv.DictReader(source.open()):
            member=row['image_path'].split('!/',1)[1]
            digest=hashlib.sha256(archive.read(member)).hexdigest()
            if digest!=row['image_sha256']:raise ValueError('HUVEC image digest mismatch')
            units.append(BiologicalUnit(dataset_id='huvec_skov3',laboratory_id='unverified:huvec_skov3_source',
                experiment_id=row['experiment_id'],animal_id='',plate_id=row['plate_id'],
                well_or_wound_id=row['well_id'],field_id=row['field_id'],frame_id=row['frame_id'],
                timestamp_hours=float(row['timestamp_hours']),cell_line=row['cell_line'],treatment=row['treatment'],
                modality='microscopy',image_path=f'zip://{archives[0].resolve()}!/{member}',image_sha256=digest,
                outcome_source='Endpoint join remains in huvec_skov3_endpoint_join.csv; no unjoined outcomes imputed',
                biological_parent_id='',grouping_evidence='Existing acquisition metadata audit; biological parent unresolved',
                grouping_verified=False,task='scratch_closure',role='development',license_id='CC-BY-4.0',
                source_version='Zenodo 21779854 v2',acquisition_id=row['movie_id']))
    audit=validate_units(units)
    manifest_hash=write_units(output/'huvec_skov3.json',units)
    records['huvec_skov3']={'manifest_sha256':manifest_hash,'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'audit':audit,'image_contents_verified_now':True,
        'forecasting_endpoint_admission':'Only previously admitted joined endpoints; this frame manifest is not a new forecasting cohort',
        'original_source_splits':'Retained in source CSV; never claimed independent biological splits'}
    (output/'receipt.json').write_text(json.dumps(records,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:{'rows':v['audit']['rows'],'status':v['audit']['status'],'errors':v['audit']['errors']} for k,v in records.items()},indent=2))


if __name__=='__main__':main()
