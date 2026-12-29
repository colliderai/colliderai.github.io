"""Build the manuscript PDF and static paper page from the same text.
Run from any directory after replot.py. Requires reportlab and Pillow.
"""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image
import csv, re, html
root=Path(__file__).resolve().parents[1]
pdf=root/'paper.pdf'
fontdir=Path('/usr/share/fonts/truetype/dejavu')
for name,file in [('DSerif','DejaVuSerif.ttf'),('DSerifB','DejaVuSerif-Bold.ttf'),('DSerifI','DejaVuSerif-Italic.ttf'),('DSans','DejaVuSans.ttf'),('DSansB','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fontdir/file)))
pdfmetrics.registerFontFamily('DSerif',normal='DSerif',bold='DSerifB',italic='DSerifI',boldItalic='DSerifB')
pdfmetrics.registerFontFamily('DSans',normal='DSans',bold='DSansB',italic='DSans',boldItalic='DSansB')
W,H=612,792; M=45; G=19; CW=(W-2*M-G)/2
ink=colors.HexColor('#172231'); muted=colors.HexColor('#4f5965')
accent=colors.HexColor('#176c66'); line=colors.HexColor('#c6cdd3')
body=ParagraphStyle('body',fontName='DSerif',fontSize=9.5,leading=12.4,textColor=ink,spaceAfter=6.3)
small=ParagraphStyle('small',parent=body,fontSize=8.4,leading=10.8,textColor=muted)
caption=ParagraphStyle('caption',parent=body,fontSize=8.3,leading=10.5,textColor=muted)
head=ParagraphStyle('head',fontName='DSerifB',fontSize=11.1,leading=14,textColor=ink)
sub=ParagraphStyle('sub',fontName='DSerifB',fontSize=9.6,leading=12.3,textColor=ink)
abstract=ParagraphStyle('abstract',parent=body,fontSize=9.5,leading=12.6)
title=ParagraphStyle('title',fontName='DSerifB',fontSize=19.0,leading=24,textColor=ink,alignment=1)
by=ParagraphStyle('by',fontName='DSerif',fontSize=10.1,leading=13.5,textColor=muted,alignment=1)
c=canvas.Canvas(str(pdf),pagesize=(W,H),pageCompression=1)
c.setTitle('Transfer Learning of Poseidon-T for Relativistic Nuclear Hydrodynamics')
c.setAuthor('ColliderAI Research Project')
c.setSubject('Cross-domain scientific foundation-model fine-tuning for simulated Ne-Ne collisions; Experiment 04')
web=[]; md=[]; page_num=0; MIN=43
TITLE='Transfer Learning of Poseidon-T for Relativistic Nuclear Hydrodynamics'
PLAIN_TITLE=TITLE
SUBTITLE='From classical PDE pretraining to quark-gluon plasma evolution in ²⁰Ne+²⁰Ne collisions'
ABSTRACT='Scientific foundation models pretrained on generic partial differential equation (PDE) tasks offer a promising route to cross-domain adaptation in nuclear physics. We investigate transfer learning of Poseidon-T to relativistic hydrodynamic evolution of the quark-gluon plasma in simulated <super>20</super>Ne+<super>20</super>Ne collisions at √s<sub>NN</sub> = 5.36 TeV. The pretrained four-channel model is adapted to six MUSIC physical fields and a recorded-support mask; compatible checkpoint tensors account for approximately 99.94% of its adapted 20.78 million parameter scalars. All parameters are fine-tuned to predict the later snapshot at τ = 0.8 fm/c from τ = 0.4 fm/c. After feasibility, baseline comparison and optimization studies, Experiment 04 expands training from 186 to 5,000 simulation events. On the preserved 30-event development set, the epoch-seven checkpoint achieves mean temperature RMSE of 2.801 MeV, improving by 19.07% over the earlier Poseidon-T and by 6.32% over the historical 186-event FNO benchmark. Support IoU rises from 0.638 to 0.726 relative to earlier Poseidon-T. The findings establish a preliminary cross-domain adaptation milestone, not a causal estimate of pretraining benefit. Independent holdout testing, randomly initialized controls, matched-budget benchmarks and physical-consistency validation are required.'
def clean(s): return re.sub(r'</?[^>]+>','',s)
def htmlify(s): return s.replace('<super>','<sup>').replace('</super>','</sup>').replace('<font color="#176c66">','<span class="accent">').replace('</font>','</span>')
def drawp(text,x,y,width,sty=body,after=6.3):
    p=Paragraph(text,sty); _,h=p.wrap(width,1000)
    if y-h<MIN: raise RuntimeError(f'Page {page_num} overflow: {y-h:.1f} {clean(text)[:100]}')
    p.drawOn(c,x,y-h); return y-h-after
def add(t,x,y,w=CW,sty=body,after=6.3,kind='p'):
    web.append(f'<{kind}>{htmlify(t)}</{kind}>')
    md.append(('#'*int(kind[1])+' ' if kind in ('h2','h3','h4') else '')+htmlify(t).replace('<link href=', '<a href=').replace('</link>', '</a>')+'\n')
    return drawp(t,x,y,w,sty,after)
def H2(t,x,y,w=CW): return add(t,x,y,w,head,7,'h2')
def H3(t,x,y,w=CW): return add(t,x,y,w,sub,5,'h3')
def p(t,x,y,w=CW): return add(t,x,y,w)
def ps(t,x,y,w=CW): return add(t,x,y,w,small,7)
def start():
    global page_num
    page_num+=1
    if page_num>1:
        c.setFillColor(muted); c.setFont('DSans',7.5)
        c.drawString(M,H-27,'COLLIDERAI  /  PRELIMINARY RESEARCH MANUSCRIPT')
        c.drawRightString(W-M,H-27,'29 DEC 2026')
        c.setStrokeColor(line); c.setLineWidth(.5); c.line(M,H-34,W-M,H-34)
    return H-47
def end():
    c.setStrokeColor(line); c.setLineWidth(.5); c.line(M,33,W-M,33)
    c.setFillColor(muted); c.setFont('DSans',7.3)
    c.drawString(M,20,'Experiment 04  |  Not peer reviewed')
    c.drawRightString(W-M,20,str(page_num))
    c.showPage()
def tbl(headers,rows,widths,x,y,number,description):
    global web,md
    y=drawp(f'<b>TABLE {number}.</b> {description}',x,y,sum(widths),caption,4.5)
    st=ParagraphStyle('cell',fontName='DSans',fontSize=7.7,leading=10,textColor=ink)
    sth=ParagraphStyle('cellh',parent=st,fontName='DSansB',textColor=colors.white)
    a=[[Paragraph(str(v),sth) for v in headers]]+[[Paragraph(str(v),st) for v in row] for row in rows]
    t=Table(a,colWidths=widths,repeatRows=1,hAlign='LEFT')
    cmds=[('BACKGROUND',(0,0),(-1,0),colors.HexColor('#344b5b')),('VALIGN',(0,0),(-1,-1),'TOP'),
    ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
    ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
    ('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#344b5b')),('LINEBELOW',(0,-1),(-1,-1),.6,line)]
    for i in range(1,len(a)):
        if i%2==0:cmds.append(('BACKGROUND',(0,i),(-1,i),colors.HexColor('#f0f4f5')))
    t.setStyle(TableStyle(cmds));_,h=t.wrap(sum(widths),1000)
    if y-h<MIN:raise RuntimeError(f'table {number} overflow on page {page_num}, {y-h}')
    t.drawOn(c,x,y-h)
    web.append(f'<div class="tablewrap"><table><caption><b>Table {number}.</b> {description}</caption><thead><tr>'+''.join(f'<th>{htmlify(str(v))}</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{htmlify(str(v))}</td>' for v in r)+'</tr>' for r in rows)+'</tbody></table></div>')
    md.append(f'**Table {number}.** {clean(description)}\n\n|'+'|'.join(map(clean,map(str,headers)))+'|\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+ '|'.join(map(clean,map(str,r)))+'|' for r in rows)+'\n')
    return y-h-11
def fig(name,number,desc,x,y,width,maxh=None):
    path=root/'figures'/name
    im=Image.open(path); iw,ih=im.size
    h=width*ih/iw
    if maxh is not None and h>maxh: h=maxh; width=h*iw/ih
    if y-h<MIN: raise RuntimeError(f'figure {number} overflow')
    c.drawImage(str(path),x+(W-2*M-width)/2 if x==M else x,y-h,width,h,mask='auto')
    y=drawp(f'<b>FIG. {number}.</b> {desc}',x,y-h-5,W-2*M if x==M else width,caption,10)
    web.append(f'<figure><a href="figures/{name}"><img src="figures/{name}" alt="{html.escape(clean(desc),quote=True)}" loading="lazy"></a><figcaption><b>Fig. {number}.</b> {desc}</figcaption></figure>')
    md.append(f'![Figure {number}](../figures/{name})\n\n**Fig. {number}.** {clean(desc)}\n')
    return y
def eq(t,x,y,w=CW):
    sty=ParagraphStyle('eq',parent=body,fontSize=9.1,leading=13,alignment=1)
    return add(t,x,y,w,sty,6.3,'p')

# PAGE 1
y=start(); web.append(f'<header class="paperhead"><h1>{htmlify(TITLE)}</h1><p class="subtitle">{SUBTITLE}</p><p class="byline">ColliderAI Research Project · 29 December 2026</p><p class="status">Preliminary research manuscript · Not peer reviewed</p></header>')
md += [f'# {PLAIN_TITLE}\n',f'## {SUBTITLE}\n','ColliderAI Research Project — 29 December 2026\n','Preliminary research manuscript; not peer reviewed.\n']
y=drawp(TITLE,M,y-6,W-2*M,title,5); y=drawp(SUBTITLE,M,y,W-2*M,by,7)
y=drawp('ColliderAI Research Project<br/>29 December 2026  |  Preliminary manuscript',M,y,W-2*M,by,15)
web.append('<section class="abstract"><h2>Abstract</h2><p>'+htmlify(ABSTRACT)+'</p></section>')
md.append('## Abstract\n'+htmlify(ABSTRACT)+'\n')
y=drawp('<b>Abstract.</b> '+ABSTRACT,M+20,y,W-2*M-40,abstract,8)
keywords='Keywords: Poseidon-T; scientific foundation models; transfer learning; nuclear hydrodynamics; quark-gluon plasma; heavy-ion collisions; MUSIC.'
y=drawp(keywords,M+20,y,W-2*M-40,small,12)
web.append('<p class="keywords">'+keywords+'</p>');md.append(keywords+'\n')
top=y
y=H2('I. INTRODUCTION',M,y)
y=p('Relativistic hydrodynamics provides a numerical description of the expanding matter produced in high-energy nucleus-nucleus collisions. The early hot medium, often described as a quark-gluon plasma (QGP), converts spatial pressure gradients into collective motion. Simulations of many fluctuating collision geometries are therefore valuable in studies of nuclear matter and its transport properties.',M,y)
y=p('A standard description evolves the energy-momentum tensor according to conservation, ∇<sub>μ</sub>T<super>μν</super> = 0, together with constitutive relations and an equation of state. In Milne coordinates the natural time variable is proper time τ = √(t<super>2</super> − z<super>2</super>) (c = 1). MUSIC is the numerical hydrodynamic reference used here [1].',M,y)
y=p('The central question is whether a scientific foundation model, trained on generic PDE systems, can be adapted to nuclear matter. Poseidon [3] provides a pretrained model whose learned representations can be reused and specialized. Nuclear hydrodynamics presents a distinct target domain; successful adaptation cannot be assumed from performance on classical fluid systems.',M,y)
x=M+CW+G; y=H3('A. Transfer-learning research question',x,top)
y=p('We ask whether Poseidon-T can be adapted from its original PDE pretraining domain to predict early-time relativistic nuclear fluid evolution, and whether enlarging the target-domain event pool improves the adapted model. The input is an already evolved MUSIC snapshot, not a raw collision configuration; the target is a later map of the same event.',x,y)
y=p('Our contribution is a documented cross-domain transfer workflow: adapt the model to nuclear field channels, reuse compatible weights, fully fine-tune using a nuclear simulation dataset, then assess performance over a fixed development protocol. The successive experiments isolate practical challenges of adaptation, limited target-domain data and optimization.',x,y)
y=p('FNO [2] serves as a local comparison baseline, motivated by the heavy-ion study of Stewart and Putschke [4]. That work investigates Au+Au, longer evolution and downstream observables; it is not reproduced here. Our primary subject is transfer learning of Poseidon-T, with a distinct Ne+Ne dataset and prediction task.',x,y)
end()

# PAGE 2
y=start(); top=y
y=H2('II. NUCLEAR HYDRODYNAMICS DATA AND TASK',M,y)
y=H3('A. Simulation dataset',M,y)
y=p('The public event-level dataset [5] is generated using IP-Glasma + JIMWLK + MUSIC + UrQMD for <super>20</super>Ne+<super>20</super>Ne at √s<sub>NN</sub> = 5.36 TeV. Each hydro_results_&lt;event_id&gt; directory contains the binary evolution_all_xyeta.dat record. The initial benchmark uses the peripheral centrality archive C90-100.tar.gz; the expanded pool proceeds through centrality archives in predetermined order from peripheral toward more central bins.',M,y)
y=p('One event supplies one supervised pair: the recorded map at τ<sub>0</sub>=0.4 fm/c and the same event at τ<sub>1</sub>=0.8 fm/c. This is event-wise learning, not training on a chronological sequence of event identifiers. Events lacking either required snapshot are excluded.',M,y)
y=p('The preprocessing reconstructs recorded cells on the source grid and takes a fixed 128 × 128 central crop. The initial peripheral sample has a 150 × 150 grid with 0.2 fm transverse spacing. The seven channels are energy density, pressure, temperature, stored x and y transverse-flow components, stored longitudinal-flow component and a binary recorded-cell mask.',M,y)
y=H3('B. Splitting and normalization',M,y)
y=p('We partition at event level. For the original 256 events the split is 186 training, 30 validation, 30 development evaluation and 10 reserved development evaluation. The latter two remain fixed in later stages. They are previously inspected development subsets, not untouched independent tests.',M,y)
y=p('Channel means and standard deviations are computed only from active cells in both training snapshots. Normalized inactive cells are set to zero; the binary mask remains unchanged. The mask encodes recorded support rather than a proof of physical vacuum outside it. No held-out event enters normalization.',M,y)
y=p('In Experiment 04 sparse coordinates and float32 field values are cached in SQLite, compressed and reconstructed densely on demand. A historical dataset fingerprint is checked before split expansion.',M,y)
x=M+CW+G
y=H3('C. Target-domain prediction task',x,top)
y=p('For event e, let X<sub>e</sub>, Y<sub>e</sub> ∈ ℝ<super>7×128×128</super> be the input and target. The learned mapping is',x,y)
y=eq('Ŷ<sub>e</sub> = G<sub>θ</sub>(X<sub>e</sub>), &nbsp; Δτ = 0.4 fm/c. &nbsp; (1)',x,y)
y=p('Poseidon-T [3] is a pretrained scientific foundation model for PDE-governed systems. We convert its original four-channel interface to the seven nuclear hydrodynamic channels. This adapts the model to the target variable space while preserving compatible pretrained parameters. Section III describes the transfer and fine-tuning procedure.',x,y)
y=p('The local FNO provides an accuracy reference for context rather than the primary research objective. Its configuration is 4,201,351 real scalars, width 32, 16 modes, four spectral layers and padding 8. Persistence copies the input fields. MUSIC is the numerical reference solution.',x,y)
y=H3('D. Training objective and metrics',x,y)
y=p('Training uses masked MSE over normalized physical fields on target support and weighted binary cross-entropy for predicted support logits:',x,y)
y=eq('L = MSE<sub>mask</sub> + 0.2 BCE<sub>w</sub>. &nbsp; (2)',x,y)
y=p('The positive-class weight is clip((1−f)/f, 1, 1000), where f is training target-mask occupancy. This addresses sparsity. No explicit energy-momentum conservation or equation-of-state residual is included.',x,y)
y=p('For each event, predicted temperature is de-normalized and converted from GeV to MeV. The RMSE is evaluated over the set S<sub>e</sub> of reference recorded cells regardless of predicted support:',x,y)
y=eq('RMSE<sub>e</sub> = √[Σ<sub>i∈Sₑ</sub>(T̂<sub>i</sub>−T<sub>i</sub>)<super>2</super> / |S<sub>e</sub>|]. &nbsp; (3)',x,y)
y=p('MAE uses the mean absolute error over S<sub>e</sub>. The reported values are arithmetic means of event-wise metrics, not pooled pixel RMSE. Mask IoU = |Ŝ ∩ S| / |Ŝ ∪ S|, using a logit threshold of zero for Ŝ. Background cells cannot dilute temperature error.',x,y)
end()

# PAGE 3 — TRANSFER PROTOCOL
y=start()
y=H2('III. CROSS-DOMAIN TRANSFER OF POSEIDON-T',M,y,W-2*M)
y=fig('fig00_transfer_learning_workflow.png',1,'Conceptual workflow of the implemented transfer protocol. Compatible parameters are initialized from the pretrained Poseidon-T checkpoint; the adapted seven-channel model is fully fine-tuned using MUSIC event pairs. This is a schematic, not a measurement of transfer benefit.',M,y,W-2*M,maxh=148)
top=y
y=H3('A. From source physics to target physics',M,y)
y=p('Transfer learning reuses parameters learned on a source task to initialize a model for a new target task. Here the source is Poseidon-T, pretrained on generic PDE systems including classical fluid-dynamics tasks [3]. The target is rapid, relativistic evolution of nuclear matter, described by a different physical regime, field definitions and simulation distribution.',M,y)
y=p('The motivation is that representations of spatial structure, gradients and coupled field evolution may be useful across PDE-governed systems. This is a research hypothesis rather than proof of shared physical laws: a pretrained classical model does not automatically enforce the relativistic energy-momentum tensor, nuclear equation of state or viscous dynamics.',M,y)
y=H3('B. Interface adaptation and weight transfer',M,y)
y=p('The source interface takes four channels; the target requires energy density, pressure, temperature, three stored flow components and a recorded-cell mask. Only matching parameter tensors can be initialized directly from the original checkpoint. Four mismatched interface tensors are newly initialized; the adapted model contains 20,779,880 trainable parameter scalars, of which approximately 99.94% are shape-compatible with the pretrained checkpoint.',M,y)
y=p('All compatible pretrained parameters provide initialization, not frozen features. The newly initialized interface learns target-domain field semantics; the rest of the model is also updated. We use full fine-tuning rather than LoRA or an adapter-only strategy.',M,y)
x=M+CW+G
yr=H3('C. Full fine-tuning on nuclear simulations',x,top)
yr=p('The supervised target samples are pairs of MUSIC fields at two proper times from the same event. Given initial transferred weights θ<sub>0</sub>, the optimization updates all model weights using the masked prediction objective in Eq. (2). The aim is to minimize empirical target-domain loss while retaining useful information encoded in the source initialization.',x,yr)
yr=p('The adapted interfaces and normalization parameters require flexibility to accommodate new channel meanings and ranges, while lower backbone updates can limit abrupt modification of pretrained features. The optimized recipe therefore assigns the backbone 5 × 10<super>−5</super> and the interface/normalization groups 5 × 10<super>−4</super>, a tenfold difference at initialization, followed by cosine decay.',x,yr)
yr=H3('D. What constitutes evidence of transfer?',x,yr)
yr=p('Successful optimization of a transferred checkpoint shows that the model can be adapted to this target mapping. Improved RMSE with a larger target-domain pool documents progress in the adapted model, but does not identify how much benefit comes specifically from pretraining rather than architecture, data, or optimization.',x,yr)
yr=p('A controlled causal test must train randomly initialized Poseidon-T and pretrained Poseidon-T on identical event splits, optimization budgets and multiple seeds. Comparing against FNO alone cannot isolate the value of source-domain knowledge. The present work establishes feasibility and motivates that next test.',x,yr)
end()

# PAGE 4
y=start()
y=H2('IV. TRANSFER-LEARNING EXPERIMENTS',M,y,W-2*M)
y=tbl(['Stage','Training events','Epochs','Purpose'],[
['01: pilot','44','3','Adaptation and technical feasibility'],
['01: expansion','186','10','Illustrative validation event'],
['02: comparison','186','10','Matched-data FNO benchmark'],
['03: optimization','186','30','Differential fine-tuning rates'],
['<b>04: scaling</b>','<b>5,000</b>','<b>8/10</b>','Expand learning pool; preserve evaluation events']],
[112,89,60,261],M,y,'I','Sequence of model-development experiments. Epoch count is completed training; Experiment 04 was interrupted during epoch nine.')
top=y
y=H3('A. Initial transfer feasibility',M,y)
y=p('The 64-event pilot (44/10/10 training/validation/test) ran for three epochs on a Colab Tesla T4, batch size one with learning rate 3 × 10<super>−4</super>. Validation composite loss fell from 1.2170 to 0.2268. An expanded pilot used 186 training events and ten epochs; in the illustrative validation event hydro_results_144, temperature RMSE decreased from 6.620 to 4.101 MeV (38.05%) and IoU increased from 0.5114 to 0.7143. These are single-event results, not population estimates.',M,y)
y=H3('B. Controlled FNO comparison',M,y)
y=p('In Experiment 02 both models trained on 186 events for ten epochs using AdamW at 3 × 10<super>−4</super>. FNO obtained 3.217 MeV versus 3.528 MeV for Poseidon-T on the 30-event subset; persistence was 25.374 MeV. The reported paired mean RMSE difference (Poseidon minus FNO) was +0.311 MeV, with a bootstrap 95% interval [0.048, 0.649].',M,y)
x=M+CW+G
yr=H3('C. Optimized fine-tuning',x,top)
yr=p('In Experiment 03 the 186-event split remained fixed and both models trained for 30 epochs. Poseidon-T used lower backbone and higher adaptation rates, cosine scheduling and gradient clipping. FNO retained the constant 3 × 10<super>−4</super> rate. Best validation checkpoints were FNO epoch 26 and Poseidon-T epoch 9.',x,yr)
yr=p('FNO improved to 2.990 MeV while Poseidon-T reached 3.461 MeV. The reported paired difference of +0.471 MeV (95% bootstrap interval [0.277, 0.723]) favored FNO. Continued decrease of training loss while validation loss increased after epoch nine was consistent with overfitting on the small training pool.',x,yr)
yr=p('Figure 2 shows an archived spatial prediction from this stage. It demonstrates the type of grid-level comparison required for later experiments, but is not evidence of a new Experiment 04 field prediction.',x,yr)
y=min(y,yr)-4
y=fig('fig01_historical_fields.png',2,'Archived Experiment 03 map for development event hydro_results_1874. From left: MUSIC temperature at 0.4 and 0.8 fm/c, FNO and Poseidon-T predictions at 0.8 fm/c, and absolute errors on recorded reference cells. The preserved image is historical, not a simulated or newly inferred Experiment 04 map.',M,y,W-2*M)
end()

# PAGE 4
y=start()
y=H2('V. EXPERIMENT 04: LARGE-SCALE FINE-TUNING',M,y,W-2*M)
top=y
y=H3('A. Expanded training allocation',M,y)
y=p('The hypothesis is that fine-tuning the transferred Poseidon-T on a broader nuclear hydrodynamics event pool can improve its adaptation to the target domain. The training pool retains the historical 186 events and reaches 5,000 eligible events (26.88×). All 70 historical validation/evaluation events are excluded from training. New disjoint validation and holdout allocations are reserved deterministically per centrality bin, approximately 2% each relative to the new training allocation.',M,y)
y=p('Validation used the historical validation events plus the new validation events. The exact realized bin counts, new split sizes and event hashes are not available in the supplied aggregate evidence. They must be recovered from the runtime manifests before an independent holdout analysis.',M,y)
x=M+CW+G
yr=H3('B. Optimization and checkpoint selection',x,top)
yr=p('The adapted pretrained model was fully fine-tuned using AdamW, FP32 and batch size one, with a backbone rate of 5 × 10<super>−5</super> and interface/normalization rates of 5 × 10<super>−4</super>. Cosine decay had a minimum multiplier of 0.05; gradient norm was clipped at 1.0. Weight decay was 0.01, seed 42 and the planned horizon ten epochs.',x,yr)
yr=p('The Colab GPU session disconnected during epoch nine. Eight epochs completed (40,000 training-event presentations). The best checkpoint was epoch seven (35,000 presentations) at composite validation loss 0.136593. Epoch eight loss was 0.136606, and its temperature RMSE was slightly lower. Early stopping did not terminate the run.',x,yr)
y=min(y,yr)-2
y=fig('fig02_learning_curves.png',3,'Training and validation composite loss. Vertical dashed lines mark the selected checkpoints (Experiment 03 epoch 9; Experiment 04 epoch 7). The validation composition and normalization differ between experiments, so the absolute loss levels are not a controlled cross-experiment comparison.',M,y,W-2*M,maxh=180)
y=fig('fig03_validation_diagnostics.png',4,'Experiment 04 validation temperature RMSE, mask IoU and reported learning-rate trajectories for completed epochs. The vertical marker at epoch seven identifies the checkpoint selected by composite loss, not by the smallest temperature error.',M,y,W-2*M,maxh=168)
end()

# PAGE 5
y=start()
y=H2('VI. TARGET-DOMAIN PREDICTION RESULTS',M,y,W-2*M)
y=tbl(['Model / stage','Train n','Dev n','RMSE (MeV) ↓','MAE (MeV) ↓','IoU ↑'],[
['Persistence','—','30','25.374','20.105','0.662'],
['E02 FNO','186','30','3.217','2.582','0.575'],
['E02 Poseidon-T','186','30','3.528','2.840','0.602'],
['E03 FNO','186','30','2.990','2.397','0.645'],
['E03 Poseidon-T','186','30','3.461','2.785','0.638'],
['<b>E04 Poseidon-T</b>','<b>5,000</b>','30','<b>2.801</b>','<b>2.260</b>','<b>0.726</b>'],
['E03 FNO','186','10','3.318','2.652','0.689'],
['E03 Poseidon-T','186','10','3.530','2.867','0.678'],
['<b>E04 Poseidon-T</b>','<b>5,000</b>','10','<b>3.074</b>','<b>2.525</b>','<b>0.767</b>']],
[135,59,51,102,102,73],M,y,'II','Mean event-wise metrics for the preserved development subsets (30 and reserved 10). Lower temperature errors and higher support IoU are desirable. Values are rounded from reported aggregate results.')
y=fig('fig04_development_benchmark.png',5,'Trained-model comparison on the historical 30-event set. Experiment 04 has the lowest recorded temperature errors and highest recorded-support IoU. Persistence is listed in Table II but excluded from the chart to retain resolution among trained models.',M,y,W-2*M,maxh=150)
y=fig('fig05_two_development_sets.png',6,'Mean temperature RMSE on both preserved subsets. The 5,000-event checkpoint reverses the historical FNO/Poseidon-T ranking. Bars are aggregate means; paired event-level Experiment 04 records are unavailable, so no invented confidence intervals are shown.',M,y,W-2*M,maxh=154)
y=p('Relative to E03 Poseidon-T, E04 reduces the 30-event RMSE by <b>19.07%</b> and MAE by 18.87%, with IoU increasing by 8.74 percentage points. Relative to E03 FNO, RMSE improves by <b>6.32%</b>, MAE by 5.71% and IoU by 8.08 points. On the reserved ten events, RMSE improves by 12.93% versus the earlier Poseidon-T and 7.36% versus the historical FNO. Both subsets have been previously evaluated.',M,y,W-2*M)
end()

# PAGE 6
y=start()
y=H2('VII. DISCUSSION: TRANSFER LEARNING AND HPC',M,y,W-2*M)
y=tbl(['Run','Train loop time','Median GPU inference / event'],[
['E02 FNO / Poseidon-T','26.64 s / 488.49 s','2.41 / 57.32 ms'],
['E03 FNO / Poseidon-T','78.20 s / 1,473.57 s','2.51 / 58.76 ms'],
['E04 Poseidon-T (8 epochs)','10,806.96 s (3.00 h)','Not measured comparably']],
[207,157,158],M,y,'III','Historical training-loop time and single-event inference. E02/E03 timings used Colab Tesla T4 (FP32, batch one, 10 warmups, 30 repeats). E04 inference was not measured under that protocol; no solver-to-AI speedup is available.')
top=y
y=H3('A. Transfer learning and target-domain scaling',M,y)
y=p('Experiment 04 demonstrates improved prediction by a Poseidon-T checkpoint adapted to relativistic nuclear hydrodynamics. More target-domain examples may help specialize reused generic PDE representations, but the measured gain belongs to the complete E04 configuration. Dataset composition, normalization, mask weighting, schedule and epoch count also change.',M,y)
y=p('The primary milestone is successful cross-domain fine-tuning at larger scale. We cannot yet quantify the incremental value of pretraining because randomly initialized Poseidon-T was not evaluated under the same conditions. A matched 5,000-event FNO is also absent, and earlier paired confidence intervals do not apply to E04.',M,y)
y=H3('B. Practical compute and HPC motivation',M,y)
y=p('Earlier GPU timing favors FNO by a substantial margin in inference latency. E04 required approximately three hours in the training loop; the Colab disconnect illustrates the importance of persistent compute and checkpoint/restart. Larger controlled event pools, multiple seeds and broader physical parameter scans motivate parallel data preparation and distributed training.',M,y)
y=p('The recovery evaluation ran on CPU. No comparable E04 GPU inference number or complete MUSIC timing on the same workload is supplied. Throughput, accuracy, memory and end-to-end cost must be measured explicitly in a future HPC campaign.',M,y)
x=M+CW+G
yr=H3('C. Physical validity and independent checks',x,top)
yr=p('Only temperature errors and recorded support are reported at the new operating point. While the network has six predicted physical fields, their complete validation is necessary. A small temperature RMSE does not by itself guarantee conservation, an equation of state, accurate flow, centrality generalization or stable rollouts.',x,yr)
yr=p('The next critical step is to freeze the selected checkpoint and evaluate once on the newly reserved, untouched holdout. Report per-centrality and per-event metrics for all fields, confidence intervals derived from paired event-level data, equation-of-state consistency, conservation residuals and failure examples. Train FNO on identical 5,000-event splits and compare matched examples, optimizer choices, compute, parameter count and repeated seeds.',x,yr)
yr=p('A nested training-size study, with fixed evaluation and split protocol, can distinguish data scaling from other changes. Compare pretrained and randomly initialized Poseidon-T, then extend to longer proper-time intervals, new collision species and independent physical observables.',x,yr)
yr=H2('VIII. CONCLUSION',x,yr)
yr=p('This work demonstrates the feasibility of adapting Poseidon-T from generic PDE pretraining to early-time relativistic nuclear hydrodynamics. Full fine-tuning on 5,000 Ne+Ne events yields 2.801 MeV temperature RMSE on the preserved 30-event subset, a 19.07% improvement over earlier Poseidon-T. The historical FNO comparison provides context. The milestone motivates further scientific foundation-model adaptation in nuclear physics, but independent validation, pretrained-vs-random controls and physics checks are needed before claiming a general nuclear-matter foundation model or a MUSIC replacement.',x,yr)
end()

# PAGE 7
y=start()
y=H2('APPENDIX A: TRAINING LOG AND REPRODUCIBILITY',M,y,W-2*M)
y=tbl(['Epoch','Train loss','Validation loss','Val RMSE (MeV)','Val IoU','Train time (s)'],[
['1','0.157496','0.148638','4.895578','0.831552','1350.32'],
['2','0.139289','0.142521','4.483108','0.835032','1328.74'],
['3','0.135903','0.140337','4.494804','0.818201','1322.85'],
['4','0.133705','0.139666','4.273239','0.837088','1328.14'],
['5','0.132004','0.138345','4.200643','0.852512','1348.97'],
['6','0.130616','0.137300','4.128510','0.844615','1380.14'],
['<b>7</b>','0.129408','<b>0.136593</b>','4.141776','0.846358','1377.51'],
['8','0.128298','0.136606','4.090975','0.848825','1370.30']],
[51,93,99,104,81,94],M,y,'IV','Reported training history for the eight completed E04 epochs. Initial validation loss, RMSE and IoU were 0.975336, 30.135 MeV and 0.01434. Patience 3; minimum improvement 10⁻⁴; stale counter 1/3 at interruption.')
top=y
y=H3('A. Configuration and artifacts',M,y)
y=p('Model: camlab-ethz/Poseidon-T. Pinned checkpoint revision: ec976ed5d25883ec9db4e486ebbeeefa9e08303b. Poseidon repository commit: b8fa28f59bd7f7673323f28d11a12c6f3a215c61. Training notebook: Experiment_04_LargeScale_PoseidonT_Finetuning.ipynb (not bundled).',M,y)
y=p('Reported artifacts in Google Drive: poseidon_best.pt (79.62 MiB, epoch 7), poseidon_last.pt (238.86 MiB, epoch 8), poseidon_loss_history.csv, normalization.npz, event_manifest.csv, run_manifest.json, and dataset cache. The original checkpoint files, raw fields, full manifests and notebook were not supplied for this paper. Exact centrality allocations and new split counts remain to be recovered.',M,y)
y=H3('B. Publication data and provenance',M,y)
y=p('The accompanying website package contains benchmark CSVs, the reported E04 history and checkpoint summary, archived E02/E03 training and latency records, paired summaries, manifests, the historical E03 field-map PNG, regenerated aggregate plots, a transfer-workflow schematic (PNG and vector PDF), and plot source. E04 results originate from the supplied recovered checkpoint/CPU evaluation report; they have not been independently rerun for this manuscript.',M,y)
x=M+CW+G
yr=H2('REFERENCES',x,top)
refs=[
'[1] MUSIC documentation, <i>Relativistic hydrodynamics</i>. <link href="https://webhome.phy.duke.edu/~jp401/music_manual/hydro.html" color="#176c66">MUSIC manual</link>.',
'[2] Z. Li et al., <i>Fourier Neural Operator for Parametric Partial Differential Equations</i>, arXiv:2010.08895. <link href="https://arxiv.org/abs/2010.08895" color="#176c66">arXiv</link>.',
'[3] M. Herde et al., <i>Poseidon: Efficient Foundation Models for PDEs</i>, arXiv:2405.19101 (2024). <link href="https://arxiv.org/abs/2405.19101" color="#176c66">arXiv</link>; <link href="https://github.com/camlab-ethz/poseidon" color="#176c66">code</link>.',
'[4] D. Stewart and J. Putschke, <i>Fast prediction of the hydrodynamic QGP evolution in ultra-relativistic heavy-ion collisions using Fourier Neural Operators</i>, arXiv:2507.23598v1 (reference manuscript provided). <link href="https://arxiv.org/abs/2507.23598" color="#176c66">arXiv</link>.',
'[5] <i>Event-by-event hydrodynamic evolution for 20Ne+20Ne @ 5.36 TeV from IP-Glasma + JIMWLK + MUSIC + UrQMD framework</i>, Zenodo. <link href="https://doi.org/10.5281/zenodo.15750450" color="#176c66">doi:10.5281/zenodo.15750450</link>.',
'[6] ColliderAI, <i>From Classical Fluids to Quark-Gluon Plasma: Fine-Tuning Scientific Foundation Models for Relativistic Hydrodynamics</i>, Experiment 01–04 project record, 29 December 2026 (bundled source/experiment_record.md).'
]
for r in refs: yr=add(r,x,yr,CW,small,7)
yr=H3('Manuscript status',x,yr)
yr=ps('Preliminary project report [6]. Authorship and affiliations must be finalized by the researcher before formal submission. No journal acceptance, peer review or arXiv submission is claimed.',x,yr)
end()
c.save()
# The website is a responsive research article, with no external runtime assets.
# Convert reportlab references to normal HTML anchors.
bodyhtml='\n'.join(web)
bodyhtml=re.sub(r'<link href="([^"]+)" color="[^"]+">(.+?)</link>',r'<a href="\1">\2</a>',bodyhtml)
bodyhtml=bodyhtml.replace('<br/>','<br>')
data_links=''.join(f'<li><a href="data/{f.name}">{f.name}</a></li>' for f in sorted((root/'data').iterdir()))
figure_links=''.join(f'<li><a href="figures/{f.name}">{f.name}</a></li>' for f in sorted((root/'figures').glob('*.pdf')))
CSS="""*{box-sizing:border-box}body{margin:0;background:#f7f8f9;color:#172231;font:16px/1.7 Georgia,serif}a{color:#176c66;text-underline-offset:3px}a:focus-visible{outline:3px solid #c46c28;outline-offset:3px}.sitebar{background:#fff;border-bottom:1px solid #d9e0e4;font:14px/1.4 system-ui,sans-serif}.sitebar>div{max-width:1080px;padding:18px 24px;margin:auto;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.brand{font-weight:750;color:#172231;text-decoration:none}.sitebar nav{display:flex;gap:22px;flex-wrap:wrap}.wrap{max-width:1080px;margin:auto;padding:44px 24px 64px}.paperhead{max-width:900px;padding-bottom:21px;margin:0 auto 22px;text-align:center;border-bottom:1px solid #dbe1e5}.paperhead h1{font-size:clamp(28px,4vw,46px);line-height:1.15;margin:6px 0 16px;font-weight:600;letter-spacing:-.024em}.subtitle{font-size:20px;color:#49616d;margin:0}.byline,.status,.keywords{font:14px/1.6 system-ui,sans-serif;color:#52616d}.status{margin-top:5px}.hero{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:30px 0 26px}.stat{background:#fff;border:1px solid #dce2e6;padding:20px 18px;border-radius:8px}.stat strong{font:600 30px/1.15 system-ui,sans-serif;display:block;color:#176c66}.stat span{font:13px/1.4 system-ui,sans-serif;color:#53626d;display:block;margin-top:8px}.note{padding:14px 16px;border-left:3px solid #c46c28;background:#fff5e8;margin-bottom:34px;font:14px/1.55 system-ui,sans-serif}.actions{display:flex;justify-content:center;flex-wrap:wrap;gap:12px;margin:18px auto}.button{font:600 14px/1.3 system-ui,sans-serif;text-decoration:none;padding:11px 16px;border-radius:7px;border:1px solid #176c66;color:#176c66}.primary{color:white;background:#176c66}.abstract{max-width:860px;margin:30px auto;background:white;padding:24px 32px;border:1px solid #dce2e6;border-radius:8px}.abstract h2{margin:0 0 8px;font:600 18px Georgia,serif}.abstract p{margin:0;line-height:1.65}.keywords{max-width:860px;margin:auto}.paperbody{max-width:900px;margin:auto}h2{font-size:25px;line-height:1.2;margin:45px 0 15px;color:#172231;letter-spacing:-.01em}h3{font-size:19px;line-height:1.3;margin:26px 0 6px}p{margin:9px 0 15px}figure{margin:26px 0 36px;background:#fff;border:1px solid #dce2e6;padding:16px;border-radius:8px}figure img{display:block;width:100%;height:auto}figcaption{font:13px/1.55 system-ui,sans-serif;color:#52616d;margin-top:13px}.tablewrap{overflow:auto;margin:24px 0 28px}table{width:100%;border-collapse:collapse;background:#fff;font:13px/1.45 system-ui,sans-serif;min-width:540px}caption{text-align:left;margin-bottom:8px;color:#52616d}th,td{padding:10px 12px;text-align:left;border-bottom:1px solid #e0e6e9}th{background:#344b5b;color:#fff}tr:nth-child(even){background:#f0f4f5}.resources{margin:35px 0 0;padding:24px;background:#fff;border:1px solid #dce2e6;border-radius:8px;font:14px/1.55 system-ui,sans-serif}.resources h2{margin-top:0}.resources ul{padding-left:22px;overflow-wrap:anywhere}.foot{margin-top:42px;padding-top:18px;border-top:1px solid #dce2e6;color:#52616d;font:13px system-ui,sans-serif}.accent{color:#176c66}@media(max-width:650px){.hero{grid-template-columns:1fr}.wrap{padding:26px 16px}.abstract{padding:20px}.sitebar>div{padding:12px 16px}.paperhead h1{font-size:31px}.stat strong{font-size:27px}figure{padding:8px}}@media print{body{background:white}.sitebar,.actions,.hero,.note,.resources{display:none}.wrap{padding:0}figure,table{break-inside:avoid}.paperhead h1{font-size:26px}}"""
# Split front matter and paper body at first numbered heading.
i=bodyhtml.find('<h2>I. INTRODUCTION')
front=bodyhtml[:i]; article=bodyhtml[i:]
# Put navigation/download controls and summary before abstract.
insert=front.index('<section class="abstract">')
front=front[:insert]+'''<div class="actions"><a class="button primary" href="paper.pdf">Read / download paper (PDF)</a><a class="button" href="#evidence">Figures and data</a><a class="button" href="https://github.com/sandeepiitism/colliderAI">Code repository</a></div>
<div class="hero"><div class="stat"><strong>99.94%</strong><span>Adapted parameter scalars compatible with the Poseidon-T checkpoint</span></div><div class="stat"><strong>5,000</strong><span>Target-domain nuclear simulation training events</span></div><div class="stat"><strong>2.801 MeV</strong><span>Development RMSE · 19.07% below earlier Poseidon-T</span></div></div>
<div class="note"><b>Preliminary result:</b> The results document cross-domain adaptation of Poseidon-T on previously evaluated development subsets. Random-initialization controls, equal-budget FNO comparison and independent holdout evaluation remain pending.</div>'''+front[insert:]
page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="ColliderAI preliminary research: transfer learning of the Poseidon-T scientific foundation model to relativistic nuclear hydrodynamics using 5,000 Ne-Ne events."><meta property="og:title" content="ColliderAI — Transfer Learning of Poseidon-T for Relativistic Nuclear Hydrodynamics"><meta property="og:description" content="Experiment 04: 2.801 MeV development RMSE after fine-tuning on 5,000 simulated events. Preliminary results."><title>ColliderAI | Poseidon-T Transfer Learning</title><style>{CSS}</style></head><body><header class="sitebar"><div><a class="brand" href="./">ColliderAI Research</a><nav><a href="#manuscript">Manuscript</a><a href="paper.pdf">PDF</a><a href="#evidence">Evidence</a></nav></div></header><main class="wrap">{front}<article class="paperbody" id="manuscript">{article}</article><section class="resources" id="evidence"><h2>Research artifacts</h2><p>Download the <a href="paper.pdf">complete manuscript</a>, <a href="source/manuscript.md">editable manuscript text</a>, or <a href="source/replot.py">plot reproduction script</a>. Numeric evidence is supplied as CSV and JSON, and new aggregate plots are provided as vector PDF.</p><h3>Figure PDFs</h3><ul>{figure_links}</ul><p><a href="figures/fig01_historical_fields.png">Historical Experiment 03 temperature fields (original PNG)</a></p><h3>Reported data and manifests</h3><ul>{data_links}</ul><p><a href="source/experiment_record.md">Original project record</a> · <a href="source/build_paper.py">Manuscript build script</a></p></section><footer class="foot">ColliderAI research project · Preliminary manuscript dated 29 December 2026 · Not peer reviewed.</footer></main></body></html>"""
(root/'index.html').write_text(page,encoding='utf-8')
(root/'source'/'manuscript.md').write_text('\n\n'.join(md),encoding='utf-8')
print('Wrote',pdf,'and index.html')
