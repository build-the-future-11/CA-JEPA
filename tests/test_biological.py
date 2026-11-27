from dataclasses import replace
import hashlib

import numpy as np
import pytest
import torch

from ca_jepa.biological import BiologicalUnit, bind_parents, grouped_folds, validate_units
from ca_jepa.data import make_batch, make_synthetic
from ca_jepa.model import CAJEPA, ModelConfig
from ca_jepa.preprocessing import Standardizer
from ca_jepa.source_adapters import admit_source


def unit(i=0, **changes):
    value = BiologicalUnit('source', 'lab', 'experiment', '', 'plate', f'well{i}', 'field', str(i), float(i),
        'cell', 'control', 'microscopy', f'{i}.png', hashlib.sha256(str(i).encode()).hexdigest(),
        'blinded annotation', f'parent{i}', 'author table v1', True, 'scratch_closure', 'development',
        'CC-BY-4.0', 'v1', f'acquisition{i}')
    return replace(value, **changes)


def test_parent_overlap_across_datasets_cannot_hide_in_namespace():
    audit = validate_units([unit(), unit(1, dataset_id='repackaged', biological_parent_id='parent0', role='validation')])
    assert any(e['code']=='parent_role_leakage' for e in audit['errors'])


def test_unknown_biology_cannot_become_confirmation():
    assert validate_units([unit(grouping_verified=False, role='confirmation')])['status']=='rejected'
    with pytest.raises(ValueError, match='cannot serve'):
        admit_source('giga100118', [], role='confirmation', license_id='CC0', source_version='v1')


def test_porcinelike_wounds_do_not_split_animal():
    a=unit(animal_id='pig', biological_parent_id='pig', task='porcine_healing', modality='photograph')
    b=unit(1, animal_id='pig', biological_parent_id='wound2', task='porcine_healing', modality='photograph', role='validation')
    assert any(e['code']=='animal_role_leakage' for e in validate_units([a,b])['errors'])


def test_near_duplicate_admission_and_holdout():
    a=unit(perceptual_hash='0000000000000001')
    b=unit(1, dataset_id='external', perceptual_hash='0000000000000003')
    assert validate_units([a,b])['status']=='rejected'
    folds=grouped_folds([unit(), unit(1, dataset_id='external'), unit(2, biological_parent_id='parent0',dataset_id='external'), unit(3)], 'dataset_id')
    assert folds[1]['excluded_shared_parent'] or folds[0]['excluded_shared_parent']


def test_training_binding_uses_documented_parent():
    data=make_synthetic(n_groups=2)
    units=[unit(i, acquisition_id=t.experiment_id, biological_parent_id='shared') for i,t in enumerate(data)]
    bound=bind_parents(data,units)
    assert len({t.experiment_id for t in bound})==1


def test_acquisition_clock_cannot_be_relabelled_or_pooled():
    indexed=unit(timestamp_hours=None, clock_unit='acquisition_index', acquisition_index=3)
    assert validate_units([indexed])['status']=='admitted'
    assert validate_units([replace(indexed, timestamp_hours=3)])['status']=='rejected'
    assert validate_units([replace(indexed, role='confirmation')])['status']=='rejected'
    with pytest.raises(ValueError, match='clock units'):
        bind_parents([], [indexed, unit(1)])


def test_irregular_padding_preserves_forecast_and_missing_values():
    torch.set_num_threads(1)
    data=make_synthetic(n_groups=2, image_size=16)
    short=replace(data[0], times=data[0].times[[0,2,4,6,8,10]],images=data[0].images[[0,2,4,6,8,10]],
        target=data[0].target[[0,2,4,6,8,10]],target_mask=np.ones(6,bool),image_mask=np.ones(6,bool), count=None,count_mask=None)
    raw=make_batch([short,data[1]],2.,[5.,8.,10.]);scaler=Standardizer.fit(raw)
    assert raw['clock_mask'][0].tolist()==[True,True,False]
    model=CAJEPA(ModelConfig.compact(metadata_dim=3,context_dim=1,residual_prior=True,safe_residual_gate=True,
        temporal_delta_fusion=True,temporal_rate_normalization=True,exact_safe_median=True))
    model.eval()
    single=model(scaler.transform(make_batch([short],2.,[5.,8.,10.])))
    padded=model(scaler.transform(raw))
    for key in ('mu','sigma','weights','zero_logit'):
        assert torch.allclose(single[key][0],padded[key][0],atol=1e-6,rtol=1e-5)
