"""Rebuild article plots from the bundled reported aggregate CSVs.
The historical field map is a preserved PNG and cannot be regenerated without raw arrays.
"""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
out=root/'figures'
data=root/'data'
b=pd.read_csv(data/'temperature_benchmarks.csv')
h3=pd.read_csv(data/'experiment03_poseidon_history.csv')
h4=pd.read_csv(data/'experiment04_reported_training_history.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5,'axes.labelsize':9.5,
    'axes.titlesize':10,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#555555','xtick.color':'#333333','ytick.color':'#333333',
    'pdf.fonttype':42, 'axes.grid':True,'grid.color':'#dddddd','grid.linewidth':.6,
    'axes.axisbelow':True,'figure.dpi':150})
navy='#315a80'; teal='#1b8074'; orange='#c46c28'; grey='#8995a3'; dark='#17263c'
def save(fig,name):
    for ext in ['png','pdf']:
        fig.savefig(out/(name+'.'+ext),dpi=300,bbox_inches='tight',pad_inches=.08,facecolor='white')
    plt.close(fig)
def get(exp,model,split):
    return b[(b.experiment==exp)&(b.model==model)&(b.split==split)].iloc[0]
# Fig 2: learning dynamics, visual comparison only, not a shared validation distribution
fig,ax=plt.subplots(1,2,figsize=(8.6,3.0),layout='constrained')
for i,(a,h,sel,title) in enumerate(zip(ax,[h3,h4],[9,7],['(a) Experiment 03 | 186 events','(b) Experiment 04 | 5,000 events'])):
    a.plot(h.epoch,h.train_loss,'o-',ms=3,lw=1.4,color=navy,label='Training')
    a.plot(h.epoch,h.val_loss,'s-',ms=3,lw=1.4,color=orange,label='Validation')
    a.axvline(sel,color=dark,ls='--',lw=1,label='Selected epoch')
    a.set(title=title,xlabel='Epoch',ylabel='Composite loss')
    a.set_xticks([1,5,9,15,20,25,30] if i==0 else list(range(1,9)))
    a.legend(loc='upper right',frameon=False,fontsize=8)
save(fig,'fig02_learning_curves')
# Fig 3: learning diagnostics
fig,ax=plt.subplots(1,3,figsize=(9.3,2.85),layout='constrained')
ax[0].plot(h4.epoch,h4.val_temperature_rmse_MeV,'o-',color=navy,lw=1.7)
ax[0].set(title='(a) Temperature error',ylabel='Validation RMSE (MeV)')
ax[1].plot(h4.epoch,h4.val_mask_iou,'s-',color=teal,lw=1.7)
ax[1].set(title='(b) Recorded support',ylabel='Validation mask IoU')
ax[2].plot(h4.epoch,h4.lr_backbone,'o-',color=navy,label='Backbone')
ax[2].plot(h4.epoch,h4.lr_interface,'s-',color=orange,label='Interface / norm.')
ax[2].set(title='(c) Learning rates',ylabel='Learning rate',yscale='log')
ax[2].legend(frameon=False,fontsize=7.5,loc='lower left')
for a in ax:
    a.axvline(7,color=dark,ls='--',lw=1)
    a.set(xlabel='Epoch',xticks=range(1,9))
save(fig,'fig03_validation_diagnostics')
# Fig 4: 30-event benchmark grouped by experiment
spec=[(2,'FNO','E02 FNO',grey),(2,'Poseidon-T','E02 Poseidon',navy),
      (3,'FNO','E03 FNO',grey),(3,'Poseidon-T','E03 Poseidon',navy),(4,'Poseidon-T','E04 Poseidon',teal)]
rows=[get(e,m,'development_30') for e,m,_,_ in spec]
fig,ax=plt.subplots(1,3,figsize=(9.0,3.0),layout='constrained',sharey=True)
for i,(a,key,title) in enumerate(zip(ax,['temperature_rmse_MeV','temperature_mae_MeV','mask_iou'],
                           ['(a) RMSE (MeV) ↓','(b) MAE (MeV) ↓','(c) Mask IoU ↑'])):
    v=[float(r[key]) for r in rows]
    a.barh(range(5),v,color=[x[3] for x in spec],height=.62)
    for j,z in enumerate(v):
        a.text(z+max(v)*.025,j,f'{z:.3f}',va='center',fontsize=8)
    a.set(title=title,xlim=(0,max(v)*1.24))
    a.grid(axis='y',visible=False)
    a.set_yticks(range(5),[x[2] for x in spec])
ax[0].invert_yaxis()
save(fig,'fig04_development_benchmark')
# Fig 5: two preserved sets
fig,ax=plt.subplots(figsize=(7.7,3.0),layout='constrained')
labels=['E03 FNO\n186 events','E03 Poseidon-T\n186 events','E04 Poseidon-T\n5,000 events']
for i,(split,label,c) in enumerate([('development_30','Development (n=30)',navy),('development_reserved_10','Reserved development (n=10)',teal)]):
    v=[get(e,m,split).temperature_rmse_MeV for e,m in [(3,'FNO'),(3,'Poseidon-T'),(4,'Poseidon-T')]]
    x=np.arange(3)+(i-.5)*.32
    ax.bar(x,v,width=.30,color=c,label=label)
    for xx,zz in zip(x,v):ax.text(xx,zz+.055,f'{zz:.3f}',ha='center',fontsize=9)
ax.set(xticks=range(3),xticklabels=labels,ylabel='Mean event-wise RMSE (MeV)',ylim=(0,4.25))
ax.legend(frameon=False,ncol=2,loc='upper center')
save(fig,'fig05_two_development_sets')

# Transfer-learning workflow schematic; not an empirical data figure.
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(10.3, 2.58))
ax.set_xlim(0, 10.3); ax.set_ylim(0, 2.58); ax.axis('off')
fig.subplots_adjust(left=.01,right=.99,bottom=.01,top=.99)
stages=[
    (.08,'SOURCE DOMAIN','Poseidon-T checkpoint','Pretrained on PDE tasks\nGeneric spatial representations','#e7eff6',navy),
    (2.70,'DOMAIN ADAPTATION','4 → 7 channels','Compatible tensors reused\n4 mismatched tensors reinitialized','#f0f4f5',dark),
    (5.32,'TARGET DOMAIN','Full fine-tuning','5,000 MUSIC events\nAll 20.78M parameters updated','#e5f3f0',teal),
    (7.94,'ASSESSMENT','Nuclear hydro prediction','0.4 → 0.8 fm/c\nPreserved development sets','#f0f4f5',dark)]
for x,tag,label,details,fill,edge in stages:
    ax.add_patch(FancyBboxPatch((x,.42),2.26,1.72,boxstyle='round,pad=.06,rounding_size=.08',linewidth=1.2,edgecolor=edge,facecolor=fill))
    ax.text(x+.13,1.92,tag,fontsize=8.5,weight='bold',color=edge,va='top')
    ax.text(x+.13,1.57,label,fontsize=10.3,weight='bold',color=dark,va='top')
    ax.text(x+.13,1.19,details,fontsize=8.25,linespacing=1.48,color=dark,va='top')
for i in range(3):
    x0=stages[i][0]+2.32; x1=stages[i+1][0]-.07
    ax.add_patch(FancyArrowPatch((x0,1.28),(x1,1.28),arrowstyle='-|>',mutation_scale=10,lw=1.15,color=dark))
ax.text(.08,.12,'Schematic of the implemented transfer-learning workflow; no pretrained-vs-random causal comparison is implied.',fontsize=9.4,color='#4f5965',va='bottom')
save(fig,'fig00_transfer_learning_workflow')
