#!/usr/bin/env python3
"""Render manuscript results only from existing machine-readable run artifacts."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]

def read(path):return json.loads((ROOT/path).read_text())
def esc(s):return str(s).replace("_",r"\_").replace("&",r"\&")
def fmt(x):return "--" if x is None else f"{x:.4f}"

def main():
    lines=[r"\subsection{Executed controlled benchmark}"]
    e=read("results/engineering_v1/ensemble_summary.json")
    s=read("results/engineering_v1/summary.json")
    b=read("results/engineering_v1/baseline_results.json")
    lines += [f"The controlled simulator comprised 80 independent simulated trajectories, with 32 inner-role, 16 meta-role, 8 selection, 12 calibration, and 12 test groups. Each trajectory contained 11 frames at 24-by-24 pixels. The fixed prefix ended at simulator time 2, with targets at 5, 8, and 10. The compact screening matrix completed {s['completed_runs']} of {s['planned_runs']} seed runs across 17 variants and five seeds. Each run allowed 30 epochs, two updates per epoch, five warm-up epochs, and selection patience 15. These are software and simulator experiments, not biological replicates."]
    lines += [r"\begin{table}[htbp]\centering\small",r"\caption{Controlled synthetic test errors. Neural rows use the exact five-seed predictive mixture; baseline point forecasts have no ensemble. MAE averages the three fixed horizons within each group.}",r"\begin{tabular}{lrrr}\toprule Method & Group MAE & RMSE & 90\% coverage\\\midrule"]
    for name in ["persistence","constant_rate","gaussian_process"]:
        v=b[name];lines.append(f"{esc(name)} & {fmt(v['mae'])} & {fmt(v['rmse'])} & --"+r"\\")
    for name in ["ca_jepa","fixed_jepa","fixed_role_matched","global_jepa","fixed_fusion","cnn_gru","numerical_gru","convlstm","same_frame","latent_persistence"]:
        v=e["methods"][name]["conditions"]["test_clean"]
        lines.append(f"{esc(name)} & {fmt(v['mae'])} & {fmt(v['rmse'])} & {fmt(v['coverage90'])}"+r"\\")
    lines += [r"\bottomrule\end{tabular}\label{tab:synthetic}\end{table}"]
    c=e["ensemble_primary_contrast"]
    lines += [f"The aggregate CA-JEPA minus fixed-JEPA ensemble difference was {c['mean_difference']:.5f}, with paired group-bootstrap 95\\% interval [{c['interval'][0]:.5f}, {c['interval'][1]:.5f}] over {c['n_groups']} simulator groups. The interval includes zero. Both neural methods were substantially worse than the numerical Gaussian process and constant-rate baseline. The controller therefore did not establish the proposed contribution on this screening task. This result also shows why a comparison against persistence alone would be misleading."]
    lines += [r"The complete ablation record retains all variants and disabled auxiliaries. The original descriptor-shuffling arm also consumed the model-initialization random stream; it is invalid for isolating descriptor association, and its raw results remain retained as invalidated evidence. The primary CA-JEPA versus fixed-weight comparison is unaffected. Representation diagnostics, seed variation, per-group errors, interval widths, missing-input failures, and runtimes accompany the endpoint scores. A favorable isolated horizon is not substituted for the declared aggregate screening comparison."]
    ca_interval=e["methods"]["ca_jepa"]["conditions"]["test_clean"]
    lines.append(f"CA-JEPA's empirical interval coverage was {ca_interval['coverage90']:.3f}, with mean interval width {ca_interval['interval_width']:.4f} in normalized-area units. The broad intervals and overcoverage do not establish calibrated nominal 90\\% uncertainty.")
    ap=ROOT/"results/engineering_v1/adaptation/summary.json"
    if ap.exists():
        a=json.loads(ap.read_text());v=a["roles"]["test"]
        lines += [r"\paragraph{Prefix adaptation.} "+f"The equal-prefix adaptation comparison retained all frozen and adapted predictions. On {v['group_seed_pairs']} test group-seed pairs ({v['independent_groups']} groups, {a['completed_seeds']} seeds), mean group-seed MAE changed from {v['mean_seed_frozen_mae']:.10f} to {v['mean_seed_adapted_mae']:.10f}. {v['negative_transfer_group_seed_pairs']} of {v['negative_transfer_denominator']} pairs worsened; {v['accepted_group_seed_pairs']} adapters passed the reserved-prefix check. These are simulator results. The group-seed count does not increase the number of independent experiments."]
    morphology=ROOT/"results/engineering_v1/morphology/summary.json"
    if morphology.exists():
        m=json.loads(morphology.read_text())
        ca=m["methods"]["ca_jepa"];fixed=m["methods"]["fixed_jepa"]
        lines.append(r"\paragraph{Morphology auxiliary.} "+f"The count heads performed poorly: mean seed count MAE was {ca['mean_seed_count_mae']:.2f} for CA-JEPA and {fixed['mean_seed_count_mae']:.2f} for fixed JEPA, compared with observed simulated counts from {m['count_min']:.0f} to {m['count_max']:.0f}. Count point forecasts invert the predicted log-count, not a predictive mean. Every eligible test count was positive; presence Brier scores do not establish event discrimination or zero-cell performance. No count labels were available for the public benchmark.")
    full=ROOT/"results/full_architecture_256_check.json"
    if full.exists():
        f=json.loads(full.read_text())
        lines.append(r"\paragraph{Full-layer numerical check.} "+f"The {f['parameters_total']:,}-parameter full configuration (including the EMA encoder) completed a forward/backward check with two simulated trajectories and 256-pixel images. Online gradients were finite and the target encoder received no gradients. This single check is separate from training a full-capacity model or establishing predictive efficacy.")
    tuned=ROOT/"results/engineering_tuned_v1/final_results.json"
    if tuned.exists():
        import numpy as np
        results=json.loads(tuned.read_text());search=read("results/engineering_tuned_v1/search_results.json")
        lines += [r"\subsection{Longer training after screening}",r"A separate exploratory follow-up used four candidate configurations per primary method and two search seeds, scoring only selection groups during search. Candidates varied learning rate and auxiliary allocation/budget. Training allowed 100 epochs, four updates per epoch, ten warm-up epochs, and patience 25. The selected configurations were then trained with the original five seeds and scored on the retained test partition. Because the earlier screening test had already been examined, this is a development follow-up, not a pristine confirmatory study."]
        n_failed=sum(len(c.get("failures",[])) for rr in search.values() for c in rr)
        n_ok=sum(len(c["selection_scores"]) for rr in search.values() for c in rr)
        lines.append(f"The search retained {n_ok} successful seed runs and {n_failed} failed runs. The failed CA-JEPA candidates at learning rate $10^{{-3}}$ produced nonfinite training objectives and were ineligible for selection. Selection chose CA-JEPA with learning rate $3\\times10^{{-4}}$ and auxiliary budget one, and fixed JEPA with learning rate $10^{{-3}}$ and weights $(0.8,0.1,0.1)$. Failed candidates were not assigned favorable scores.")
        if not all(len(results.get(name,[]))==5 for name in ("ca_jepa","fixed_jepa")):
            lines.append(r"The final comparison does not contain five completed runs for both methods. Counts below include only completed receipts; these are conditional-on-completion diagnostics. CA-JEPA has no complete all-seed mean, and its missing or failed seed is not averaged away as a complete five-seed comparison.")
        for name,rr in results.items():
            vals=[x["test"]["mae"] for x in rr]
            lines.append(f"For {esc(name)}, {len(rr)} final seeds produced mean seed MAE {np.mean(vals):.5f} (seed standard deviation {np.std(vals,ddof=1):.5f}). These are mean seed errors, distinct from the ensemble medians in Table~\\ref{{tab:synthetic}}.")
        failure_path=ROOT/"results/engineering_tuned_v1/final_failures.json"
        if failure_path.exists() and json.loads(failure_path.read_text()):
            lines.append(r"An additional final CA-JEPA seed retained a nonfinite training diagnostic and failed strict receipt serialization. Its checkpoint and predictions remain in the failure record but are not counted as a completed run.")
    public=ROOT/"results/public_v1/ensemble_summary.json"
    lines += [r"\subsection{Public acquisition-step development benchmark}"]
    audit_path=ROOT/"data/public/processed_index/acquisition_audit.json"
    if audit_path.exists():
        a=json.loads(audit_path.read_text());lines.append(f"The source audit attempted all 31 published processed archives and admitted {a['converted_movies']} movies under the retained conversion rules. Individual decoding failures and exclusions are recorded in the acquisition audit. These movie IDs are computational grouping units; their independence as biological preparations is unverified.")
    lines += [r"A metadata conflict prevents a verified common physical-clock interpretation: the original CIL MDCK records state a different acquisition interval and pixel scale from the processed archive parameters~\cite{cil_mdck,gigadb2015}. We preserve both claims and forecast at acquired-frame indices 24 and 36 from a prefix through index 12, with the first frame indexed zero. These are acquisition-step forecasts, not validated 5.8-hour or 8.7-hour forecasts. Normalized area does not require a pixel-to-micrometre conversion. The prospective biomaterial task remains specified in physical units."]
    if public.exists():
        p=json.loads(public.read_text());ps=read("results/public_v1/summary.json");pb=read("results/public_v1/baseline_results.json")
        protocol=read("results/public_v1/protocol.json")
        lines.append(f"The compact public matrix completed {ps['completed_runs']} of {ps['planned_runs']} planned seed runs. Role sizes were "+", ".join(f"{esc(k)}: {len(v)}" for k,v in protocol["splits"].items())+" movies. Counts were unavailable, so the morphology auxiliary was disabled by its data mask. Inputs were resized to 64-by-64 pixels without future-dependent intensity normalization.")
        lines += [r"\begin{table}[htbp]\centering\small",r"\caption{Public acquisition-step development errors, averaged across eligible indices 24 and 36. Missing annotations are masked, never treated as closure. Video-level grouping does not establish biological independence.}",r"\begin{tabular}{lrrr}\toprule Method & Group MAE & RMSE & Eligible labels\\\midrule"]
        for name in ["persistence","constant_rate","gaussian_process"]:
            v=pb[name];lines.append(f"{esc(name)} & {fmt(v['mae'])} & {fmt(v['rmse'])} & {v['eligible_labels']}"+r"\\")
        for name in ["ca_jepa","fixed_jepa","fixed_role_matched","global_jepa","fixed_fusion","cnn_gru","numerical_gru","convlstm"]:
            if name not in p["methods"]:continue
            v=p["methods"][name]["conditions"]["test_clean"];lines.append(f"{esc(name)} & {fmt(v['mae'])} & {fmt(v['rmse'])} & {v['eligible_labels']}"+r"\\")
        lines += [r"\bottomrule\end{tabular}\label{tab:public}\end{table}"]
        c=p.get("first_horizon_contrast")
        pooled=p.get("ensemble_primary_contrast")
        if pooled:lines.append(f"Across the two fixed checkpoints, the pooled ensemble difference was {pooled['mean_difference']:.5f}, with descriptive paired interval [{pooled['interval'][0]:.5f}, {pooled['interval'][1]:.5f}].")
        if c:lines.append(f"At the first fixed checkpoint (index {c['target_time']:.0f}), the CA-JEPA minus fixed-JEPA ensemble MAE difference was {c['mean_difference']:.5f}; the descriptive paired video-bootstrap interval was [{c['interval'][0]:.5f}, {c['interval'][1]:.5f}]. This interval does not repair unknown shared-preparation dependence.")
        nc=len(protocol["splits"]["calibration"])
        lines.append(f"There were {nc} calibration movies. The finite-sample 90\\% group-conformal rank was "+("unavailable, so the supplemental interval was unbounded. No finite guaranteed-coverage claim is made." if nc<9 else "available under the hypothetical exchangeability assumption; biological independence and shift coverage remain unestablished."))
    else:lines.append(r"Public training and scoring were not yet complete when this result section was generated. No public performance value is inserted in place of an unexecuted result.")
    full_suite=ROOT/"results/public_full_capacity_v1/ensemble_summary.json"
    if full_suite.exists():
        f=json.loads(full_suite.read_text());sfull=read("results/public_full_capacity_v1/summary.json")
        first=read("results/public_full_capacity_v1/ca_jepa/seed_11/receipt.json")
        lines += [r"\subsection{Exploratory full-capacity training}",
                  f"A separate public-data follow-up completed {sfull['completed_runs']} of {sfull['planned_runs']} requested runs, comprising the two primary methods and five declared seeds. The full architecture had {first['parameters_total']:,} total parameters including its EMA encoder and {first['parameters_optimized']:,} online optimizer parameters. It trained on the same 64-by-64 public images and retained splits, with at most 30 epochs, two updates per epoch, five warm-up epochs, and selection patience 15. The group batch size was reduced from 16 to four for local memory use; the architecture and batch-size changes are therefore not separately identified. This follow-up began after inspection of the compact results and is exploratory. It does not train at 256-pixel resolution or constitute an independent biological replication.",
                  r"\begin{table}[htbp]\centering\small",r"\caption{Full-capacity public development comparison at 64-pixel resolution. Exact five-seed mixture medians are scored on the same five test movies and eight eligible outcomes.}",r"\begin{tabular}{lrrr}\toprule Method & Group MAE & RMSE & 90\% coverage\\\midrule"]
        for name in ("ca_jepa","fixed_jepa"):
            entry=f["methods"][name];v=entry["conditions"]["test_clean"]
            if entry["ensemble_members"]!=5:raise RuntimeError("Full-capacity table requires all five completed seeds")
            lines.append(f"{esc(name)} & {fmt(v['mae'])} & {fmt(v['rmse'])} & {fmt(v['coverage90'])}"+r"\\")
        lines += [r"\bottomrule\end{tabular}\label{tab:full-capacity}\end{table}"]
        c=f["ensemble_primary_contrast"]
        lines.append(f"The full-capacity CA-JEPA minus fixed-JEPA ensemble difference was {c['mean_difference']:.5f}, with descriptive movie-bootstrap interval [{c['interval'][0]:.5f}, {c['interval'][1]:.5f}]. The unchanged constant-rate baseline scored {pb['constant_rate']['mae']:.5f} on these outcomes. These are normalized-area development errors, with the same unresolved preparation independence and physical-clock limitations as the compact public study.")
        selected=[read(f"results/public_full_capacity_v1/ca_jepa/seed_{seed}/receipt.json") for seed in (11,23,37,51,71)]
        n_warmup=sum(r["selected_epoch"]<r["configuration"]["warmup_epochs"] for r in selected)
        lines.append(f"Checkpoint selection chose {n_warmup} of the five CA-JEPA models during the fixed-weight warm-up, before controller updates. Thus a numerical advantage of the CA-JEPA training configuration cannot be attributed to adaptive weighting. The pooled ensemble interval includes zero. The index-24 ensemble difference was {f['first_horizon_contrast']['mean_difference']:.5f}, with descriptive interval [{f['first_horizon_contrast']['interval'][0]:.5f}, {f['first_horizon_contrast']['interval'][1]:.5f}]; that narrower contrast does not resolve the checkpoint-mechanism limitation, test exposure, or preparation dependence.")
    shifts=ROOT/"results/public_shifts/summary.json"
    if shifts.exists():
        q=json.loads(shifts.read_text());lines += [r"\subsection{Condition and acquisition-prefix sensitivity}",f"The shift runner completed {q['completed_seed_runs']} seed runs across {q['completed_folds']} explicit holdout folds. Complete per-fold errors and simple baselines are retained. Acquisition-name prefixes are proxies, not verified batches; these analyses remain exploratory."]
        h=read("results/public_shifts/horizon_analysis.json")
        lines += [r"\begin{table}[htbp]\centering\small",r"\caption{Out-of-fold public errors by checkpoint. Neural errors average seed-specific absolute errors within each movie; these are not ensemble-median scores. Each movie occurs once per holdout axis.}",r"\begin{tabular}{llrrrrr}\toprule Holdout & Index & Videos & CA-JEPA & Fixed & Rate & GP\\\midrule"]
        for axis,label in (("condition","Condition"),("prefix_proxy","Prefix")):
            for horizon in ("24.0","36.0"):
                entry=h["pooled_by_axis"][axis][horizon];m=entry["methods"]
                lines.append(f"{label} & {float(horizon):.0f} & {m['ca_jepa']['eligible_videos']} & {m['ca_jepa']['mae']:.4f} & {m['fixed_jepa']['mae']:.4f} & {m['constant_rate']['mae']:.4f} & {m['gaussian_process']['mae']:.4f}"+r"\\")
        lines += [r"\bottomrule\end{tabular}\label{tab:shift}\end{table}"]
        for axis,label in (("condition","condition"),("prefix_proxy","acquisition-prefix")):
            c=h["pooled_by_axis"][axis]["24.0"]["ca_minus_fixed"]
            lines.append(f"At index 24 under {label} holdout, the CA-JEPA minus fixed difference was {c['mean_difference']:.5f}, with descriptive movie-bootstrap interval [{c['interval'][0]:.5f}, {c['interval'][1]:.5f}]. These intervals do not establish independent biological replication or include model-refitting uncertainty.")
        lines += [r"The constant-rate baseline had substantially lower error than either neural method at both checkpoints. The apparent secondary advantage over fixed weights under condition holdout does not overcome this stronger comparator or the lack of advantage under acquisition-prefix holdout. Only 19 movies had index-36 labels; the entire DA3 plus HGF condition is not evaluated at that checkpoint."]
    pa=ROOT/"results/public_v1/adaptation/summary.json"
    if pa.exists():
        v=json.loads(pa.read_text())["roles"]["test"]
        lines += [r"\paragraph{Public prefix adaptation.} "+f"Forecasting index 36 after observing through index 24 produced mean seed MAE {v['mean_seed_frozen_mae']:.7f} frozen and {v['mean_seed_adapted_mae']:.7f} adapted. There were {v['negative_transfer_denominator']} scored movie-seed pairs, of which {v['negative_transfer_group_seed_pairs']} worsened. The five nominal test movies supplied only three scored movies at this horizon. This negligible descriptive difference does not establish an adaptation benefit."]
    corrected=[]
    for dataset in ("engineering","public"):
        path=ROOT/("results/"+dataset+"_descriptor_corrected_v2/ensemble_summary.json")
        if path.exists():
            c=json.loads(path.read_text())["methods"]["shuffled_descriptor"]
            corrected.append(f"The {dataset} replacement completed {c['ensemble_members']} seeds with exact-ensemble group MAE {c['conditions']['test_clean']['mae']:.5f}.")
    if corrected:
        lines += [r"\subsection{Corrected descriptor control}",r"A private permutation generator now preserves the model-initialization random state while retaining the same shuffled descriptor rows. The original five-seed shuffle arms in each dataset are invalidated and retained; replacement runs use the same data, splits, budgets, and declared seeds. This is a correctness repair after screening, not a new pristine confirmatory study."]+corrected
    (ROOT/"manuscript/results_generated.tex").write_text("\n\n".join(lines)+"\n")


if __name__=="__main__":main()
