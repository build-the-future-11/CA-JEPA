import numpy as np
import pytest

from ca_jepa.endpoints import closure_interval, closure_rate, scratch_morphology, whad_gap_mask


def test_whad_gap_uses_complement_of_all_cell_masks():
    main = np.array([[255, 0, 0], [255, 0, 255]], dtype=np.uint8)
    detached = np.array([[0, 255, 0], [0, 0, 0]], dtype=np.uint8)
    original = main.copy()
    gap = whad_gap_mask(main, [detached, detached])
    assert np.array_equal(gap, [[False, False, True], [False, True, False]])
    assert scratch_morphology(gap)['gap_area_pixels'] == 2
    assert np.array_equal(main, original)


def test_whad_rejects_incomplete_or_incompatible_annotations():
    with pytest.raises(ValueError, match='main-cell'):
        whad_gap_mask(None, [np.zeros((2, 2), bool)])
    with pytest.raises(ValueError, match='dimensions'):
        whad_gap_mask(np.zeros((2, 2), bool), [np.zeros((1, 2), bool)])
    with pytest.raises(ValueError, match='binary'):
        whad_gap_mask(np.array([[0, 1]], dtype=np.uint8))
    with pytest.raises(ValueError, match='binary'):
        whad_gap_mask([[0, np.nan]])


def test_censoring_and_irregular_closure_rate():
    assert closure_interval([0,1,3],[1,.5,.2])['status']=='right_censored'
    assert closure_interval([0,1,3],[1,.5,.01])=={'status':'interval_censored','lower':1.,'upper':3.}
    assert np.allclose(closure_rate([0,1,3],[1,.5,.1]),[.5,.2])
    with pytest.raises(ValueError):closure_rate([1,1],[1,.5])


def test_mask_geometry_requires_calibration_for_physical_area():
    mask=np.zeros((12,12),bool);mask[3:9,3:9]=True;mask[5:7,5:7]=False
    values=scratch_morphology(mask,pixel_size_um=.5)
    assert values['components']==1 and values['holes']==1
    assert values['area_um2']==8.
    assert scratch_morphology(mask)['area_um2'] is None


def test_invalid_measurements_do_not_silently_become_geometry():
    with pytest.raises(ValueError,match='binary'):scratch_morphology([[1,np.nan]])
    with pytest.raises(ValueError,match='binary'):scratch_morphology([[1,.5]])
    with pytest.raises(ValueError,match='edge width'):scratch_morphology([[1,0]],edge_width=0)
    with pytest.raises(ValueError):closure_rate([0,1],[1,-.1])
    with pytest.raises(ValueError):closure_rate([[0,1],[2,3]],[[1,.9],[.8,.7]])
