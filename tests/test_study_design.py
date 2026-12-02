import pytest

from ca_jepa.study_design import paired_sample_size, paired_t_power


def test_margin_power_requires_effect_beyond_margin():
    from ca_jepa.study_design import paired_margin_sample_size
    with pytest.raises(ValueError, match="exceed"):
        paired_margin_sample_size(.005, .01, .02)
    low_margin = paired_margin_sample_size(.03, .01, .04)
    high_margin = paired_margin_sample_size(.03, .02, .04)
    assert high_margin["required_complete_independent_units"] > low_margin["required_complete_independent_units"]
    assert low_margin["achieved_power"] >= .8
    assert low_margin["effect_beyond_margin"] == pytest.approx(.02)


def test_paired_power_increases_with_units_and_effect():
    assert paired_t_power(30, .5) > paired_t_power(10, .5)
    assert paired_t_power(20, .8) > paired_t_power(20, .4)


def test_large_effect_power_remains_finite_and_matches_tail_symmetry():
    from scipy.stats import nct, t
    import math
    # Regression for a NaN in nct.cdf at negative t and large positive ncp.
    assert paired_t_power(32, 2.) == pytest.approx(1., abs=1e-12)
    critical=t.ppf(.975,19);noncentrality=.5*math.sqrt(20)
    direct=nct.cdf(-critical,19,noncentrality)+nct.sf(critical,19,noncentrality)
    assert paired_t_power(20,.5)==pytest.approx(direct,abs=1e-12)


def test_sample_size_meets_target_and_inflates_attrition():
    result = paired_sample_size(.05, .10, power=.8, attrition=.2)
    complete = result["required_complete_independent_units"]
    assert paired_t_power(complete, .5) >= .8
    assert paired_t_power(complete - 1, .5) < .8
    assert result["required_recruited_independent_units"] >= complete


@pytest.mark.parametrize(
    "kwargs",
    [
        {"meaningful_difference": 0, "sd_of_differences": 1},
        {"meaningful_difference": 1, "sd_of_differences": 0},
        {"meaningful_difference": 1, "sd_of_differences": 1, "power": 1},
        {"meaningful_difference": 1, "sd_of_differences": 1, "attrition": 1},
    ],
)
def test_sample_size_rejects_invalid_inputs(kwargs):
    with pytest.raises(ValueError):
        paired_sample_size(**kwargs)
