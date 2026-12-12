"""Experiment-hierarchical metrics and finite-sample group calibration."""
from __future__ import annotations
import math
import numpy as np


def _array(x):
    if hasattr(x,"detach"): x=x.detach().cpu().numpy()
    return np.asarray(x)


def hierarchical_group_means(values, mask, group_ids, specimen_ids=None, field_ids=None):
    """Forecasts -> fields -> specimens -> groups; absent groups are excluded explicitly."""
    values=_array(values); mask=_array(mask).astype(bool)
    if values.shape != mask.shape or values.shape[0] != len(group_ids): raise ValueError("Mismatched hierarchy shapes")
    if np.any(~np.isfinite(values[mask])): raise ValueError("Nonfinite scored value; failures must be reported separately")
    specimen_ids=specimen_ids or list(group_ids); field_ids=field_ids or [str(i) for i in range(len(group_ids))]
    if len(specimen_ids)!=len(group_ids) or len(field_ids)!=len(group_ids): raise ValueError("Hierarchy ID lengths differ")
    fields: dict[tuple[str, str, str], list[float]] = {}
    for i,g in enumerate(group_ids):
        key=(str(g),str(specimen_ids[i]),str(field_ids[i]))
        fields.setdefault(key,[]).extend(np.atleast_1d(values[i])[np.atleast_1d(mask[i])].tolist())
    specimens: dict[tuple[str, str], list[float]] = {}
    for (g,s,f),x in fields.items():
        if x: specimens.setdefault((g,s),[]).append(float(np.mean(x)))
    groups: dict[str, list[float]] = {}
    for (g,s),x in specimens.items(): groups.setdefault(g,[]).append(float(np.mean(x)))
    return {g:float(np.mean(x)) for g,x in sorted(groups.items())}


def regression_metrics(prediction,target,mask,group_ids,specimen_ids=None,field_ids=None):
    pred=_array(prediction); target=_array(target); mask=_array(mask).astype(bool)
    if pred.shape!=target.shape or target.shape!=mask.shape: raise ValueError("Metric tensor shapes differ")
    if np.any(~np.isfinite(target[mask])): raise ValueError("Observed target must be finite")
    eligible=mask
    failures=eligible & ~np.isfinite(pred)
    valid=eligible & np.isfinite(pred)
    error=np.where(valid,pred-target,0)
    hierarchy=(group_ids,specimen_ids,field_ids)
    mae=hierarchical_group_means(np.abs(error),valid,*hierarchy)
    mse=hierarchical_group_means(error**2,valid,*hierarchy)
    return {"mae":float(np.mean(list(mae.values()))) if mae else None,
            "rmse":float(np.sqrt(np.mean(list(mse.values())))) if mse else None,
            "group_mae":mae,"group_mse":mse,"eligible_labels":int(eligible.sum()),
            "scored_labels":int(valid.sum()),"failed_labels":int(failures.sum()),
            "failure_rate":float(failures.sum()/eligible.sum()) if eligible.any() else None,
            "missing_labels":int((~mask).sum()),"n_groups":len(mae),"total_groups":len(set(group_ids))}


def paired_cluster_bootstrap(a,b,n_resamples=2000,seed=0,confidence=.95):
    """a-b paired group error; training seeds are not independent experiments."""
    if set(a)!=set(b) or not a: raise ValueError("Paired comparisons require identical nonempty group sets")
    x=np.array([a[g]-b[g] for g in sorted(a)],dtype=float)
    if not np.all(np.isfinite(x)): raise ValueError("Nonfinite group errors")
    if n_resamples<1 or not 0<confidence<1: raise ValueError("Invalid bootstrap settings")
    if len(x)<2: return {"mean_difference":float(x.mean()),"interval":None,"n_groups":len(x),"status":"insufficient_groups"}
    rng=np.random.default_rng(seed); boot=x[rng.integers(0,len(x),(n_resamples,len(x)))].mean(axis=1)
    low,high=np.quantile(boot,[(1-confidence)/2,1-(1-confidence)/2])
    return {"mean_difference":float(x.mean()),"interval":[float(low),float(high)],"n_groups":len(x),"resamples":n_resamples,"confidence":confidence,"status":"descriptive_small_sample" if len(x)<10 else "computed"}


def conformal_radius(scores, alpha=.1):
    """Finite-sample split-conformal quantile, including the infinity atom."""
    x=np.sort(np.asarray(scores,dtype=float))
    if x.ndim!=1 or not 0<alpha<1 or np.any(~np.isfinite(x)) or np.any(x<0): raise ValueError("Invalid calibration scores")
    k=math.ceil((len(x)+1)*(1-alpha))
    return float("inf") if k>len(x) else float(x[k-1])


def group_conformal_calibrate(prediction,target,mask,group_ids,alpha=.1,scale=None):
    """Max standardized error per independent group gives simultaneous group bands.

    Every declared group is retained. The maximum over a group's empty set of
    nonnegative residuals is zero; its target-set coverage is vacuous. This does
    not imply conditional coverage among groups with observed primary outcomes.
    A finite quantile does not imply exchangeability under condition shifts.
    """
    pred=_array(prediction); target=_array(target); mask=_array(mask).astype(bool)
    if pred.shape!=target.shape or target.shape!=mask.shape or pred.ndim<1 or len(group_ids)!=len(pred):
        raise ValueError("Calibration tensor shapes and group identifiers must agree")
    scale=np.ones_like(pred) if scale is None else _array(scale)
    if np.any(scale<=0) or np.any(~np.isfinite(scale)): raise ValueError("Calibration scale must be finite and positive")
    residual=np.abs(pred-target)/scale
    scores=[]; ids=[]; empty=0
    for group in sorted(set(group_ids)):
        idx=np.array([g==group for g in group_ids]); selected=residual[idx][mask[idx]]
        if len(selected):
            if not np.all(np.isfinite(selected)): raise ValueError("Failed forecast cannot be silently dropped from calibration")
            scores.append(float(selected.max())); ids.append(group)
        else:
            scores.append(0.); ids.append(group); empty+=1
    radius=conformal_radius(scores,alpha)
    return {"radius":radius,"alpha":alpha,"n_groups":len(scores),"empty_groups":empty,"group_ids":ids,"scores":scores,"finite":bool(np.isfinite(radius)),"method":"group_max_absolute_residual"}


def interval_metrics(lower,upper,target,mask,group_ids):
    """Simultaneous coverage over each group's defined target set.

    Empty target sets are covered vacuously and counted explicitly. The separate
    nonempty-group statistic prevents missingness from concealing undercoverage.
    """
    lower=_array(lower); upper=_array(upper); target=_array(target); mask=_array(mask).astype(bool)
    if lower.shape!=upper.shape or upper.shape!=target.shape or target.shape!=mask.shape or target.ndim<1 or len(group_ids)!=len(target):
        raise ValueError("Interval tensor shapes and group identifiers must agree")
    if np.any(~np.isfinite(target[mask])): raise ValueError("Observed interval targets must be finite")
    if np.any(lower>upper): raise ValueError("Inverted interval")
    cover=(lower<=target)&(target<=upper)
    group_coverage={}
    widths=[]; nonempty_coverage=[]; empty=0
    for g in sorted(set(group_ids)):
        idx=np.array([x==g for x in group_ids]); m=mask[idx]
        if m.any():
            group_coverage[g]=bool(cover[idx][m].all()); widths.extend((upper[idx]-lower[idx])[m].tolist())
            nonempty_coverage.append(group_coverage[g])
        else:
            group_coverage[g]=True; empty+=1
    return {"simultaneous_group_coverage":float(np.mean(list(group_coverage.values()))) if group_coverage else None,
            "group_coverage":group_coverage,"mean_width":float(np.mean(widths)) if widths else None,
            "n_groups":len(group_coverage),"empty_groups":empty,"nonempty_groups":len(nonempty_coverage),
            "nonempty_group_coverage":float(np.mean(nonempty_coverage)) if nonempty_coverage else None,
            "eligible_labels":int(mask.sum())}
