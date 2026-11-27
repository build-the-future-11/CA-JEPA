#!/usr/bin/env python3
"""Check the reported-quantile bound and anchor isolation on real checkpoints."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import torch

from ca_jepa.cli import source_digest
from ca_jepa.data import load_trajectories, make_batch, select_groups, corrupt_prefix
from ca_jepa.model import CAJEPA, ModelConfig, mixture_quantile
from ca_jepa.preprocessing import Standardizer


def main():
    parser=argparse.ArgumentParser();parser.add_argument('root',type=Path);parser.add_argument('--dataset',type=Path,required=True)
    args=parser.parse_args();torch.set_num_threads(1)
    trajectories=load_trajectories(args.dataset);current_source=source_digest();records=[]
    pretrained_path=args.root/'microscopy_pretraining/encoder.pt'
    pretrained_sha256=hashlib.sha256(pretrained_path.read_bytes()).hexdigest()
    pretrained=torch.load(pretrained_path,map_location='cpu',weights_only=True)
    for suite in ['matrix_repaired_v2','transfer_frozen_v2','transfer_finetuned_v2']:
        for path in sorted((args.root/suite).glob('*/seed_*/receipt.json')):
            receipt=json.loads(path.read_text());checkpoint_path=path.parent/'checkpoint.pt'
            if receipt['source_sha256']!=current_source:raise ValueError('Audit must use the exact repaired training source')
            if receipt['checkpoint_sha256']!=hashlib.sha256(checkpoint_path.read_bytes()).hexdigest():raise ValueError('Checkpoint hash mismatch')
            checkpoint=torch.load(checkpoint_path,map_location='cpu',weights_only=True)
            encoder_check=None
            if suite in ['transfer_frozen_v2','transfer_finetuned_v2']:
                initialization=receipt['initialization']
                frozen=suite=='transfer_frozen_v2'
                if initialization['sha256']!=pretrained_sha256 or initialization['pretraining_data_sha256']!=pretrained['data_sha256'] or initialization['frozen_encoder']!=frozen:
                    raise AssertionError('Transfer initialization provenance differs')
                differences=[]
                for name,value in pretrained['encoder_state'].items():
                    observed=checkpoint['model_state']['encoder.'+name]
                    if not torch.isfinite(observed).all().item():raise AssertionError('Nonfinite retained transfer encoder')
                    differences.append((observed-value).abs().max().item())
                changed=sum(value>0 for value in differences)
                if frozen and changed:raise AssertionError('Frozen encoder changed during forecasting training')
                encoder_check={'pretraining_checkpoint_sha256':pretrained_sha256,'frozen_encoder':frozen,
                    'encoder_tensors_compared':len(differences),'encoder_tensors_changed':changed,
                    'maximum_absolute_encoder_change':max(differences),'status':'passed'}
            model=CAJEPA(ModelConfig(**checkpoint['model_config']));model.load_state_dict(checkpoint['model_state']);model.eval()
            cfg=receipt['configuration'];data=select_groups(trajectories,receipt['splits']['test'])
            raw=make_batch(data,cfg['cutoff'],cfg['future_times']);scaler=Standardizer(**checkpoint['preprocessing'])
            clean=scaler.transform(raw);absent=scaler.transform(corrupt_prefix(raw,image_missing=1.))
            shuffled=copy.deepcopy(clean);shuffled['images']=torch.roll(shuffled['images'],1,0)
            with torch.no_grad():
                a=model(clean);b=model(absent);c=model(shuffled)
                predictions=[mixture_quantile(output) for output in [a,b,c]]
                for output,prediction in zip([a,b,c],predictions):
                    if not all(torch.isfinite(value).all().item() for value in [prediction,output['baseline_point'],output['safe_point'],output['correction_gate']]):
                        raise AssertionError('Nonfinite value in trained bounded-anchor contract')
                prediction=predictions[0];tolerance=2e-6
                actual_bound=(prediction-a['baseline_point']).abs().max().item()
                intervention_bound=max((prediction-output['baseline_point']).abs().max().item() for prediction,output in zip(predictions,[a,b,c]))
                formula_error=max((prediction-output['safe_point']).abs().max().item() for prediction,output in zip(predictions,[a,b,c]))
                absence_error=(predictions[1]-b['baseline_point']).abs().max().item()
                anchor_difference=max((a['baseline_point']-b['baseline_point']).abs().max().item(),
                                      (a['baseline_point']-c['baseline_point']).abs().max().item())
                permitted=model.config.residual_bound*model.config.safe_gate_max*model.config.outcome_scale
                if intervention_bound>permitted+tolerance or formula_error>tolerance or anchor_difference>tolerance or absence_error>tolerance:
                    raise AssertionError('Trained checkpoint violated bounded-anchor contract')
                if b['correction_gate'].abs().max().item()>tolerance:raise AssertionError('Missing images retained correction')
            records.append({'run':str(path.parent.relative_to(args.root)),'checkpoint_sha256':receipt['checkpoint_sha256'],
                'maximum_reported_median_correction':actual_bound,'permitted_correction':permitted,
                'maximum_correction_across_clean_absent_shuffled':intervention_bound,
                'maximum_absent_image_median_anchor_error':absence_error,
                'maximum_median_formula_error':formula_error,'maximum_anchor_image_intervention_change':anchor_difference,
                'transfer_encoder_check':encoder_check,'status':'passed'})
    result={'status':'passed_available_checkpoints','audited_checkpoints':len(records),'expected_repaired_checkpoints':25,
            'all_expected_available':len(records)==25,'source_sha256':current_source,
            'auditor_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'records':records,
            'transfer_encoders_compared':sum(record['transfer_encoder_check'] is not None for record in records),
            'claim_boundary':'Real-checkpoint numerical contract audit, not proof of improved biological prediction.'}
    (args.root/'trained_bound_audit.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))


if __name__=='__main__':main()
