#!/usr/bin/env python3
"""Retain the entire frozen Fourier comparison, including unfavorable outcomes."""
from pathlib import Path
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import analyze_continuation as retained
from summarize_suite import ensemble_rows
from ca_jepa.training import json_write, summarize_rows
from ca_jepa.cli import source_digest

ROOT=Path(__file__).resolve().parents[1]
DIRECTORY=ROOT/'results/fourier_20261119'
SUITE='public_256_fourier_v1'
LABELS={'residual_numerical':'Numerical residual','residual_ca_jepa':'Raw-image CA',
        'composition_control_ca':'Composition control','fourier_fixed_ca':'Fixed Fourier CA',
        'fourier_learned_ca':'Learned Fourier CA'}


def main():
    plan=retained.read(DIRECTORY/'plan.json')
    if source_digest()!=plan['source_sha256']:
        raise RuntimeError('Run the analysis with the frozen Fourier source')
    protocol=retained.read(ROOT/'results'/SUITE/'protocol.json')
    completion=retained.read(ROOT/'results'/SUITE/'summary.json')
    if completion['completed_runs']+len(completion['failed_runs'])!=plan['planned_runs']:
        raise RuntimeError('Every declared slot must resolve before the final Fourier analysis')
    if protocol['source_sha256']!=plan['source_sha256']:
        raise RuntimeError('Source changed after the frozen plan')
    for name in ('config','splits'):
        expected=plan['config_sha256' if name=='config' else 'split_sha256']
        if hashlib.sha256((ROOT/plan[name]).read_bytes()).hexdigest()!=expected:
            raise RuntimeError('Frozen input changed: '+name)
    for name in ('scripts/analyze_fourier.py','scripts/analyze_continuation.py','scripts/summarize_suite.py',
                 'results/fourier_20261119/software_verification.json'):
        retained.bind(ROOT/name)
    study=retained.study(SUITE)
    result={'status':'complete','suite':SUITE,'estimand':plan['primary_estimand'],
            'claim_boundary':plan['interpretation'],'study':study,'contrasts':{},
            'matched_completed_seed_contrasts':{},'baseline_replay':[],
            'parameter_counts':plan['parameter_counts']}
    result['infrastructure_records']={p.name:retained.read(p) for p in sorted(DIRECTORY.glob('orchestrator_interruption_*.json'))}
    result['execution_record']=retained.read(DIRECTORY/'parallel_execution_persistent.json')
    def endpoint(method):
        item=study['methods'][method]
        return {**item['conditions']['test_clean'],'_ensemble_seeds':[r['seed'] for r in item['seed_runs']]}
    pairs=[]
    for fourier in ('fourier_fixed_ca','fourier_learned_ca'):
        pairs.extend((fourier,base) for base in ('residual_ca_jepa','residual_numerical','composition_control_ca'))
    pairs.append(('fourier_learned_ca','fourier_fixed_ca'))
    for first,second in pairs:
        a,b=endpoint(first),endpoint(second);key=first+'_minus_'+second
        result['contrasts'][key]=retained.contrast(a,b)
        result['contrasts'][key]['by_horizon']={t:retained.contrast(a['by_horizon'][t],b['by_horizon'][t]) for t in a['by_horizon']}
        common=sorted(set(a['_ensemble_seeds'])&set(b['_ensemble_seeds']))
        if common:
            endpoints=[]
            for method in (first,second):
                rows=ensemble_rows([ROOT/'results'/SUITE/method/f'seed_{s}' for s in common],'test_clean')
                endpoints.append({**summarize_rows(rows),'_ensemble_seeds':common})
            result['matched_completed_seed_contrasts'][key]=retained.contrast(*endpoints)
        else:result['matched_completed_seed_contrasts'][key]={'status':'no_common_completed_seeds'}
    # Baseline replay checks guard the new source integration against unintended
    # alterations to the two previously evaluated comparators.
    for method in ('residual_numerical','residual_ca_jepa'):
        for seed in protocol['config']['seeds']:
            fresh=ROOT/'results'/SUITE/method/f'seed_{seed}'
            prior=ROOT/'results/public_256_residual_v3'/method/f'seed_{seed}'
            if not (fresh/'receipt.json').exists():continue
            a,b=retained.read(fresh/'receipt.json'),retained.read(prior/'receipt.json')
            exact=True;maximum=0.
            for condition in retained.CONDITIONS:
                pa,pb=fresh/f'distribution_{condition}.npz',prior/f'distribution_{condition}.npz'
                retained.bind(pa);retained.bind(pb)
                with np.load(pa,allow_pickle=False) as x,np.load(pb,allow_pickle=False) as y:
                    assert x.files==y.files
                    for key in x.files:
                        exact &= np.array_equal(x[key],y[key],equal_nan=True)
                        difference=np.abs(x[key].astype(float)-y[key].astype(float))
                        if difference.size:maximum=max(maximum,float(np.nanmax(difference)))
            result['baseline_replay'].append({'method':method,'seed':seed,'same_selected_epoch':a['selected_epoch']==b['selected_epoch'],
                'bitwise_identical_distributions':bool(exact),'maximum_absolute_difference':maximum})
    result['input_sha256']=retained.bindings
    json_write(DIRECTORY/'comparison.json',result)
    lines=['# Fourier CA-JEPA: complete retained comparison','',plan['interpretation'],'',
           f"Resolved {completion['planned_runs']} declared seed slots: {completion['completed_runs']} completed, {len(completion['failed_runs'])} failed.",'',
           'MAE is movie-balanced error of the exact equal-seed mixture median. Optimization seeds are not independent biological replicates.','',
           '| Model | Completed seeds | MAE | NLL | 90% coverage | Width | Seconds |',
           '|---|---:|---:|---:|---:|---:|---:|']
    f=retained.fmt
    for method,item in study['methods'].items():
        m=item['conditions']['test_clean']
        lines.append(f"| {LABELS[method]} | {item['ensemble_members']} | {f(m['mae'])} | {f(m['nll'],4)} | {f(m['coverage90'],3)} | {f(m['interval_width'],4)} | {sum(s['seconds'] for s in item['seed_runs']):.1f} |")
    lines += ['',f"Constant-rate baseline MAE: {study['baselines']['constant_rate']['mae']:.6f}.",'',
              '| Contrast (first minus second; lower favors first) | MAE difference | Descriptive 95% movie-bootstrap interval |',
              '|---|---:|---|']
    for name,item in result['contrasts'].items():
        if 'mean_difference' in item:lines.append(f"| {name} | {item['mean_difference']:.6f} | [{item['interval'][0]:.6f}, {item['interval'][1]:.6f}] |")
    lines += ['','All declared runs, failures, selected epochs, per-seed and per-movie errors, per-horizon outcomes, eight evaluation conditions and common-completed-seed contrasts are retained in comparison.json and the suite directory.',
              '',plan['comparability'],'',
              'The current corpus has one grayscale channel. These experiments test spatial-frequency separation, not additional measured wavelengths. Fixed and learned Fourier arms use identical settings except cutoff optimization. The test set has been examined repeatedly and these intervals are descriptive, not confirmation. Five calibration movies cannot give a finite distribution-free 90% simultaneous group interval.',
              '', 'Infrastructure retention: a drive disconnect and a later confirmed host restart are separately documented. The restart lost one completed but not yet archived control seed and two active Fourier attempts. The lost control completion had an observed rounded MAE of 0.082045; its original checkpoint and distributions are unavailable. Missing slots were rerun with unchanged settings. Final ensembles use only retained, source-bound completed receipts; the lost completion is not an extra ensemble member. Earlier published releases remain unchanged.']
    (DIRECTORY/'REPORT.md').write_text('\n'.join(lines)+'\n')
    plot(study)
    print(json.dumps({'status':result['status'],'completion':completion['completed_runs'],
        'mae':{m:e['conditions']['test_clean']['mae'] for m,e in study['methods'].items()},
        'contrasts':{k:v.get('mean_difference') for k,v in result['contrasts'].items()}},indent=2))


def plot(study):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'axes.spines.top':False,'axes.spines.right':False})
    methods=list(LABELS)
    fig,axes=plt.subplots(2,1,figsize=(7.4,7.3),gridspec_kw={'height_ratios':[1,1]})
    x=np.arange(len(methods));values=np.asarray([study['methods'][m]['conditions']['test_clean']['mae'] for m in methods],dtype=float)
    axes[0].barh(x,values,color=['#526575','#7e8c98','#a99a83','#367d87','#b96643'],alpha=.9)
    for i,m in enumerate(methods):
        seed_values=[r['test_mae'] for r in study['methods'][m]['seed_runs']]
        axes[0].scatter(seed_values,i+np.linspace(-.15,.15,len(seed_values)),s=15,color='black',zorder=3)
    axes[0].axvline(study['baselines']['constant_rate']['mae'],color='#a13135',ls='--',lw=1,label='Constant rate')
    axes[0].set_yticks(x,labels=[LABELS[m] for m in methods]);axes[0].invert_yaxis()
    axes[0].set_xlabel('Movie MAE (lower is better)');axes[0].set_title('Bars: exact ensembles; dots: single seeds')
    handles,legend_labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,legend_labels,frameon=False,fontsize=9,loc='lower center')
    conditions=['test_clean','test_image_missing','test_image_absent','test_numerical_delayed','test_blur']
    a=np.array([[study['methods'][m]['conditions'][c]['mae'] for c in conditions] for m in methods],dtype=float)
    vmax=max(.1,np.nanmax(a))
    im=axes[1].imshow(a,cmap='YlOrRd',aspect='auto',vmin=0,vmax=vmax)
    for i in range(len(methods)):
        for j in range(len(conditions)):
            value=a[i,j];label=f'{value:.3f}' if np.isfinite(value) else '--'
            axes[1].text(j,i,label,ha='center',va='center',fontsize=10,color='white' if value>.65*vmax else 'black')
    axes[1].set_xticks(range(5),['Clean','Half images\nmissing','Images\nabsent','Numerical\ndelayed','Blur'],rotation=30,ha='right')
    axes[1].set_yticks(range(5),[LABELS[m] for m in methods]);axes[1].set_title('Prespecified input-corruption checks')
    fig.colorbar(im,ax=axes[1],label='Movie MAE',fraction=.04,pad=.04)
    fig.tight_layout(rect=(0,.045,1,1));fig.savefig(DIRECTORY/'comparison.pdf');fig.savefig(DIRECTORY/'comparison.png',dpi=180);plt.close(fig)


if __name__=='__main__':main()
