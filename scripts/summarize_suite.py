#!/usr/bin/env python3
"""Exact seed-ensemble analysis and publication figures from retained predictions."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.special import expit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ca_jepa.distributions import HurdleLogNormalMixture,ensemble_distribution
from ca_jepa.metrics import paired_cluster_bootstrap,conformal_radius
from ca_jepa.training import json_write,summarize_rows


def ensemble_rows(run_dirs,key):
    templates=[];arrays=[];members=[]
    for directory in run_dirs:
        templates.append(json.loads((directory/f"predictions_{key}.json").read_text()))
        arrays.append(dict(np.load(directory/f"distribution_{key}.npz",allow_pickle=False)))
    if not templates:raise ValueError("No completed seed runs")
    identity=lambda rows:[(r["group"],r["specimen"],r["field"],r["cutoff"],r["target_time"],r["eligible"],r["target"]) for r in rows]
    if any(identity(rows)!=identity(templates[0]) for rows in templates[1:]):raise ValueError("Seed predictions do not align")
    failure=np.logical_or.reduce([a["failure"] for a in arrays]);valid=~failure
    for directory,a in zip(run_dirs,arrays):
        config=json.loads((directory/"receipt.json").read_text())["model_config"]
        members.append(HurdleLogNormalMixture(a["mu"][valid],a["sigma"][valid],a["weights"][valid],
                                             expit(a["zero_logit"][valid]) if config["hurdle"] else 0.,config["outcome_scale"]))
    ensemble=ensemble_distribution(members)
    median=ensemble.quantile(.5);lo=ensemble.quantile(.05);hi=ensemble.quantile(.95)
    rows=[dict(r) for r in templates[0]];horizon=arrays[0]["mu"].shape[1]
    truth=np.asarray([r["target"] if r["eligible"] else 0. for r in rows]).reshape(len(failure),horizon)
    nll=ensemble.nll(truth[valid]);position=0
    for i in range(len(failure)):
        for h in range(horizon):
            r=rows[i*horizon+h];r["failure"]=bool(failure[i])
            if not failure[i]:
                r.update(prediction=float(median[position,h]),low=float(lo[position,h]),high=float(hi[position,h]),
                         nll=float(nll[position,h]) if r["eligible"] else None,
                         zero_probability=float(ensemble.p0[position,h]))
        if not failure[i]:position+=1
    return rows


def conformal_report(calibration,test,alpha=.1):
    # Raw-scale absolute residuals include genuine zero wounds without log(0).
    groups=sorted({r["group"] for r in calibration});scores=[];empty=0
    for group in groups:
        rr=[r for r in calibration if r["group"]==group and r["eligible"]]
        if any(r["failure"] for r in rr):return {"status":"calibration_prediction_failure"}
        if not rr:empty+=1
        scores.append(max([abs(r["target"]-r["prediction"]) for r in rr],default=0.))
    radius=conformal_radius(scores,alpha)
    coverage=[]
    for group in sorted({r["group"] for r in test}):
        rr=[r for r in test if r["group"]==group and r["eligible"]]
        if any(r["failure"] for r in rr):coverage.append(False)
        else:coverage.append(all(max(0,r["prediction"]-radius)<=r["target"]<=r["prediction"]+radius for r in rr))
    return {"method":"raw-scale group maximum absolute residual", "alpha":alpha,
            "radius":float(radius) if np.isfinite(radius) else None,"unbounded":not np.isfinite(radius),
            "calibration_groups":len(groups),"empty_calibration_groups":empty,"scores":scores,
            "empirical_simultaneous_group_coverage":float(np.mean(coverage)) if coverage else None,
            "guarantee":"Requires exchangeable groups; no guarantee for condition/batch shift"}


def main():
    parser=argparse.ArgumentParser();parser.add_argument("suite");args=parser.parse_args();root=Path(args.suite)
    protocol=json.loads((root/"protocol.json").read_text());summary=json.loads((root/"summary.json").read_text())
    report={"evidence_type":summary["evidence_type"],"methods":{},"source_summary":"summary.json"}
    for method in summary["methods"]:
        dirs=sorted(p.parent for p in (root/method).glob("seed_*/receipt.json"))
        report["methods"][method]={"ensemble_members":len(dirs),"conditions":{}}
        for key in ("select_clean","calibration_clean","test_clean","test_image_missing","test_image_absent","test_numerical_delayed","test_blur","test_both_absent"):
            rows=ensemble_rows(dirs,key)
            json_write(root/"ensembles"/f"{method}_{key}.json",rows)
            report["methods"][method]["conditions"][key]=summarize_rows(rows)
            report["methods"][method]["conditions"][key]["by_horizon"]={str(t):summarize_rows([r for r in rows if r["target_time"]==t]) for t in sorted({r["target_time"] for r in rows})}
        cal=json.loads((root/"ensembles"/f"{method}_calibration_clean.json").read_text())
        test=json.loads((root/"ensembles"/f"{method}_test_clean.json").read_text())
        report["methods"][method]["conformal"]=conformal_report(cal,test)
    if {"ca_jepa","fixed_jepa"}<=set(report["methods"]):
        report["ensemble_primary_contrast"]=paired_cluster_bootstrap(
            report["methods"]["ca_jepa"]["conditions"]["test_clean"]["group_mae"],
            report["methods"]["fixed_jepa"]["conditions"]["test_clean"]["group_mae"])
        first_horizon=sorted(report["methods"]["ca_jepa"]["conditions"]["test_clean"]["by_horizon"],key=float)[0]
        ca=report["methods"]["ca_jepa"]["conditions"]["test_clean"]["by_horizon"][first_horizon]
        fixed=report["methods"]["fixed_jepa"]["conditions"]["test_clean"]["by_horizon"][first_horizon]
        if ca["group_mae"] and set(ca["group_mae"])==set(fixed["group_mae"]):
            report["first_horizon_contrast"]={"target_time":float(first_horizon),**paired_cluster_bootstrap(ca["group_mae"],fixed["group_mae"])}
    json_write(root/"ensemble_summary.json",report)
    baseline=json.loads((root/"baseline_results.json").read_text())
    methods=list(report["methods"])
    names=["persistence","constant_rate","gaussian_process"]+methods
    values=[baseline[n]["mae"] for n in names[:3]]+[report["methods"][n]["conditions"]["test_clean"]["mae"] for n in methods]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False})
    fig,ax=plt.subplots(figsize=(7.8,6.5));order=np.argsort(values)
    ax.barh(np.asarray(names)[order],np.asarray(values)[order],color=["#c95543" if names[i]=="ca_jepa" else "#2e6685" for i in order])
    ax.invert_yaxis();ax.set_xlabel("Group MAE (normalized wound area; lower is better)")
    ax.set_title("Synthetic engineering fixture" if summary["evidence_type"]=="synthetic_engineering" else "Public wound-assay development benchmark")
    fig.tight_layout();fig.savefig(root/"performance.pdf");fig.savefig(root/"performance.png",dpi=180);plt.close(fig)
    text=["# Executed experiment report", "",f"Evidence: **{summary['evidence_type']}**. {summary['completed_runs']}/{summary['planned_runs']} planned seed runs completed.","",
          "The neural entries below use the exact mixture of seed distributions. Seed dispersion remains in summary.json and is not a biological sample size.","",
          "| Method | Group MAE | RMSE | Empirical 90% interval coverage | Failed eligible labels |", "|---|---:|---:|---:|---:|"]
    for n in names[:3]:text.append(f"| {n} | {baseline[n]['mae']:.6f} | {baseline[n]['rmse']:.6f} | not estimated | {baseline[n]['failed_labels']} |")
    for n in methods:
        m=report["methods"][n]["conditions"]["test_clean"]
        text.append(f"| {n} | {m['mae']:.6f} | {m['rmse']:.6f} | {m['coverage90']:.3f} | {m['failed_labels']} |")
    if "ensemble_primary_contrast" in report:
        c=report["ensemble_primary_contrast"]
        text += ["",f"Primary difference (CA-JEPA minus fixed JEPA): {c['mean_difference']:.6f}; paired group bootstrap interval {c['interval']}. This exploratory comparison has no prespecified practical margin and cannot establish the original confirmatory hypothesis."]
    text += ["","All raw predictions, failures, selection histories, split assignments, checkpoint hashes and input cutoffs are retained. No material-response or healing conclusion follows from these experiments."]
    (root/"REPORT.md").write_text("\n".join(text)+"\n")
    print(root/"REPORT.md")


if __name__=="__main__":main()
