"""Causal trajectory records, group partitions, and explicitly synthetic fixtures."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
from typing import Any
import numpy as np
import torch


@dataclass
class Trajectory:
    experiment_id: str
    specimen_id: str
    field_id: str
    condition: str
    times: np.ndarray
    images: np.ndarray
    target: np.ndarray
    target_mask: np.ndarray
    image_mask: np.ndarray
    metadata: np.ndarray
    count: np.ndarray | None = None
    count_mask: np.ndarray | None = None
    source: str = "unspecified"

    def validate(self):
        n = len(self.times)
        if n < 2 or not np.all(np.isfinite(self.times)) or not np.all(np.diff(self.times) > 0):
            raise ValueError("Observation times must be finite and strictly increasing")
        if self.images.ndim != 4 or len(self.images) != n:
            raise ValueError("images must have shape [T,C,H,W]")
        for x in (self.target, self.target_mask, self.image_mask):
            if np.asarray(x).shape != (n,):
                raise ValueError("Target and availability arrays must have shape [T]")
        if np.any(~np.isfinite(self.target[self.target_mask])) or np.any(self.target[self.target_mask] < 0):
            raise ValueError("Observed outcomes must be finite and nonnegative")
        if not np.all(np.isfinite(self.images[self.image_mask])):
            raise ValueError("Observed images must be finite")
        if not np.all(np.isfinite(self.metadata)):
            raise ValueError("Metadata must be finite and explicitly imputed/masked")
        if self.count is not None and (self.count_mask is None or len(self.count) != n):
            raise ValueError("Counts need matching observation masks")
        if self.count is not None:
            if np.asarray(self.count).shape!=(n,) or np.asarray(self.count_mask).shape!=(n,):
                raise ValueError("Count arrays must have shape [T]")
            if np.any(~np.isfinite(self.count[self.count_mask])) or np.any(self.count[self.count_mask]<0):
                raise ValueError("Observed counts must be finite and nonnegative")
        return self


def save_trajectories(trajectories, directory):
    """NPZ arrays plus JSON manifest; never serializes Python pickle."""
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
    records = []
    for i, tr in enumerate(trajectories):
        tr.validate()
        filename = f"trajectory_{i:05d}.npz"
        arrays = {k: getattr(tr, k) for k in ("times", "images", "target", "target_mask", "image_mask", "metadata")}
        if tr.count is not None:
            arrays.update(count=tr.count, count_mask=tr.count_mask)
        path = directory / filename
        np.savez_compressed(path, **arrays)
        records.append({k: getattr(tr,k) for k in ("experiment_id","specimen_id","field_id","condition","source")} | {"file":filename,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    (directory / "manifest.json").write_text(json.dumps({"schema_version":1,"records":records}, indent=2)+"\n")


def load_trajectories(directory, verify=True):
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_text())
    result=[]
    for record in manifest["records"]:
        path = (directory / record["file"]).resolve()
        if not path.is_relative_to(directory.resolve()):
            raise ValueError("Manifest path leaves dataset directory")
        if verify and hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"Dataset checksum mismatch: {path}")
        with np.load(path, allow_pickle=False) as arrays:
            result.append(Trajectory(**{k:record[k] for k in ("experiment_id","specimen_id","field_id","condition","source")}, **{k:arrays[k] for k in arrays.files}).validate())
    return result


def make_synthetic(n_groups=80, n_frames=11, image_size=24, seed=1701):
    """Engineering-only migrating boundaries; NOT biological experimental evidence.

    Each group has an independent stochastic initial wound and motion parameter.
    Targets are exact geometry from this simulator, counts are simulated, and all
    provenance is explicitly synthetic. No real-data identity is reused.
    """
    if n_frames < 4 or n_groups < 1 or image_size < 8:
        raise ValueError("Synthetic fixture dimensions too small")
    rng = np.random.default_rng(seed)
    out=[]
    yy,xx=np.meshgrid(np.linspace(-1,1,image_size), np.linspace(-1,1,image_size), indexing="ij")
    times=np.linspace(0,10,n_frames).astype(np.float32)
    for i in range(n_groups):
        condition=i%4
        metadata=np.array([condition//2,condition%2,0],dtype=np.float32)
        initial=rng.uniform(.45,.8); velocity=rng.uniform(.025,.055)*(1+.25*(condition%2))
        phase=rng.uniform(0,2*np.pi); curve=rng.uniform(.0001,.0018)
        widths=np.maximum(0,initial-velocity*times-curve*times**2)
        frames=[]
        texture=(.1*np.sin(13*xx+phase)*np.cos(11*yy+phase)+rng.normal(0,.035,xx.shape)).astype(np.float32)
        for width in widths:
            border=width*(1+.12*np.sin(3*yy+phase))
            cells=1/(1+np.exp(np.clip(-(np.abs(xx)-border)*45,-40,40)))
            frames.append(np.clip(.15+.55*cells+texture*cells+rng.normal(0,.008,xx.shape),0,1).astype(np.float32)[None])
        target=(widths/initial).astype(np.float32)
        count=np.round(80+100*(1-target)+rng.normal(0,2,n_frames)).clip(0).astype(np.float32)
        name=f"synthetic_{seed}_{i:04d}"
        out.append(Trajectory(name,name,name,f"synthetic_condition_{condition}",times.copy(),np.stack(frames),target,np.ones(n_frames,bool),np.ones(n_frames,bool),metadata,count,np.ones(n_frames,bool),"synthetic-engineering-fixture-v1").validate())
    return out


def split_groups(trajectories, fractions=None, seed=101):
    """Assign entire experiment groups; allocation cannot separate related fields."""
    fractions = fractions or {"fit":.4,"meta":.2,"select":.1,"calibration":.15,"test":.15}
    if any(v <= 0 for v in fractions.values()) or not np.isclose(sum(fractions.values()),1):
        raise ValueError("Split fractions must be positive and sum to one")
    groups=sorted({tr.experiment_id for tr in trajectories})
    if len(groups)<len(fractions):
        raise ValueError("Insufficient independent groups for requested roles")
    rng=np.random.default_rng(seed); rng.shuffle(groups)
    keys=list(fractions); raw=np.array(list(fractions.values()))*len(groups)
    counts=np.floor(raw).astype(int)
    for i in np.argsort(-(raw-counts))[:len(groups)-sum(counts)]: counts[i]+=1
    if np.any(counts==0): raise ValueError("Split produces empty role; reduce roles or increase groups")
    assignments={}; start=0
    for key,count in zip(keys,counts):
        assignments[key]=groups[start:start+count]; start+=count
    assert_disjoint_groups(assignments)
    return assignments


def assert_disjoint_groups(assignments):
    seen: set[str] = set()
    for role,groups in assignments.items():
        current=set(groups)
        if len(current)!=len(groups) or current & seen:
            raise ValueError(f"Experiment crosses partition boundary: {role}")
        seen|=current


def select_groups(trajectories, groups):
    groups=set(groups)
    return [tr for tr in trajectories if tr.experiment_id in groups]


def make_batch(trajectories, cutoff=2.0, future_times=(5.0,8.0,10.0), device="cpu", tolerance=1e-4):
    """Build predictor inputs using only observations at/before cutoff.

    numerical features: last observed target, current target mask, age in dataset time units,
    current image mask. Context contains the current image availability flag.
    Future tensors are separate training/evaluation targets, never predictor input.
    Missing values are forward-filled with an explicit mask and age; no lookahead.
    Irregular prefixes are padded with unavailable observations at the cutoff.
    Image channels and spatial dimensions must match across trajectories.
    """
    if not trajectories: raise ValueError("Empty trajectory batch")
    requested=np.asarray(future_times,dtype=np.float32)
    if requested.ndim != 1 or not np.all(np.diff(requested)>0) or np.any(requested<=cutoff):
        raise ValueError("Future checkpoints must be strictly increasing after cutoff")
    rows: list[dict[str, Any]] = []
    for tr in trajectories:
        tr.validate(); keep=np.flatnonzero(tr.times<=cutoff)
        if len(keep)==0: raise ValueError("No observed clock positions at cutoff")
        observed=tr.target_mask[keep].astype(bool)
        last=0.; last_time=None; features=[]
        for idx, valid in zip(keep,observed):
            if valid: last=float(tr.target[idx]); last_time=float(tr.times[idx])
            age=float(tr.times[idx]-last_time) if last_time is not None else float(tr.times[idx]-tr.times[0]+1)
            features.append([last,float(valid),age,float(tr.image_mask[idx])])
        target=np.zeros(len(requested),np.float32); target_mask=np.zeros(len(requested),bool)
        images=np.zeros((len(requested),*tr.images.shape[1:]),np.float32); imask=np.zeros(len(requested),bool)
        count=np.zeros(len(requested),np.float32); cmask=np.zeros(len(requested),bool)
        for j,time in enumerate(requested):
            match=np.flatnonzero(np.abs(tr.times-time)<=tolerance)
            if len(match)>1: raise ValueError("Ambiguous checkpoint match")
            if len(match):
                idx=match[0]; target_mask[j]=tr.target_mask[idx]
                if target_mask[j]: target[j]=tr.target[idx]
                imask[j]=tr.image_mask[idx]
                if imask[j]: images[j]=tr.images[idx]
                if tr.count is not None and tr.count_mask[idx]: count[j]=tr.count[idx]; cmask[j]=True
        prefix_images=np.where(tr.image_mask[keep,None,None,None],tr.images[keep],0)
        rows.append(dict(images=prefix_images,image_mask=tr.image_mask[keep],numerical=np.asarray(features,np.float32),numerical_mask=observed,times=tr.times[keep],metadata=tr.metadata,context=tr.image_mask[keep,None].astype(np.float32),future_times=requested,target=target,target_mask=target_mask,future_images=images,future_image_mask=imask,count=count,count_mask=cmask))
    shapes={tuple(r["images"].shape[1:]) for r in rows}
    if len(shapes)!=1: raise ValueError("Batch requires a common image shape")
    longest=max(len(r["times"]) for r in rows)
    for row in rows:
        row["clock_mask"]=np.ones(len(row["times"]),dtype=bool)
        missing=longest-len(row["times"])
        if not missing:continue
        for key in ("images", "image_mask", "numerical", "numerical_mask", "times", "context", "clock_mask"):
            value=row[key]
            padding=np.zeros((missing,*value.shape[1:]),dtype=value.dtype)
            if key=="times":padding[:]=cutoff
            if key=="context":padding[:]=value[-1]
            row[key]=np.concatenate([value,padding])
    batch: dict[str, Any] = {key:torch.as_tensor(np.stack([r[key] for r in rows]),device=device) for key in rows[0]}
    batch["cutoff"]=torch.full((len(trajectories),),float(cutoff),device=device)
    batch.update(group_ids=[tr.experiment_id for tr in trajectories],specimen_ids=[tr.specimen_id for tr in trajectories],field_ids=[tr.field_id for tr in trajectories],issue_time=float(cutoff),source=[tr.source for tr in trajectories])
    return batch


def corrupt_prefix(batch, image_missing=0.0, numerical_missing=0.0, blur=False, seed=0):
    """Corrupt inference observations only. Reference targets remain unchanged."""
    import torch.nn.functional as F
    out={k:v.clone() if torch.is_tensor(v) else v for k,v in batch.items()}
    rng=torch.Generator(device="cpu").manual_seed(seed)
    for stream,amount in (("image",image_missing),("numerical",numerical_missing)):
        if not 0<=amount<=1: raise ValueError("Missing fraction must be between zero and one")
        key=stream+"_mask"; keep=torch.rand(out[key].shape,generator=rng).to(out[key].device)>=amount
        out[key]&=keep
    out["images"]*=out["image_mask"][...,None,None,None]
    if blur:
        x=out["images"]; out["images"]=F.avg_pool2d(x.flatten(0,1),3,stride=1,padding=1).reshape_as(x)
    # Rebuild numerical history after dropping actual observations, to prevent a
    # removed label surviving in forward-filled feature values or ages.
    for b in range(len(out["numerical"])):
        last_value = out["numerical"].new_tensor(0.)
        last_time: torch.Tensor | None = None
        for t in range(out["numerical"].shape[1]):
            now=out["times"][b,t]
            if out["numerical_mask"][b,t]: last_value=out["numerical"][b,t,0].clone(); last_time=now
            age=now-last_time if last_time is not None else now-out["times"][b,0]+1
            out["numerical"][b,t,0]=last_value; out["numerical"][b,t,1]=out["numerical_mask"][b,t]
            out["numerical"][b,t,2]=age; out["numerical"][b,t,3]=out["image_mask"][b,t]
    out["context"][...,0]=out["image_mask"]
    return out
