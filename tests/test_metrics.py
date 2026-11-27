import numpy as np
import pytest
from ca_jepa.metrics import hierarchical_group_means, regression_metrics, conformal_radius, group_conformal_calibrate, paired_cluster_bootstrap, interval_metrics


def test_hierarchy_does_not_count_fields_as_experiments():
    values=np.array([[2.],[4.],[10.]])
    result=hierarchical_group_means(values,np.ones_like(values,bool),["a","a","b"],["s","s","t"],["f1","f2","f3"])
    assert result=={"a":3.,"b":10.}
    metric=regression_metrics(values,np.zeros_like(values),np.ones_like(values,bool),["a","a","b"],["s","s","t"],["f1","f2","f3"])
    assert metric["mae"]==6.5


def test_conformal_infinity_not_clipped_quantile():
    assert np.isinf(conformal_radius([1]*8,.1))
    assert conformal_radius(list(range(1,10)),.1)==9
    assert conformal_radius([], .1)==float("inf")


def test_empty_calibration_group_retained():
    result=group_conformal_calibrate(np.zeros((2,1)),np.ones((2,1)),np.array([[True],[False]]),["a","b"])
    assert result["n_groups"]==2 and result["empty_groups"]==1 and result["scores"]==[1.,0.]


def test_nine_calibration_groups_including_one_empty_have_finite_rank():
    target=np.arange(1.,10.)[:,None]
    mask=np.ones((9,1),bool);mask[0]=False
    target[0]=np.nan
    result=group_conformal_calibrate(np.zeros((9,1)),target,mask,list("abcdefghi"),alpha=.1)
    assert result["n_groups"]==9 and result["empty_groups"]==1
    assert result["scores"]==[0.,2.,3.,4.,5.,6.,7.,8.,9.]
    assert result["finite"] and result["radius"]==9.
    # Dropping the empty group would incorrectly replace this finite rank by infinity.
    assert np.isinf(conformal_radius(result["scores"][1:],alpha=.1))


def test_failed_predictions_reported_not_hidden():
    m=regression_metrics([[np.nan,1.]],[[1.,2.]],[[True,True]],["a"])
    assert m["failed_labels"]==1 and m["failure_rate"]==.5 and m["eligible_labels"]==2
    with pytest.raises(ValueError):regression_metrics([[1.]],[[np.nan]],[[True]],["a"])


def test_paired_bootstrap_paired_keys_and_degenerate_effect():
    result=paired_cluster_bootstrap({"a":1,"b":2},{"a":2,"b":3})
    assert result["interval"]==[-1,-1]
    with pytest.raises(ValueError):paired_cluster_bootstrap({"a":1},{"b":1})


def test_simultaneous_group_coverage_not_frame_average():
    x=interval_metrics([[0,0],[0,0]],[[1,1],[1,1]],[[.5,2],[.5,.5]],np.ones((2,2),bool),["a","b"])
    assert x["simultaneous_group_coverage"]==.5


def test_empty_interval_group_is_vacuously_covered_and_counted():
    metric=interval_metrics([[0.],[0.]],[[1.],[1.]],[[2.],[np.nan]],[[True],[False]],["observed","empty"])
    assert metric["group_coverage"]=={"empty":True,"observed":False}
    assert metric["simultaneous_group_coverage"]==.5
    assert metric["n_groups"]==2 and metric["empty_groups"]==1 and metric["nonempty_groups"]==1
    assert metric["nonempty_group_coverage"]==0. and metric["eligible_labels"]==1
    assert metric["mean_width"]==1.


def test_all_empty_interval_groups_have_no_observed_coverage_or_width():
    metric=interval_metrics(np.zeros((3,2)),np.ones((3,2)),np.full((3,2),np.nan),np.zeros((3,2),bool),["a","a","b"])
    assert metric["simultaneous_group_coverage"]==1. and metric["empty_groups"]==2
    assert metric["nonempty_group_coverage"] is None and metric["mean_width"] is None
    assert metric["eligible_labels"]==0


def test_calibration_and_intervals_reject_broadcasting_mismatches():
    with pytest.raises(ValueError,match="shapes"):
        group_conformal_calibrate(np.zeros((2,1)),np.zeros((2,2)),np.ones((2,2),bool),["a","b"])
    with pytest.raises(ValueError,match="shapes"):
        interval_metrics(np.zeros((2,1)),np.ones((2,1)),np.zeros((2,1)),np.ones((2,1),bool),["a"])
