import pytest
import torch
import hashlib

from ca_jepa.data import make_synthetic, split_groups
from ca_jepa.model import ImageEncoder, ModelConfig
from ca_jepa.training import train_run


@pytest.mark.parametrize('method',['bounded_temporal_ca_jepa','bounded_static_ca_jepa','bounded_numerical'])
def test_new_models_train_and_select_without_test_labels(tmp_path,method):
    data=make_synthetic(n_groups=20,n_frames=6,image_size=8)
    cfg={'evidence_type':'synthetic_engineering','capacity':'compact','cutoff':2.,'future_times':[6.,10.],
         'epochs':3,'steps_per_epoch':1,'warmup_epochs':1,'selection_start_epoch':1,'batch_size':2,
         'patience':0,'model':{'stem_stride':2},'loss':{'auxiliary_budget':.1,'point_weight':1.,'do_no_harm_weight':1.},
         'image_interventions':True}
    receipt=train_run(data,split_groups(data),cfg,method,11,tmp_path/method)
    assert receipt['status']=='completed' and receipt['evaluations']['test_clean']['all_case_complete']
    assert 'test_image_shuffled' in receipt['predictions']


def test_pretrained_encoder_loading_and_freezing(tmp_path):
    data=make_synthetic(n_groups=20,n_frames=6,image_size=8)
    encoder=ImageEncoder(ModelConfig.compact(stem_stride=2))
    checkpoint=tmp_path/'encoder.pt';torch.save({'encoder_state':encoder.state_dict(),'data_sha256':'fixture'},checkpoint)
    cfg={'evidence_type':'synthetic_engineering','capacity':'compact','cutoff':2.,'future_times':[6.,10.],
         'epochs':2,'steps_per_epoch':1,'warmup_epochs':1,'batch_size':2,'patience':0,'model':{'stem_stride':2},
         'encoder_checkpoint':str(checkpoint),'freeze_encoder':True,
         'encoder_checkpoint_sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),
         'pretraining_data_sha256':'fixture'}
    receipt=train_run(data,split_groups(data),cfg,'bounded_static_ca_jepa',11,tmp_path/'run')
    selected=torch.load(tmp_path/'run/checkpoint.pt',weights_only=True)
    for name,value in encoder.state_dict().items():assert torch.equal(value,selected['model_state']['encoder.'+name])
    assert receipt['initialization']['frozen_encoder']
    checkpoint.write_bytes(b'changed')
    with pytest.raises(ValueError,match='encoder hash'):
        train_run(data,split_groups(data),cfg,'bounded_static_ca_jepa',11,tmp_path/'changed')
