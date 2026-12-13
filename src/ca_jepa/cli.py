"""Command-line entry points; every result names its actual evidence level."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import shutil

import numpy as np
import torch
import yaml

from .data import make_synthetic,save_trajectories,load_trajectories,split_groups,make_batch,select_groups
from .baselines import persistence,constant_rate,exponential_decay,GaussianProcessBaseline,RidgeResidualBaseline
from .metrics import regression_metrics,paired_cluster_bootstrap
from .training import METHODS,train_run,json_write


def source_digest():
    digest=hashlib.sha256()
    for p in sorted(Path(__file__).parent.glob("*.py")):
        digest.update(p.name.encode());digest.update(p.read_bytes())
    return digest.hexdigest()


def trajectory_digest(trajectories):
    digest=hashlib.sha256()
    for tr in sorted(trajectories,key=lambda t:(t.experiment_id,t.specimen_id,t.field_id)):
        for name in ("experiment_id","specimen_id","field_id","condition","source"):
            digest.update(name.encode());digest.update(str(getattr(tr,name)).encode())
        for name in ("times","images","target","target_mask","image_mask","metadata","count","count_mask"):
            array=getattr(tr,name)
            digest.update(name.encode())
            if array is not None:
                array=np.ascontiguousarray(array)
                digest.update(str(array.dtype).encode());digest.update(str(array.shape).encode());digest.update(array.tobytes())
    return digest.hexdigest()


def run_baselines(trajectories,splits,cfg,out):
    fit=make_batch(select_groups(trajectories,splits["fit"]+splits["meta"]),cfg["cutoff"],cfg["future_times"])
    selection=make_batch(select_groups(trajectories,splits["select"]),cfg["cutoff"],cfg["future_times"])
    test=make_batch(select_groups(trajectories,splits["test"]),cfg["cutoff"],cfg["future_times"])
    scores=[];best=None
    for length in (.3,1.,3.):
        gp=GaussianProcessBaseline(length_scale=length).fit(fit)
        metric=regression_metrics(gp.predict(selection),selection["target"],selection["target_mask"],selection["group_ids"])
        scores.append({"length_scale":length,"selection_mae":metric["mae"]})
        if best is None or metric["mae"]<best[0]:best=(metric["mae"],gp)
    ridge_trials=[];best_ridge=None
    for penalty in (.01,.1,1.,10.):
        ridge=RidgeResidualBaseline(penalty=penalty).fit(fit)
        metric=regression_metrics(ridge.predict(selection),selection["target"],selection["target_mask"],selection["group_ids"])
        ridge_trials.append({"penalty":penalty,"selection_mae":metric["mae"]})
        if best_ridge is None or metric["mae"]<best_ridge[0]:best_ridge=(metric["mae"],ridge)
    assert best is not None and best_ridge is not None
    result={}
    for name,prediction in (("persistence",persistence(test)),("constant_rate",constant_rate(test)),
                            ("exponential_decay",exponential_decay(test)),("ridge_residual",best_ridge[1].predict(test)),
                            ("gaussian_process",best[1].predict(test))):
        if torch.is_tensor(prediction):prediction=prediction.numpy()
        result[name]=regression_metrics(prediction,test["target"],test["target_mask"],test["group_ids"],test["specimen_ids"],test["field_ids"])
        np.savez_compressed(out/f"{name}_predictions.npz",prediction=prediction,target=test["target"].numpy(),mask=test["target_mask"].numpy(),groups=np.asarray(test["group_ids"]))
    result["gp_selection_trials"]=scores
    result["ridge_selection_trials"]=ridge_trials
    json_write(out/"baseline_results.json",result)
    return result


def run_suite(args):
    cfg=yaml.safe_load(Path(args.config).read_text());out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    if torch.get_num_threads()!=cfg.get("cpu_threads",1):torch.set_num_threads(cfg.get("cpu_threads",1))
    biological_units=None
    if getattr(args,"biological_manifest",None):
        from .biological import read_units, bind_parents
        biological_units=read_units(args.biological_manifest)
        if any(unit.role=="confirmation" for unit in biological_units):
            raise ValueError("Development runner cannot open a confirmation cohort")
        if len({unit.task for unit in biological_units})!=1 or biological_units[0].task not in {"scratch_closure","porcine_healing"}:
            raise ValueError("Forecasting endpoints must remain separate tasks")
    if args.dataset:
        trajectories=load_trajectories(args.dataset)
    else:
        if cfg["evidence_type"]!="synthetic_engineering":raise ValueError("Real-data suite requires --dataset")
        trajectories=make_synthetic(**cfg.get("synthetic",{}))
        if not (out/"dataset"/"manifest.json").exists():save_trajectories(trajectories,out/"dataset")
    if biological_units is not None:
        trajectories=bind_parents(trajectories,biological_units,allow_acquisition_only=getattr(args,"allow_acquisition_only",False))
    has_synthetic=any(t.source.startswith("synthetic") for t in trajectories)
    if has_synthetic and cfg["evidence_type"]!="synthetic_engineering":
        raise ValueError("Synthetic trajectories cannot be relabeled as biological/public evidence")
    dataset_digest=trajectory_digest(trajectories)
    source_hash=source_digest()
    if args.split_manifest:
        splits=json.loads(Path(args.split_manifest).read_text())
        from .data import assert_disjoint_groups
        assert_disjoint_groups(splits)
        if set().union(*[set(v) for v in splits.values()])!={t.experiment_id for t in trajectories}:raise ValueError("Split manifest must partition every dataset group")
    else:splits=split_groups(trajectories,fractions=cfg.get("split_fractions"),seed=cfg.get("split_seed",101))
    protocol={"config":cfg,"splits":splits,"dataset_content_sha256":dataset_digest,"source_sha256":source_hash,
              "data_sources":sorted(set(t.source for t in trajectories)),"claim_boundary":"Development/software evidence only; no biomaterial validation"}
    if biological_units is not None:
        protocol["biological_manifest_sha256"]=hashlib.sha256(Path(args.biological_manifest).read_bytes()).hexdigest()
    protocol_path=out/"protocol.json"
    if protocol_path.exists():
        old=json.loads(protocol_path.read_text())
        if old!=protocol:raise RuntimeError("Protocol/source changed; retain this run and choose a new output directory")
    else:
        json_write(protocol_path,protocol)
        shutil.copytree(Path(__file__).parent,out/"source_snapshot"/"ca_jepa",ignore=shutil.ignore_patterns("__pycache__"))
    if not (out/"baseline_results.json").exists():run_baselines(trajectories,splits,cfg,out)
    methods=args.methods or cfg.get("methods",list(METHODS));seeds=cfg.get("seeds",[11,23,37,51,71])
    complete=[];failed=[]
    for method in methods:
        for seed in seeds:
            run_dir=out/method/f"seed_{seed}"
            receipt=run_dir/"receipt.json"
            if receipt.exists():
                saved=json.loads(receipt.read_text())
                if (saved.get("status")!="completed" or saved.get("configuration")!=cfg
                    or saved.get("method")!=method or saved.get("seed")!=seed
                    or saved.get("checkpoint_sha256")!=hashlib.sha256((run_dir/"checkpoint.pt").read_bytes()).hexdigest()):
                    raise RuntimeError("Existing run receipt/checkpoint failed integrity verification")
                complete.append(str(receipt.relative_to(out)));continue
            if (run_dir/"failure.json").exists():
                failed.append(json.loads((run_dir/"failure.json").read_text()));continue
            print(f"START {method} seed={seed}",flush=True)
            try:
                result=train_run(trajectories,splits,cfg,method,seed,run_dir)
                result.update(source_sha256=source_hash,dataset_content_sha256=dataset_digest,
                              protocol_sha256=hashlib.sha256(protocol_path.read_bytes()).hexdigest())
                json_write(receipt,result)
                complete.append(str(receipt.relative_to(out)))
                print(f"DONE {method} seed={seed} test_mae={result['evaluations']['test_clean']['mae']:.6f} seconds={result['training_and_evaluation_seconds']:.1f}",flush=True)
            except Exception as error:
                traceback.print_exc()
                failure={"method":method,"seed":seed,"type":type(error).__name__,"error":str(error)}
                json_write(run_dir/"failure.json",failure);failed.append(failure)
            json_write(out/"progress.json",{"completed":complete,"failed":failed,"planned_runs":len(methods)*len(seeds)})
    summary={"evidence_type":cfg["evidence_type"],"completed_runs":len(complete),"planned_runs":len(methods)*len(seeds),"failed_runs":failed,"methods":{}}
    for method in methods:
        receipts=[json.loads((out/method/f"seed_{seed}"/"receipt.json").read_text()) for seed in seeds if (out/method/f"seed_{seed}"/"receipt.json").exists()]
        if not receipts:continue
        maes=[r["evaluations"]["test_clean"]["mae"] for r in receipts]
        groups=receipts[0]["evaluations"]["test_clean"]["group_mae"]
        mean_groups={g:float(np.mean([r["evaluations"]["test_clean"]["group_mae"][g] for r in receipts])) for g in groups}
        summary["methods"][method]={"seeds":len(receipts),"mean_seed_mae":float(np.mean(maes)),"seed_sd":float(np.std(maes,ddof=1)) if len(maes)>1 else None,"group_mae_averaged_over_seeds":mean_groups,"seconds":sum(r["training_and_evaluation_seconds"] for r in receipts)}
    if "ca_jepa" in summary["methods"] and "fixed_jepa" in summary["methods"]:
        summary["primary_contrast"]=paired_cluster_bootstrap(summary["methods"]["ca_jepa"]["group_mae_averaged_over_seeds"],summary["methods"]["fixed_jepa"]["group_mae_averaged_over_seeds"])
    json_write(out/"summary.json",summary)
    print(json.dumps(summary,indent=2),flush=True)
    return 1 if failed else 0


def main():
    parser=argparse.ArgumentParser(description=__doc__);commands=parser.add_subparsers(dest="command",required=True)
    suite=commands.add_parser("suite");suite.add_argument("--config",required=True);suite.add_argument("--output",required=True)
    suite.add_argument("--dataset");suite.add_argument("--split-manifest");suite.add_argument("--methods",nargs="+",choices=sorted(METHODS))
    suite.add_argument("--biological-manifest")
    suite.add_argument("--allow-acquisition-only",action="store_true",help="Explicit exploratory use; never confirmation")
    args=parser.parse_args()
    return run_suite(args)


if __name__=="__main__":sys.exit(main())
