import copy
import numpy as np
import pytest
import torch
from ca_jepa.data import make_synthetic, make_batch, split_groups, assert_disjoint_groups, save_trajectories, load_trajectories, corrupt_prefix


def test_future_inputs_cannot_change_prefix():
    trajectories=make_synthetic(3,seed=4)
    a=make_batch(trajectories)
    changed=copy.deepcopy(trajectories)
    for tr in changed:
        later=tr.times>2; tr.images[later]=.9; tr.target[later]=42
    b=make_batch(changed)
    for key in ("images","image_mask","numerical","numerical_mask","metadata","context","times","cutoff"):
        torch.testing.assert_close(a[key],b[key])
    assert not torch.equal(a["target"],b["target"])


def test_groups_never_cross_roles():
    trajectories=make_synthetic(30)
    duplicate=copy.deepcopy(trajectories[0]);duplicate.field_id="second_field";trajectories.append(duplicate)
    split=split_groups(trajectories)
    assert_disjoint_groups(split)
    assert sum(len(x) for x in split.values())==30
    with pytest.raises(ValueError): assert_disjoint_groups({"fit":["x"],"test":["x"]})


def test_missing_values_forward_fill_only_past():
    tr=make_synthetic(1)[0];tr.target_mask[1:3]=False;tr.target[1:3]=np.nan
    b=make_batch([tr]);assert torch.all(b["numerical"][0,:,0]==1)
    assert b["numerical"][0,2,2]==2
    assert not b["numerical_mask"][0,2]


def test_npz_roundtrip_and_tamper(tmp_path):
    original=make_synthetic(2);save_trajectories(original,tmp_path);loaded=load_trajectories(tmp_path)
    np.testing.assert_array_equal(original[0].images,loaded[0].images)
    with (tmp_path/"trajectory_00000.npz").open("ab") as f:f.write(b"tamper")
    with pytest.raises(ValueError): load_trajectories(tmp_path)


def test_corruption_preserves_targets_and_removes_all_evidence():
    b=make_batch(make_synthetic(2));c=corrupt_prefix(b,image_missing=1,numerical_missing=1)
    torch.testing.assert_close(b["target"],c["target"])
    assert not c["image_mask"].any() and not c["numerical_mask"].any()
    assert c["numerical"][...,0].sum()==0 and c["images"].sum()==0


def test_invalid_time_target_and_count_rejected():
    for kind in ("time","target","count"):
        tr=make_synthetic(1)[0]
        if kind=="time":tr.times[2]=tr.times[1]
        if kind=="target":tr.target[0]=np.nan
        if kind=="count":tr.count[0]=-1
        with pytest.raises(ValueError):tr.validate()
