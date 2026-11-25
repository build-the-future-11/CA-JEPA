#!/usr/bin/env python3
"""Publish corrected comparison tables without rewriting original run records."""
from pathlib import Path
import copy,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1];out=root/"results/final_comparison";out.mkdir(parents=True,exist_ok=True)
for dataset in ("engineering","public"):
    original=root/"results"/(dataset+"_v1")
    corrected=root/"results"/(dataset+"_descriptor_corrected_v2")
    old=json.loads((original/"ensemble_summary.json").read_text())
    new=json.loads((corrected/"ensemble_summary.json").read_text())
    replacement=new["methods"]["shuffled_descriptor"]
    if replacement["ensemble_members"]!=5:raise RuntimeError("Corrected ablation requires five completed seeds")
    if replacement["conditions"]["test_clean"]["group_mae"].keys()!=old["methods"]["shuffled_descriptor"]["conditions"]["test_clean"]["group_mae"].keys():
        raise RuntimeError("Corrected comparison changed the eligible test groups")
    result=copy.deepcopy(old)
    result["invalidated_original_descriptor_result"]=old["methods"]["shuffled_descriptor"]
    result["methods"]["shuffled_descriptor"]=replacement
    result["provenance"]={"original_suite":str(original.relative_to(root)),"descriptor_replacement_suite":str(corrected.relative_to(root)),
                         "reason":"Original torch.randperm consumed model-initialization RNG; private-generator replacement isolates descriptor shuffling.",
                         "original_runs_retained":True,"other_comparisons_unchanged":True}
    (out/(dataset+".json")).write_text(json.dumps(result,indent=2)+"\n")
    baselines=json.loads((original/"baseline_results.json").read_text())
    names=["persistence","constant_rate","gaussian_process"]+list(result["methods"])
    values=[baselines[n]["mae"] for n in names[:3]]+[result["methods"][n]["conditions"]["test_clean"]["mae"] for n in names[3:]]
    labels=[n.replace("_"," ")+(" (corrected)" if n=="shuffled_descriptor" else "") for n in names]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False})
    fig,ax=plt.subplots(figsize=(8,6.4));order=np.argsort(values)
    ax.barh(np.array(labels)[order],np.array(values)[order],color=["#b55c3c" if names[i]=="ca_jepa" else "#2e6685" for i in order])
    ax.invert_yaxis();ax.set_xlabel("Group MAE (normalized wound area; lower is better)")
    ax.set_title("Controlled synthetic benchmark" if dataset=="engineering" else "Public acquisition-step development benchmark")
    fig.tight_layout();fig.savefig(out/(dataset+"_performance.pdf"));fig.savefig(out/(dataset+"_performance.png"),dpi=180);plt.close(fig)
    warning="> Audit update: the original descriptor-shuffle arm is invalid for isolating descriptor effects because it also changed initialization. Its replacement is in `results/"+dataset+"_descriptor_corrected_v2`; the consolidated table is `results/final_comparison/"+dataset+".json`. Original predictions remain retained.\n\n"
    report=original/"REPORT.md"
    text=report.read_text()
    if not text.startswith("> Audit update:"):report.write_text(warning+text)
    print(dataset,"corrected descriptor MAE",replacement["conditions"]["test_clean"]["mae"])
