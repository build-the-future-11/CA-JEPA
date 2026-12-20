"""Direct, bounded point-residual networks with training-only image reduction."""
from __future__ import annotations

import numpy as np
import torch
from torch import nn


class WindowTransform:
    def fit(self, numerical, spatial, motion):
        self.n_mean, self.n_std = numerical.mean(0), np.maximum(numerical.std(0), 1e-6)
        self.q_mean = spatial.mean(0)
        centered = spatial-self.q_mean
        gram = centered@centered.T
        values, vectors = np.linalg.eigh(gram)
        order = np.argsort(values)[::-1]
        order = order[values[order] > max(float(values.max()), 1.)*1e-9][:16]
        self.components = (vectors[:, order].T@centered)/np.sqrt(values[order, None])
        projected = centered@self.components.T
        self.q_std = np.maximum(projected.std(0), 1e-6)
        self.m_mean, self.m_std = motion.mean(0), np.maximum(motion.std(0), 1e-6)
        return self

    def transform(self, numerical, spatial, motion):
        n = (numerical-self.n_mean)/self.n_std
        q = (spatial-self.q_mean)@self.components.T/self.q_std
        m = (motion-self.m_mean)/self.m_std
        if not all(np.isfinite(v).all() for v in [n,q,m]):
            raise ValueError('Nonfinite causal feature input')
        return np.clip(n,-5,5).astype(np.float32), np.clip(np.c_[q,m],-5,5).astype(np.float32)

    def state(self):
        return {k:torch.from_numpy(v.copy()) for k,v in vars(self).items()}

    @classmethod
    def from_state(cls, state):
        result = cls()
        for k,v in state.items():
            setattr(result,k,v.numpy())
        return result


class MotionResidual(nn.Module):
    def __init__(self, numerical_dim, image_dim, use_images, bound=.25):
        super().__init__()
        self.use_images, self.bound = use_images, bound
        self.numerical = nn.Sequential(nn.Linear(numerical_dim,32),nn.GELU(),nn.Linear(32,32),nn.GELU())
        self.image = nn.Sequential(nn.Linear(image_dim,32),nn.GELU(),nn.Linear(32,32),nn.GELU()) if use_images else None
        self.fusion = nn.Sequential(nn.Linear(64 if use_images else 32,32),nn.GELU(),nn.Linear(32,1))
        final = self.fusion[-1]
        assert isinstance(final, nn.Linear)
        nn.init.zeros_(final.weight)
        nn.init.zeros_(final.bias)

    def forward(self, numerical, image, anchor, project=True):
        n = self.numerical(numerical)
        if self.use_images:
            assert self.image is not None
            combined = torch.cat([n,self.image(image)],-1)
        else:
            combined = n
        correction = self.bound*torch.tanh(self.fusion(combined).squeeze(-1))
        raw = anchor+correction
        # Optimize the unprojected forecast so an erroneous closed anchor still
        # receives corrective gradients. Projection is an inference constraint.
        return torch.where(raw >= 0,raw,torch.zeros_like(raw)) if project else raw
