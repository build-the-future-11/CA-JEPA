import hashlib
import json

import pytest

from ca_jepa.biological import write_units
from ca_jepa.confirmation import evaluate_once, freeze_protocol
from test_biological import unit
from ca_jepa import confirmation_guard


@pytest.fixture(autouse=True)
def isolated_confirmation_registry(tmp_path,monkeypatch):
    monkeypatch.setattr(confirmation_guard,'CONSUMPTION_DIR',tmp_path/'consumption_registry')


def fixture(tmp_path):
    units=[unit(i, role='confirmation') for i in range(3)]
    manifest=tmp_path/'manifest.json'; write_units(manifest,units)
    source=tmp_path/'source.py';source.write_text('frozen source')
    checkpoint=tmp_path/'model.pt';checkpoint.write_text('test checkpoint fixture')
    configuration=tmp_path/'configuration.yaml';configuration.write_text('test_fixture: true')
    predictions=tmp_path/'predictions.json'
    predictions.write_text(json.dumps([{'case_id':str(i),'model':model,'prediction':.2 if model=='image' else .3,'failure':False} for i in range(3) for model in ('image','numeric')]))
    outcomes=tmp_path/'sealed.json';outcomes.write_text(json.dumps([{'case_id':str(i),'biological_parent_id':u.parent_key,'target':.2} for i,u in enumerate(units)]))
    spec={'cohort_id':'test_fixture','manifest_path':str(manifest),'outcome_sha256':hashlib.sha256(outcomes.read_bytes()).hexdigest(),
        'primary_model':'image','comparator':'numeric','case_ids':['0','1','2'],'independent_units_required':3,
        'practical_margin':.01,'custodian_attestation':'synthetic software test only','endpoint':'fixture',
        'exclusions':[],'seeds':[1],'analysis':'paired bootstrap','training_groups':[], 'predictions_path':str(predictions),
        'case_parents':{str(i):u.parent_key for i,u in enumerate(units)}}
    protocol=tmp_path/'protocol.json';digest=freeze_protocol(protocol,spec,[source,checkpoint,configuration])
    return protocol,digest,outcomes,source


def test_once_only_and_automatic_claim(tmp_path):
    protocol,digest,outcomes,_=fixture(tmp_path)
    result=evaluate_once(protocol,digest,outcomes,tmp_path/'result',repetitions=100)
    assert result['claim_supported'] and result['eligible_cases']==3
    with pytest.raises(FileExistsError):evaluate_once(protocol,digest,outcomes,tmp_path/'another')


def test_changed_code_rejected_before_outcomes_consumed(tmp_path):
    protocol,digest,outcomes,source=fixture(tmp_path);source.write_text('changed')
    with pytest.raises(ValueError,match='changed'):evaluate_once(protocol,digest,outcomes,tmp_path/'result')
    assert not (tmp_path/'consumption_registry').exists()


def test_corrupt_outcomes_consume_attempt_and_preserve_failure(tmp_path):
    protocol,digest,outcomes,_=fixture(tmp_path);outcomes.write_text('corrupted')
    with pytest.raises(ValueError,match='outcome hash'):evaluate_once(protocol,digest,outcomes,tmp_path/'result')
    assert (tmp_path/'result/failure.json').is_file()
    with pytest.raises(FileExistsError):evaluate_once(protocol,digest,outcomes,tmp_path/'another')


def test_unverified_cohort_cannot_freeze(tmp_path):
    manifest=tmp_path/'manifest.json';write_units(manifest,[unit(role='confirmation',grouping_verified=False)])
    # Obtain a complete valid specification, then replace its cohort manifest.
    nested=tmp_path/'valid';nested.mkdir();protocol,_,_,_=fixture(nested)
    spec=json.loads(protocol.read_text())['specification'];spec['manifest_path']=str(manifest)
    with pytest.raises(ValueError,match='biological admission'):freeze_protocol(tmp_path/'blocked.json',spec,[])
