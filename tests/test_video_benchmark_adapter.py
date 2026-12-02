import numpy as np
import pytest

from ca_jepa.video_benchmark_adapter import decode_occupancy, encode_prefix, validate_folds


def arrays():
    masks = np.zeros((2, 2, 256, 256), dtype=bool)
    masks[:, 0, :, 32:224] = True
    masks[:, 1, :, 64:192] = True
    return masks, np.array([[75., 50.], [75., 50.]]), np.array([[0., 24.], [8., 12.]]), np.array([48., 24.])


def test_mass_time_and_horizon_preserved():
    values = arrays()
    encoded = encode_prefix(*values)
    assert encoded.shape == (2, 2, 4, 64, 64)
    np.testing.assert_allclose(encoded[:, :, 0].mean((2, 3)), values[0].mean((2, 3)))
    np.testing.assert_allclose(encoded[:, :, 2, 0, 0], [[-1., 0.], [-1., 0.]])
    np.testing.assert_allclose(encoded[:, :, 3, 0, 0], [[1., 1.], [3., 3.]])


def test_time_units_do_not_change_relative_input():
    masks, areas, times, future = arrays()
    np.testing.assert_array_equal(encode_prefix(masks, areas, times, future),
                                  encode_prefix(masks, areas, times * 60 + 7, future * 60 + 7))


def test_only_last_occupancy_slot_is_scored():
    output = np.full((1, 2, 4, 64, 64), 99.)
    output[:, -1, 0] = .25
    np.testing.assert_array_equal(decode_occupancy(output), np.full((1, 8, 8), .25))
    output[:, -1, 0] = -2.
    assert not decode_occupancy(output).any()


@pytest.mark.parametrize("kind", ["same_time", "past_future", "nan_area", "nonbinary", "wrong_shape"])
def test_invalid_prefix_rejected(kind):
    masks, areas, times, future = arrays()
    if kind == "same_time": times[0, 1] = times[0, 0]
    elif kind == "past_future": future[0] = 0
    elif kind == "nan_area": areas[0, 0] = np.nan
    elif kind == "nonbinary": masks = masks.astype(float) + .1
    else: masks = masks[:, :, :128]
    with pytest.raises(ValueError):
        encode_prefix(masks, areas, times, future)


def valid_folds():
    cases = [{"domain": "HUVEC", "group": str(i)} for i in range(5)]
    cases.append({"domain": "SKOV3", "group": "transfer"})
    folds = [{"fold": i, "train": [j for j in range(5) if j != i], "test": [i]} for i in range(6)]
    return cases, folds


def test_complete_source_and_transfer_coverage():
    cases, folds = valid_folds()
    assert validate_folds(cases, folds) == {"source_cases": 5, "transfer_cases": 1, "folds": 6}


@pytest.mark.parametrize("defect", ["duplicate", "omitted", "target_training", "group_leak",
                                    "label_mismatch", "bool_index", "wrong_fold"])
def test_fold_contamination_or_incompleteness_is_rejected(defect):
    cases, folds = valid_folds()
    if defect == "duplicate": folds[0]["test"] = [0, 0]
    elif defect == "omitted": folds[0]["train"].pop()
    elif defect == "target_training": folds[5]["train"].append(5)
    elif defect == "group_leak": cases[1]["group"] = cases[0]["group"]
    elif defect == "label_mismatch": folds[0]["test_groups"] = ["wrong"]
    elif defect == "bool_index": folds[0]["test"] = [False]
    else: folds[5]["fold"] = 4
    with pytest.raises(ValueError):
        validate_folds(cases, folds)
