#!/usr/bin/env python3
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch

out=Path(__file__).resolve().parents[1]/"output/figures";out.mkdir(parents=True,exist_ok=True)
fig,ax=plt.subplots(figsize=(9,4.9));ax.set(xlim=(0,1),ylim=(0,1));ax.axis("off")
navy="#25495f";teal="#2f7275";orange="#a85c36"
def box(x,y,w,h,text,color=navy,fill="#eff4f7",size=10):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle="round,pad=0.009,rounding_size=.015",linewidth=1.2,edgecolor=color,facecolor=fill))
    ax.text(x,y,text,ha="center",va="center",fontsize=size,color=color)
def arrow(start,end,color=navy,dashed=False):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle="-|>",mutation_scale=12,linewidth=1.25,color=color,linestyle="--" if dashed else "-"))
ax.text(.31,.97,"Prediction: observed prefix only",ha="center",va="top",fontsize=12,weight="bold",color=navy)
ax.text(.82,.97,"Training only",ha="center",va="top",fontsize=12,weight="bold",color=orange)
ax.plot([.64,.64],[.08,.93],color="#b8bec2",linestyle="--",linewidth=1)
box(.17,.81,.24,.12,"Microscopy\n+ observed context")
box(.46,.81,.24,.12,"Numerical history\n+ observed context")
box(.17,.60,.24,.13,"Residual CNN / GRU\n+ latent rollout")
box(.46,.60,.24,.13,"Numerical GRU\n+ latent rollout")
box(.17,.40,.24,.11,"Visual distribution",teal,"#eef7f5")
box(.46,.40,.24,.11,"Numerical distribution",teal,"#eef7f5")
box(.315,.20,.42,.12,"Bounded gate + exact hurdle mixture\nMedian, intervals, explicit failures",teal,"#eef7f5")
for x in [.17,.46]:arrow((x,.74),(x,.674));arrow((x,.527),(x,.464));arrow((x,.335),(.315,.266),teal)
box(.82,.80,.27,.13,"Future images / outcomes\nEMA targets for images",orange,"#fbf3ee")
box(.82,.57,.27,.15,"Protected outcome loss\n+ fixed collapse terms\n+ weighted auxiliaries",orange,"#fbf3ee",9)
box(.82,.30,.27,.16,"Fit / meta group separation\nDifferentiable look-ahead\nContext loss controller",orange,"#fbf3ee",9)
arrow((.82,.726),(.82,.654),orange,True)
ax.add_patch(FancyArrowPatch((.82,.486),(.82,.389),arrowstyle="<->",mutation_scale=12,linewidth=1.25,color=orange,linestyle="--"))
ax.text(.315,.055,"No future image is a predictor input",ha="center",fontsize=9,color=navy)
ax.text(.82,.10,"Optional adapters use past labels;\nreset for each new experiment",ha="center",fontsize=8.5,color=orange)
fig.tight_layout(pad=.2);fig.savefig(out/"architecture.pdf",bbox_inches="tight");fig.savefig(out/"architecture.png",dpi=180,bbox_inches="tight")
