#!/usr/bin/env python3
"""Matched four-candidate selection-only search, followed by locked five-seed scoring.

This is an exploratory follow-up to initial screening, not a pristine confirmation.
The search never calls the trainer's calibration/test evaluation paths.
"""
import argparse
import copy
import json
from pathlib import Path
import shutil
import traceback
import ca_jepa
import numpy as np
from ca_jepa.cli import source_digest,trajectory_digest
from ca_jepa.data import load_trajectories
from ca_jepa.training import train_run,json_write


def main():
    p=argparse.ArgumentParser();p.add_argument("suite");p.add_argument("--dataset");p.add_argument("--output",required=True);p.add_argument("--resume",action="store_true")
    args=p.parse_args();suite=Path(args.suite);out=Path(args.output)
    if out.exists() and not args.resume:raise FileExistsError("Use --resume for an unchanged search; otherwise use a new directory")
    out.mkdir(parents=True,exist_ok=True)
    original=json.loads((suite/"protocol.json").read_text());splits=original["splits"]
    trajectories=load_trajectories(args.dataset or suite/"dataset")
    if trajectory_digest(trajectories)!=original["dataset_content_sha256"]:raise ValueError("Dataset changed")
    base=copy.deepcopy(original["config"])
    base.update(epochs=100,warmup_epochs=10,steps_per_epoch=4,patience=25,evaluation_roles=["select"])
    candidates={"ca_jepa":[],"fixed_jepa":[]}
    for lr in (3e-4,1e-3):
        for budget in (.3,1.):
            c=copy.deepcopy(base);c.update(learning_rate=lr,loss={"auxiliary_budget":budget});candidates["ca_jepa"].append(c)
        for weights in ([1/3,1/3,1/3],[.8,.1,.1]):
            c=copy.deepcopy(base);c.update(learning_rate=lr,fixed_auxiliary_weights=weights);candidates["fixed_jepa"].append(c)
    protocol={"stage":"exploratory selection-only tuning","source_sha256":source_digest(),"source_suite":str(suite),
              "dataset_content_sha256":trajectory_digest(trajectories),"splits":splits,"search_seeds":[101,202],
              "final_seeds":[11,23,37,51,71],"candidates":candidates}
    if (out/"tuning_protocol.json").exists():
        old=json.loads((out/"tuning_protocol.json").read_text())
        for key in ("candidates","splits","dataset_content_sha256","search_seeds","final_seeds"):
            if old[key]!=protocol[key]:raise RuntimeError("Tuning protocol changed")
        for source in (out/"source_snapshot").rglob("*.py"):
            current=Path(ca_jepa.__file__).parent/source.relative_to(out/"source_snapshot"/"ca_jepa")
            if current.read_bytes()!=source.read_bytes():raise RuntimeError(f"Executed source changed: {current}")
        protocol=old
    else:
        json_write(out/"tuning_protocol.json",protocol)
        shutil.copytree("src",out/"source_snapshot",ignore=shutil.ignore_patterns("__pycache__"))
    search={};selected={}
    for method,configs in candidates.items():
        search[method]=[]
        for index,cfg in enumerate(configs):
            scores=[];failures=[]
            for seed in protocol["search_seeds"]:
                print(f"TUNE {method} candidate={index} seed={seed}",flush=True)
                run=out/"trials"/method/f"candidate_{index}"/f"seed_{seed}"
                if (run/"failure.json").exists():failures.append(json.loads((run/"failure.json").read_text()));continue
                try:
                    receipt=json.loads((run/"receipt.json").read_text()) if (run/"receipt.json").exists() else train_run(trajectories,splits,cfg,method,seed,run)
                    assert set(receipt["evaluations"])=={"select_clean"}
                    scores.append(receipt["selection_mae"])
                except Exception as error:
                    traceback.print_exc();failure={"seed":seed,"error":str(error),"type":type(error).__name__}
                    json_write(run/"failure.json",failure);failures.append(failure)
            search[method].append({"index":index,"selection_scores":scores,"failures":failures,"mean_selection_mae":float(np.mean(scores)) if not failures else None})
        viable=[s for s in search[method] if s["mean_selection_mae"] is not None]
        if not viable:raise RuntimeError(f"All {method} candidates failed; no winner can be selected")
        winner=min(viable,key=lambda s:s["mean_selection_mae"])["index"]
        selected[method]=copy.deepcopy(configs[winner]);selected[method]["evaluation_roles"]=["select","calibration","test"]
        json_write(out/"search_results.json",search)
    json_write(out/"selected_configurations.json",selected)
    results={};final_failures=[]
    for method,cfg in selected.items():
        results[method]=[]
        for seed in protocol["final_seeds"]:
            print(f"FINAL {method} seed={seed}",flush=True)
            run=out/"final"/method/f"seed_{seed}"
            if (run/"failure.json").exists():
                final_failures.append({"method":method,**json.loads((run/"failure.json").read_text())});continue
            try:
                receipt=json.loads((run/"receipt.json").read_text()) if (run/"receipt.json").exists() else train_run(trajectories,splits,cfg,method,seed,run)
            except Exception as error:
                traceback.print_exc();failure={"seed":seed,"type":type(error).__name__,"error":str(error)}
                json_write(run/"failure.json",failure);final_failures.append({"method":method,**failure});continue
            results[method].append({"seed":seed,"selection_mae":receipt["selection_mae"],"test":receipt["evaluations"]["test_clean"],"seconds":receipt["training_and_evaluation_seconds"]})
            json_write(out/"final_results.json",results)
    json_write(out/"final_failures.json",final_failures)
    json_write(out/"completion.json",{"planned_search_runs":16,"completed_search_runs":sum(len(x["selection_scores"]) for rr in search.values() for x in rr),"planned_final_runs":10,"completed_final_runs":sum(map(len,results.values())),"failed_final_runs":len(final_failures),"status":"all_candidates_attempted"})
    print(json.dumps({m:{"mean_seed_mae":float(np.mean([x["test"]["mae"] for x in rr]))} for m,rr in results.items()}),flush=True)


if __name__=="__main__":main()
