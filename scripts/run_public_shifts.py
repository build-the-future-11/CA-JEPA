#!/usr/bin/env python3
"""Execute the frozen condition and acquisition-prefix sensitivity partitions."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import yaml
from ca_jepa.training import json_write


def main():
    p=argparse.ArgumentParser();p.add_argument("--dataset",default="data/public/processed_index")
    p.add_argument("--protocol",default="protocols/public_index/audit.json");p.add_argument("--config",default="configs/public.yaml")
    p.add_argument("--output",default="results/public_shifts");args=p.parse_args()
    protocol=json.loads(Path(args.protocol).read_text());out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    cfg=yaml.safe_load(Path(args.config).read_text());cfg["methods"]=["ca_jepa","fixed_jepa"]
    config_path=out/"configuration.yaml"
    text=yaml.safe_dump(cfg,sort_keys=False)
    if config_path.exists() and config_path.read_text()!=text:raise RuntimeError("Shift configuration changed")
    config_path.write_text(text)
    result={"evidence_type":"public_acquisition_index_development","completed_seed_runs":0,"completed_folds":0,"folds":[]}
    for fold in protocol["folds"]:
        folder=out/fold["name"]
        manifest=Path(args.protocol).parent/(fold["name"]+".json")
        command=[sys.executable,"-m","ca_jepa.cli","suite","--config",str(config_path),"--output",str(folder),"--dataset",args.dataset,"--split-manifest",str(manifest)]
        print("START FOLD",fold["name"],fold["held_out"],flush=True)
        with (out/(fold["name"]+".log")).open("a") as log:code=subprocess.call(command,stdout=log,stderr=subprocess.STDOUT)
        if (folder/"summary.json").exists():
            summary=json.loads((folder/"summary.json").read_text())
            result["completed_seed_runs"]+=summary["completed_runs"]
            result["completed_folds"]+=int(not summary["failed_runs"])
            result["folds"].append({"name":fold["name"],"held_out":fold["held_out"],"axis":fold["axis"],"exit_code":code,
                                    "summary":summary,"baseline":json.loads((folder/"baseline_results.json").read_text())})
        else:result["folds"].append({"name":fold["name"],"exit_code":code,"status":"no_completed_summary"})
        json_write(out/"summary.json",result)
        print("END FOLD",fold["name"],"exit",code,flush=True)
    print(json.dumps({k:v for k,v in result.items() if k!="folds"}),flush=True)


if __name__=="__main__":main()
