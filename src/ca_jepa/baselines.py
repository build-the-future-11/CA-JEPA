"""Numerical comparators consuming exactly the same observed prefix."""
from __future__ import annotations
import numpy as np
import torch
from torch import nn


def persistence(batch):
    result=[]
    for i in range(len(batch["times"])):
        valid=batch["numerical_mask"][i].bool(); values=batch["numerical"][i,:,0]
        value=values[valid][-1] if valid.any() else values.new_tensor(float("nan"))
        result.append(value.expand_as(batch["future_times"][i]))
    return torch.stack(result)


def constant_rate(batch, nonnegative=True):
    result=[]
    for i in range(len(batch["times"])):
        valid=batch["numerical_mask"][i].bool(); t=batch["times"][i][valid]; y=batch["numerical"][i,:,0][valid]
        if len(t)==0: p=torch.full_like(batch["future_times"][i],float("nan"))
        elif len(t)==1: p=y[-1].expand_as(batch["future_times"][i])
        else:
            centered=t-t.mean(); slope=(centered*(y-y.mean())).sum()/centered.square().sum().clamp_min(1e-12)
            p=y.mean()+slope*(batch["future_times"][i]-t.mean())
        result.append(p.clamp_min(0) if nonnegative else p)
    return torch.stack(result)


def prefix_features(batch):
    """Fixed numerical feature map: last value, slope, age, horizon, metadata."""
    rows=[]
    last=persistence(batch); rate=constant_rate(batch,nonnegative=False)
    for i in range(len(last)):
        valid=batch["numerical_mask"][i].bool(); t=batch["times"][i][valid]
        age=batch["future_times"][i]-(t[-1] if len(t) else batch["times"][i,-1])
        for j in range(last.shape[1]):
            rows.append(torch.cat([last[i,j:j+1],rate[i,j:j+1],age[j:j+1],batch["metadata"][i]]))
    return torch.stack(rows).detach().cpu().numpy()


class GaussianProcessBaseline:
    """RBF kernel ridge / Gaussian-process posterior mean on prefix features.

    Hyperparameters must be selected only on selection groups. This baseline
    uses finite-dimensional prefix summaries, not a mechanistic Gaussian process.
    """
    def __init__(self,length_scale=1.,noise=.01):
        if length_scale<=0 or noise<=0: raise ValueError("Positive GP hyperparameters required")
        self.length_scale=length_scale; self.noise=noise
    def _kernel(self,a,b):
        return np.exp(-np.sum((a[:,None,:]-b[None,:,:])**2,axis=-1)/(2*self.length_scale**2))
    def fit(self,batch):
        x=prefix_features(batch); y=batch["target"].detach().cpu().numpy().ravel(); mask=batch["target_mask"].detach().cpu().numpy().ravel().astype(bool)
        mask &= np.isfinite(x).all(axis=1) & np.isfinite(y)
        if not mask.any(): raise ValueError("No eligible GP training examples")
        self.center=x[mask].mean(axis=0); self.scale=x[mask].std(axis=0).clip(1e-6); self.x=(x[mask]-self.center)/self.scale
        self.ymean=float(y[mask].mean()); k=self._kernel(self.x,self.x)+self.noise*np.eye(len(self.x))
        self.chol=np.linalg.cholesky(k); self.alpha=np.linalg.solve(self.chol.T,np.linalg.solve(self.chol,y[mask]-self.ymean)); return self
    def predict(self,batch,return_std=False):
        x=prefix_features(batch); valid=np.isfinite(x).all(axis=1); means=np.full(len(x),np.nan); std=np.full(len(x),np.nan)
        k=self._kernel((x[valid]-self.center)/self.scale,self.x)
        means[valid]=(self.ymean+k@self.alpha).clip(0)
        v=np.linalg.solve(self.chol,k.T); std[valid]=np.sqrt(np.maximum(0,1+self.noise-(v*v).sum(axis=0)))
        shape=tuple(batch["target"].shape)
        return (means.reshape(shape),std.reshape(shape)) if return_std else means.reshape(shape)


class NumericalGRU(nn.Module):
    """Standalone supervised numerical GRU point forecast comparator."""
    def __init__(self,numerical_dim=4,metadata_dim=3,hidden=32):
        super().__init__(); self.cell=nn.GRUCell(numerical_dim+metadata_dim+1,hidden); self.head=nn.Sequential(nn.Linear(hidden+metadata_dim+1,hidden),nn.ReLU(),nn.Linear(hidden,1)); self.hidden=hidden
    def forward(self,batch):
        x=batch["numerical"]; h=x.new_zeros(len(x),self.hidden); meta=batch["metadata"]
        for t in range(x.shape[1]):
            dt=batch["times"][:,t:t+1]-(batch["times"][:,t-1:t] if t else batch["times"][:,t:t+1])
            next_h=self.cell(torch.cat([x[:,t],meta,torch.log1p(dt)],-1),h)
            h=torch.where(batch["numerical_mask"][:,t,None],next_h,h)
        horizons=batch["future_times"]-batch["times"][:,-1,None]
        outs=[]
        for k in range(horizons.shape[1]): outs.append(torch.nn.functional.softplus(self.head(torch.cat([h,meta,torch.log1p(horizons[:,k:k+1])],-1))).squeeze(-1))
        out=torch.stack(outs,1); return torch.where(batch["numerical_mask"].any(1)[:,None],out,torch.full_like(out,float("nan")))
