import numpy as np
import pytest
from ca_jepa.distributions import HurdleLogNormalMixture, ensemble_distribution


def test_hurdle_inverse_and_jacobian():
    d = HurdleLogNormalMixture([[0., 1.]], [[.4, .8]], [[.3, .7]], [.2], scale=3)
    assert d.quantile(.1)[0] == 0
    for q in [.21, .5, .9, .99]:
        assert d.cdf(d.quantile(q))[0] == pytest.approx(q, abs=1e-9)
    assert d.nll([0])[0] == pytest.approx(-np.log(.2))
    standard = HurdleLogNormalMixture([[0]], [[1]], [[1]], scale=3)
    assert standard.nll([3])[0] == pytest.approx(.5*np.log(2*np.pi)+np.log(3))


def test_ensemble_respects_unequal_zero_mass():
    a = HurdleLogNormalMixture([[0]], [[.2]], [[1]], [.9])
    b = HurdleLogNormalMixture([[2]], [[.4]], [[1]], [.1])
    e = ensemble_distribution([a, b])
    assert e.p0[0] == pytest.approx(.5)
    for y in [0, 1, 3, 10]:
        assert e.cdf([y])[0] == pytest.approx((a.cdf([y])[0]+b.cdf([y])[0])/2)
    assert e.moments()[0][0] == pytest.approx((a.moments()[0][0]+b.moments()[0][0])/2)


def test_empty_mixture_is_failure():
    with pytest.raises(ValueError):
        HurdleLogNormalMixture([[0,0]], [[1,1]], [[0,0]])


def test_pure_zero_hurdle_has_zero_moments_without_extreme_component_overflow():
    # Unused positive-component parameters and even scale**2 would overflow.
    d=HurdleLogNormalMixture([[1000.,1e300]],[[1e300,1.]],[[.4,.6]],[1.],scale=1e300)
    with np.errstate(over="raise",invalid="raise"):
        mean,variance=d.moments()
    np.testing.assert_array_equal(mean,[0.])
    np.testing.assert_array_equal(variance,[0.])


def test_zero_hurdle_rows_do_not_poison_other_rows_or_absent_components():
    d=HurdleLogNormalMixture([[1e300,1e300],[0.,1e300]],[[1e300,1e300],[1.,1e300]],
                            [[.5,.5],[1.,0.]],[1.,.2])
    with np.errstate(over="raise",invalid="raise"):
        mean,variance=d.moments()
    np.testing.assert_allclose(mean,[0.,.8*np.exp(.5)])
    np.testing.assert_allclose(variance,[0.,.8*np.exp(2)-(.8*np.exp(.5))**2])


def test_scalar_zero_hurdle_moments_keep_scalar_shape():
    d=HurdleLogNormalMixture([1000.],[1000.],[1.],1.)
    with np.errstate(over="raise",invalid="raise"):
        mean,variance=d.moments()
    assert mean.shape==variance.shape==()
    assert mean==variance==0.
