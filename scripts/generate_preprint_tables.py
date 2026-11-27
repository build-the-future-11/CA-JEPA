#!/usr/bin/env python3
"""Generate manuscript numbers and figures exclusively from audited predictions."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def esc(s):
    return str(s).replace('_',r'\_').replace('&',r'\&').replace('%',r'\%')


def table(headers, rows, widths=None):
    spec=widths or ('l'+'r'*(len(headers)-1))
    return '\\begin{tabular}{'+spec+'}\n\\toprule\n'+' & '.join(headers)+r' \\'+ '\n\\midrule\n'+ '\n'.join(' & '.join(map(str,row))+r' \\' for row in rows)+'\n\\bottomrule\n\\end{tabular}\n'


def main():
    root=Path(__file__).resolve().parents[1]
    target=root/'manuscript/preprint_20261126/generated'
    target.mkdir(parents=True,exist_ok=True)
    evidence=json.loads((root/'results/preprint_completion_20261126/evidence_audit.json').read_text())
    studies=evidence['studies']
    series=json.loads((root/'results/series_sensitivity_20261126/summary.json').read_text())
    labels={'kernel':'Kernel','motion':'Motion MLP','pixel':'Spatial CNN'}
    rows=[['Retained numerical mixture','--',f"{studies['kernel']['historical']['movie_mae']['retained_numerical_mixture']:.6f}"]]
    for family in labels:
        s=studies[family]['historical']['movie_mae']
        rows.extend([[labels[family],role,f"{s[role+'_clean']:.6f}"] for role in ['numerical','image']])
    (target/'historical.tex').write_text(table(['Model','Input arm','Movie MAE'],rows,'llr'))
    rows=[]
    for family in labels:
        s=studies[family]['nested']; c=s['image_minus_numerical']
        rows.append([labels[family],f"{s['movie_mae']['numerical_clean']:.6f}",f"{s['movie_mae']['image_clean']:.6f}",
                     f"{c['delta']:+.6f}",f"[{c['interval95'][0]:.6f}, {c['interval95'][1]:.6f}]",f"{c['harmed']}/28"])
    (target/'nested.tex').write_text(table(['Model','Numerical','Image',r'$\Delta$', 'Descriptive 95\%','Harmed'],rows))
    rows=[]
    for family in labels:
        s=studies[family]['nested']['movie_mae']
        rows.append([labels[family]]+[f"{s[m]:.6f}" for m in ['image_clean','image_image_mean','image_image_shuffled','image_first_frame_repeated']])
    (target/'interventions.tex').write_text(table(['Model','Clean','Mean / zero','Shuffled','Static'],rows))
    rows=[]
    for name in ['DKWH7','SN29','SN77']:
        n=series['per_series']['numerical_clean'][name]; im=series['per_series']['image_clean'][name]
        rows.append([name,f'{n:.6f}',f'{im:.6f}',f'{im-n:+.6f}'])
    rows.extend([[label]+[f"{series[key][m]:.6f}" for m in ['numerical_clean','image_clean']]+[f"{series[key]['image_clean']-series[key]['numerical_clean']:+.6f}"]
                 for label,key in [('Equal movie','movie_mae'),('Equal series','equal_series_mae')]])
    (target/'series.tex').write_text(table(['Held-out series / weighting','Numerical','Image',r'$\Delta$'],rows))
    rows=[]
    for family in labels:
        for horizon,st in studies[family]['nested']['strata']['target_time'].items():
            rows.append([labels[family],str(int(float(horizon))),st['movies'],f"{st['mae']['numerical_clean']:.6f}",f"{st['mae']['image_clean']:.6f}"])
    (target/'horizons.tex').write_text(table(['Model','Target index','Movies','Numerical','Image'],rows))
    rows=[]
    cond={'MDCK_cell-line_Control':'MDCK control','MDCK_cell-line_+HGF/SF':'MDCK HGF/SF',
          'DA3_cell-line_Control':'DA3 control','DA3_cell-line_+HGF/SF':'DA3 HGF/SF',
          'DA3_cell-line_PHA':'DA3 PHA','DA3_cell-line_PHA+HGF/SF':'DA3 PHA + HGF/SF'}
    for condition in sorted(cond):
        sts=[studies[f]['nested']['strata']['condition'][condition] for f in labels]
        rows.append([cond[condition],sts[0]['movies']]+[f"{s['mae']['image_clean']-s['mae']['numerical_clean']:+.5f}" for s in sts])
    (target/'conditions.tex').write_text(table(['Condition','Movies','Kernel $\Delta$','Motion $\Delta$','CNN $\Delta$'],rows))
    rows=[]
    for family in labels:
        d=studies[family]['nested']['image_minus_numerical']['leave_one_movie_out_range']
        rows.append([labels[family],f'{d[0]:+.6f}',f'{d[1]:+.6f}'])
    (target/'leave_one_out.tex').write_text(table(['Model','Minimum $\Delta$','Maximum $\Delta$'],rows))
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,2,figsize=(7.0,3.3),gridspec_kw={'width_ratios':[1.35,1]})
    for i,family in enumerate(labels):
        c=studies[family]['nested']['image_minus_numerical']
        points=list(c['per_movie'].values())
        jitter=np.linspace(-.13,.13,len(points))
        axes[0].scatter(points,i+jitter,s=12,color='#6b8fad',alpha=.65)
        lo,hi=c['interval95']
        axes[0].errorbar(c['delta'],i,xerr=[[c['delta']-lo],[hi-c['delta']]],fmt='D',color='#162f46',capsize=3)
    axes[0].set_yticks(range(3),labels.values()); axes[0].invert_yaxis()
    axes[0].axvline(0,color='#777777',lw=.8,ls='--')
    axes[0].set_xlabel('Image MAE minus numerical MAE'); axes[0].set_title('Acquisition-grouped evaluation')
    ds=[series['per_series']['image_clean'][s]-series['per_series']['numerical_clean'][s] for s in ['DKWH7','SN29','SN77']]
    axes[1].barh(['DKWH7','SN29','SN77'],ds,color=['#ad715c','#527e9d','#527e9d'])
    axes[1].invert_yaxis(); axes[1].axvline(0,color='#777777',lw=.8,ls='--')
    axes[1].set_xlabel('Image MAE minus numerical MAE'); axes[1].set_title('Filename-series kernel sensitivity')
    axes[1].ticklabel_format(axis='x',style='plain',useOffset=False)
    fig.tight_layout(w_pad=1.5)
    fig.savefig(target/'contrasts.pdf',bbox_inches='tight'); fig.savefig(target/'contrasts.png',dpi=180,bbox_inches='tight'); plt.close(fig)
    (target/'provenance.json').write_text(json.dumps({'evidence_sources':evidence['sources'],'scope':'Generated results; no manual score transcription'},indent=2)+'\n')
    print('Generated 7 evidence tables and contrast figure')


if __name__=='__main__':
    main()
