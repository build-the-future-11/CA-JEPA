"""Full predictive mixture evaluation, without a moment-matching Gaussian shortcut.

Mixture components include both branch and seed weights. Zero probability is an
explicit hurdle mass. Values are on the raw positive endpoint scale.
"""
from __future__ import annotations

import numpy as np
from scipy.special import ndtr, logsumexp


class HurdleLogNormalMixture:
    def __init__(self, mu, sigma, weights, zero_probability=0.0, scale=1.0):
        self.mu, self.sigma, self.weights = np.broadcast_arrays(
            np.asarray(mu, float), np.asarray(sigma, float), np.asarray(weights, float)
        )
        self.p0 = np.broadcast_to(np.asarray(zero_probability, float), self.mu.shape[:-1])
        self.scale = float(scale)
        if not (self.scale > 0 and np.isfinite(self.scale)):
            raise ValueError("scale must be finite and positive")
        if not all(np.isfinite(x).all() for x in (self.mu, self.sigma, self.weights, self.p0)):
            raise ValueError("nonfinite predictive parameters")
        if (self.sigma <= 0).any() or (self.weights < 0).any():
            raise ValueError("invalid sigma or mixture weights")
        if not np.allclose(self.weights.sum(-1), 1):
            raise ValueError("weights must sum to one; failed forecasts must be reported separately")
        if ((self.p0 < 0) | (self.p0 > 1)).any():
            raise ValueError("invalid zero probability")

    def cdf(self, y):
        y = np.broadcast_to(np.asarray(y, float), self.mu.shape[:-1])
        z = (np.log(np.maximum(y, np.finfo(float).tiny) / self.scale)[..., None] - self.mu) / self.sigma
        positive = np.sum(self.weights * ndtr(z), axis=-1)
        return np.where(y < 0, 0.0, np.where(y == 0, self.p0, self.p0 + (1-self.p0)*positive))

    def quantile(self, q, iterations=90):
        q = np.broadcast_to(np.asarray(q, float), self.mu.shape[:-1])
        if ((q < 0) | (q > 1)).any():
            raise ValueError("q must be in [0, 1]")
        active = self.weights > 0
        low = np.min(np.where(active, self.mu - 40*self.sigma, np.inf), axis=-1)
        high = np.max(np.where(active, self.mu + 40*self.sigma, -np.inf), axis=-1)
        # Solve on log scale to avoid overflow during the bisection.
        positive_q = np.divide(q-self.p0, 1-self.p0, out=np.zeros_like(q), where=self.p0<1)
        for _ in range(iterations):
            middle = (low+high)/2
            cdf = np.sum(self.weights * ndtr((middle[..., None]-self.mu)/self.sigma), axis=-1)
            low, high = np.where(cdf < positive_q, middle, low), np.where(cdf < positive_q, high, middle)
        with np.errstate(over="ignore"):
            result = self.scale*np.exp((low+high)/2)
        result = np.where(q <= self.p0, 0.0, result)
        return np.where((q == 1) & (self.p0 < 1), np.inf, result)

    def nll(self, y):
        y = np.broadcast_to(np.asarray(y, float), self.mu.shape[:-1])
        if (y < 0).any():
            raise ValueError("endpoint must be nonnegative")
        with np.errstate(divide="ignore", invalid="ignore"):
            z = np.log(y/self.scale)
            lp = (-0.5*((z[..., None]-self.mu)/self.sigma)**2
                  - np.log(self.sigma) - 0.5*np.log(2*np.pi)
                  + np.log(self.weights))
            # Raw density Jacobian is 1/y, including scale cancellation.
            positive = -np.log1p(-self.p0) - logsumexp(lp, axis=-1) + np.log(y)
            return np.where(y == 0, -np.log(self.p0), positive)

    def moments(self):
        # A pure zero atom has exactly zero moments regardless of unused positive
        # component parameters. Do not exponentiate those parameters then form
        # 0*inf; even a finite scale can overflow when unnecessarily squared.
        mean=np.zeros_like(self.p0,dtype=float)
        variance=np.zeros_like(self.p0,dtype=float)
        positive=self.p0<1
        if positive.any():
            weights=self.weights[positive]
            active=weights>0
            # Exclude zero-weight parameters before squaring/exponentiating too.
            mu=np.where(active,self.mu[positive],0.)
            sigma=np.where(active,self.sigma[positive],0.)
            exponent1=mu+sigma**2/2
            exponent2=2*mu+2*sigma**2
            positive_mass=1-self.p0[positive]
            first=positive_mass*self.scale*np.sum(weights*np.exp(exponent1),axis=-1)
            second=positive_mass*self.scale**2*np.sum(weights*np.exp(exponent2),axis=-1)
            mean[positive]=first
            variance[positive]=np.maximum(0,second-first**2)
        return mean,variance


def ensemble_distribution(members):
    """Exact ensemble of hurdle mixtures, including seed-specific hurdle mass."""
    if not members:
        raise ValueError("no ensemble members")
    if any(m.scale != members[0].scale for m in members):
        raise ValueError("all members must share an endpoint scale")
    p0 = np.mean([m.p0 for m in members], axis=0)
    positive_weights = np.concatenate([m.weights*(1-m.p0)[..., None]/len(members) for m in members], axis=-1)
    denom = 1-p0
    weights = np.divide(positive_weights, denom[..., None], out=np.zeros_like(positive_weights), where=denom[..., None]>0)
    weights = np.where((denom == 0)[..., None], 1/weights.shape[-1], weights)
    return HurdleLogNormalMixture(np.concatenate([m.mu for m in members], -1),
                                 np.concatenate([m.sigma for m in members], -1), weights, p0, members[0].scale)

