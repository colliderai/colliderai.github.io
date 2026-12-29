# Transfer Learning of Poseidon-T for Relativistic Nuclear Hydrodynamics


## From classical PDE pretraining to quark-gluon plasma evolution in ²⁰Ne+²⁰Ne collisions


ColliderAI Research Project — 29 December 2026


Preliminary research manuscript; not peer reviewed.


## Abstract
Scientific foundation models pretrained on generic partial differential equation (PDE) tasks offer a promising route to cross-domain adaptation in nuclear physics. We investigate transfer learning of Poseidon-T to relativistic hydrodynamic evolution of the quark-gluon plasma in simulated <sup>20</sup>Ne+<sup>20</sup>Ne collisions at √s<sub>NN</sub> = 5.36 TeV. The pretrained four-channel model is adapted to six MUSIC physical fields and a recorded-support mask; compatible checkpoint tensors account for approximately 99.94% of its adapted 20.78 million parameter scalars. All parameters are fine-tuned to predict the later snapshot at τ = 0.8 fm/c from τ = 0.4 fm/c. After feasibility, baseline comparison and optimization studies, Experiment 04 expands training from 186 to 5,000 simulation events. On the preserved 30-event development set, the epoch-seven checkpoint achieves mean temperature RMSE of 2.801 MeV, improving by 19.07% over the earlier Poseidon-T and by 6.32% over the historical 186-event FNO benchmark. Support IoU rises from 0.638 to 0.726 relative to earlier Poseidon-T. The findings establish a preliminary cross-domain adaptation milestone, not a causal estimate of pretraining benefit. Independent holdout testing, randomly initialized controls, matched-budget benchmarks and physical-consistency validation are required.


Keywords: Poseidon-T; scientific foundation models; transfer learning; nuclear hydrodynamics; quark-gluon plasma; heavy-ion collisions; MUSIC.


## I. INTRODUCTION


Relativistic hydrodynamics provides a numerical description of the expanding matter produced in high-energy nucleus-nucleus collisions. The early hot medium, often described as a quark-gluon plasma (QGP), converts spatial pressure gradients into collective motion. Simulations of many fluctuating collision geometries are therefore valuable in studies of nuclear matter and its transport properties.


A standard description evolves the energy-momentum tensor according to conservation, ∇<sub>μ</sub>T<sup>μν</sup> = 0, together with constitutive relations and an equation of state. In Milne coordinates the natural time variable is proper time τ = √(t<sup>2</sup> − z<sup>2</sup>) (c = 1). MUSIC is the numerical hydrodynamic reference used here [1].


The central question is whether a scientific foundation model, trained on generic PDE systems, can be adapted to nuclear matter. Poseidon [3] provides a pretrained model whose learned representations can be reused and specialized. Nuclear hydrodynamics presents a distinct target domain; successful adaptation cannot be assumed from performance on classical fluid systems.


### A. Transfer-learning research question


We ask whether Poseidon-T can be adapted from its original PDE pretraining domain to predict early-time relativistic nuclear fluid evolution, and whether enlarging the target-domain event pool improves the adapted model. The input is an already evolved MUSIC snapshot, not a raw collision configuration; the target is a later map of the same event.


Our contribution is a documented cross-domain transfer workflow: adapt the model to nuclear field channels, reuse compatible weights, fully fine-tune using a nuclear simulation dataset, then assess performance over a fixed development protocol. The successive experiments isolate practical challenges of adaptation, limited target-domain data and optimization.


FNO [2] serves as a local comparison baseline, motivated by the heavy-ion study of Stewart and Putschke [4]. That work investigates Au+Au, longer evolution and downstream observables; it is not reproduced here. Our primary subject is transfer learning of Poseidon-T, with a distinct Ne+Ne dataset and prediction task.


## II. NUCLEAR HYDRODYNAMICS DATA AND TASK


### A. Simulation dataset


The public event-level dataset [5] is generated using IP-Glasma + JIMWLK + MUSIC + UrQMD for <sup>20</sup>Ne+<sup>20</sup>Ne at √s<sub>NN</sub> = 5.36 TeV. Each hydro_results_&lt;event_id&gt; directory contains the binary evolution_all_xyeta.dat record. The initial benchmark uses the peripheral centrality archive C90-100.tar.gz; the expanded pool proceeds through centrality archives in predetermined order from peripheral toward more central bins.


One event supplies one supervised pair: the recorded map at τ<sub>0</sub>=0.4 fm/c and the same event at τ<sub>1</sub>=0.8 fm/c. This is event-wise learning, not training on a chronological sequence of event identifiers. Events lacking either required snapshot are excluded.


The preprocessing reconstructs recorded cells on the source grid and takes a fixed 128 × 128 central crop. The initial peripheral sample has a 150 × 150 grid with 0.2 fm transverse spacing. The seven channels are energy density, pressure, temperature, stored x and y transverse-flow components, stored longitudinal-flow component and a binary recorded-cell mask.


### B. Splitting and normalization


We partition at event level. For the original 256 events the split is 186 training, 30 validation, 30 development evaluation and 10 reserved development evaluation. The latter two remain fixed in later stages. They are previously inspected development subsets, not untouched independent tests.


Channel means and standard deviations are computed only from active cells in both training snapshots. Normalized inactive cells are set to zero; the binary mask remains unchanged. The mask encodes recorded support rather than a proof of physical vacuum outside it. No held-out event enters normalization.


In Experiment 04 sparse coordinates and float32 field values are cached in SQLite, compressed and reconstructed densely on demand. A historical dataset fingerprint is checked before split expansion.


### C. Target-domain prediction task


For event e, let X<sub>e</sub>, Y<sub>e</sub> ∈ ℝ<sup>7×128×128</sup> be the input and target. The learned mapping is


Ŷ<sub>e</sub> = G<sub>θ</sub>(X<sub>e</sub>), &nbsp; Δτ = 0.4 fm/c. &nbsp; (1)


Poseidon-T [3] is a pretrained scientific foundation model for PDE-governed systems. We convert its original four-channel interface to the seven nuclear hydrodynamic channels. This adapts the model to the target variable space while preserving compatible pretrained parameters. Section III describes the transfer and fine-tuning procedure.


The local FNO provides an accuracy reference for context rather than the primary research objective. Its configuration is 4,201,351 real scalars, width 32, 16 modes, four spectral layers and padding 8. Persistence copies the input fields. MUSIC is the numerical reference solution.


### D. Training objective and metrics


Training uses masked MSE over normalized physical fields on target support and weighted binary cross-entropy for predicted support logits:


L = MSE<sub>mask</sub> + 0.2 BCE<sub>w</sub>. &nbsp; (2)


The positive-class weight is clip((1−f)/f, 1, 1000), where f is training target-mask occupancy. This addresses sparsity. No explicit energy-momentum conservation or equation-of-state residual is included.


For each event, predicted temperature is de-normalized and converted from GeV to MeV. The RMSE is evaluated over the set S<sub>e</sub> of reference recorded cells regardless of predicted support:


RMSE<sub>e</sub> = √[Σ<sub>i∈Sₑ</sub>(T̂<sub>i</sub>−T<sub>i</sub>)<sup>2</sup> / |S<sub>e</sub>|]. &nbsp; (3)


MAE uses the mean absolute error over S<sub>e</sub>. The reported values are arithmetic means of event-wise metrics, not pooled pixel RMSE. Mask IoU = |Ŝ ∩ S| / |Ŝ ∪ S|, using a logit threshold of zero for Ŝ. Background cells cannot dilute temperature error.


## III. CROSS-DOMAIN TRANSFER OF POSEIDON-T


![Figure 1](../figures/fig00_transfer_learning_workflow.png)

**Fig. 1.** Conceptual workflow of the implemented transfer protocol. Compatible parameters are initialized from the pretrained Poseidon-T checkpoint; the adapted seven-channel model is fully fine-tuned using MUSIC event pairs. This is a schematic, not a measurement of transfer benefit.


### A. From source physics to target physics


Transfer learning reuses parameters learned on a source task to initialize a model for a new target task. Here the source is Poseidon-T, pretrained on generic PDE systems including classical fluid-dynamics tasks [3]. The target is rapid, relativistic evolution of nuclear matter, described by a different physical regime, field definitions and simulation distribution.


The motivation is that representations of spatial structure, gradients and coupled field evolution may be useful across PDE-governed systems. This is a research hypothesis rather than proof of shared physical laws: a pretrained classical model does not automatically enforce the relativistic energy-momentum tensor, nuclear equation of state or viscous dynamics.


### B. Interface adaptation and weight transfer


The source interface takes four channels; the target requires energy density, pressure, temperature, three stored flow components and a recorded-cell mask. Only matching parameter tensors can be initialized directly from the original checkpoint. Four mismatched interface tensors are newly initialized; the adapted model contains 20,779,880 trainable parameter scalars, of which approximately 99.94% are shape-compatible with the pretrained checkpoint.


All compatible pretrained parameters provide initialization, not frozen features. The newly initialized interface learns target-domain field semantics; the rest of the model is also updated. We use full fine-tuning rather than LoRA or an adapter-only strategy.


### C. Full fine-tuning on nuclear simulations


The supervised target samples are pairs of MUSIC fields at two proper times from the same event. Given initial transferred weights θ<sub>0</sub>, the optimization updates all model weights using the masked prediction objective in Eq. (2). The aim is to minimize empirical target-domain loss while retaining useful information encoded in the source initialization.


The adapted interfaces and normalization parameters require flexibility to accommodate new channel meanings and ranges, while lower backbone updates can limit abrupt modification of pretrained features. The optimized recipe therefore assigns the backbone 5 × 10<sup>−5</sup> and the interface/normalization groups 5 × 10<sup>−4</sup>, a tenfold difference at initialization, followed by cosine decay.


### D. What constitutes evidence of transfer?


Successful optimization of a transferred checkpoint shows that the model can be adapted to this target mapping. Improved RMSE with a larger target-domain pool documents progress in the adapted model, but does not identify how much benefit comes specifically from pretraining rather than architecture, data, or optimization.


A controlled causal test must train randomly initialized Poseidon-T and pretrained Poseidon-T on identical event splits, optimization budgets and multiple seeds. Comparing against FNO alone cannot isolate the value of source-domain knowledge. The present work establishes feasibility and motivates that next test.


## IV. TRANSFER-LEARNING EXPERIMENTS


**Table I.** Sequence of model-development experiments. Epoch count is completed training; Experiment 04 was interrupted during epoch nine.

|Stage|Training events|Epochs|Purpose|
|---|---|---|---|
|01: pilot|44|3|Adaptation and technical feasibility|
|01: expansion|186|10|Illustrative validation event|
|02: comparison|186|10|Matched-data FNO benchmark|
|03: optimization|186|30|Differential fine-tuning rates|
|04: scaling|5,000|8/10|Expand learning pool; preserve evaluation events|


### A. Initial transfer feasibility


The 64-event pilot (44/10/10 training/validation/test) ran for three epochs on a Colab Tesla T4, batch size one with learning rate 3 × 10<sup>−4</sup>. Validation composite loss fell from 1.2170 to 0.2268. An expanded pilot used 186 training events and ten epochs; in the illustrative validation event hydro_results_144, temperature RMSE decreased from 6.620 to 4.101 MeV (38.05%) and IoU increased from 0.5114 to 0.7143. These are single-event results, not population estimates.


### B. Controlled FNO comparison


In Experiment 02 both models trained on 186 events for ten epochs using AdamW at 3 × 10<sup>−4</sup>. FNO obtained 3.217 MeV versus 3.528 MeV for Poseidon-T on the 30-event subset; persistence was 25.374 MeV. The reported paired mean RMSE difference (Poseidon minus FNO) was +0.311 MeV, with a bootstrap 95% interval [0.048, 0.649].


### C. Optimized fine-tuning


In Experiment 03 the 186-event split remained fixed and both models trained for 30 epochs. Poseidon-T used lower backbone and higher adaptation rates, cosine scheduling and gradient clipping. FNO retained the constant 3 × 10<sup>−4</sup> rate. Best validation checkpoints were FNO epoch 26 and Poseidon-T epoch 9.


FNO improved to 2.990 MeV while Poseidon-T reached 3.461 MeV. The reported paired difference of +0.471 MeV (95% bootstrap interval [0.277, 0.723]) favored FNO. Continued decrease of training loss while validation loss increased after epoch nine was consistent with overfitting on the small training pool.


Figure 2 shows an archived spatial prediction from this stage. It demonstrates the type of grid-level comparison required for later experiments, but is not evidence of a new Experiment 04 field prediction.


![Figure 2](../figures/fig01_historical_fields.png)

**Fig. 2.** Archived Experiment 03 map for development event hydro_results_1874. From left: MUSIC temperature at 0.4 and 0.8 fm/c, FNO and Poseidon-T predictions at 0.8 fm/c, and absolute errors on recorded reference cells. The preserved image is historical, not a simulated or newly inferred Experiment 04 map.


## V. EXPERIMENT 04: LARGE-SCALE FINE-TUNING


### A. Expanded training allocation


The hypothesis is that fine-tuning the transferred Poseidon-T on a broader nuclear hydrodynamics event pool can improve its adaptation to the target domain. The training pool retains the historical 186 events and reaches 5,000 eligible events (26.88×). All 70 historical validation/evaluation events are excluded from training. New disjoint validation and holdout allocations are reserved deterministically per centrality bin, approximately 2% each relative to the new training allocation.


Validation used the historical validation events plus the new validation events. The exact realized bin counts, new split sizes and event hashes are not available in the supplied aggregate evidence. They must be recovered from the runtime manifests before an independent holdout analysis.


### B. Optimization and checkpoint selection


The adapted pretrained model was fully fine-tuned using AdamW, FP32 and batch size one, with a backbone rate of 5 × 10<sup>−5</sup> and interface/normalization rates of 5 × 10<sup>−4</sup>. Cosine decay had a minimum multiplier of 0.05; gradient norm was clipped at 1.0. Weight decay was 0.01, seed 42 and the planned horizon ten epochs.


The Colab GPU session disconnected during epoch nine. Eight epochs completed (40,000 training-event presentations). The best checkpoint was epoch seven (35,000 presentations) at composite validation loss 0.136593. Epoch eight loss was 0.136606, and its temperature RMSE was slightly lower. Early stopping did not terminate the run.


![Figure 3](../figures/fig02_learning_curves.png)

**Fig. 3.** Training and validation composite loss. Vertical dashed lines mark the selected checkpoints (Experiment 03 epoch 9; Experiment 04 epoch 7). The validation composition and normalization differ between experiments, so the absolute loss levels are not a controlled cross-experiment comparison.


![Figure 4](../figures/fig03_validation_diagnostics.png)

**Fig. 4.** Experiment 04 validation temperature RMSE, mask IoU and reported learning-rate trajectories for completed epochs. The vertical marker at epoch seven identifies the checkpoint selected by composite loss, not by the smallest temperature error.


## VI. TARGET-DOMAIN PREDICTION RESULTS


**Table II.** Mean event-wise metrics for the preserved development subsets (30 and reserved 10). Lower temperature errors and higher support IoU are desirable. Values are rounded from reported aggregate results.

|Model / stage|Train n|Dev n|RMSE (MeV) ↓|MAE (MeV) ↓|IoU ↑|
|---|---|---|---|---|---|
|Persistence|—|30|25.374|20.105|0.662|
|E02 FNO|186|30|3.217|2.582|0.575|
|E02 Poseidon-T|186|30|3.528|2.840|0.602|
|E03 FNO|186|30|2.990|2.397|0.645|
|E03 Poseidon-T|186|30|3.461|2.785|0.638|
|E04 Poseidon-T|5,000|30|2.801|2.260|0.726|
|E03 FNO|186|10|3.318|2.652|0.689|
|E03 Poseidon-T|186|10|3.530|2.867|0.678|
|E04 Poseidon-T|5,000|10|3.074|2.525|0.767|


![Figure 5](../figures/fig04_development_benchmark.png)

**Fig. 5.** Trained-model comparison on the historical 30-event set. Experiment 04 has the lowest recorded temperature errors and highest recorded-support IoU. Persistence is listed in Table II but excluded from the chart to retain resolution among trained models.


![Figure 6](../figures/fig05_two_development_sets.png)

**Fig. 6.** Mean temperature RMSE on both preserved subsets. The 5,000-event checkpoint reverses the historical FNO/Poseidon-T ranking. Bars are aggregate means; paired event-level Experiment 04 records are unavailable, so no invented confidence intervals are shown.


Relative to E03 Poseidon-T, E04 reduces the 30-event RMSE by <b>19.07%</b> and MAE by 18.87%, with IoU increasing by 8.74 percentage points. Relative to E03 FNO, RMSE improves by <b>6.32%</b>, MAE by 5.71% and IoU by 8.08 points. On the reserved ten events, RMSE improves by 12.93% versus the earlier Poseidon-T and 7.36% versus the historical FNO. Both subsets have been previously evaluated.


## VII. DISCUSSION: TRANSFER LEARNING AND HPC


**Table III.** Historical training-loop time and single-event inference. E02/E03 timings used Colab Tesla T4 (FP32, batch one, 10 warmups, 30 repeats). E04 inference was not measured under that protocol; no solver-to-AI speedup is available.

|Run|Train loop time|Median GPU inference / event|
|---|---|---|
|E02 FNO / Poseidon-T|26.64 s / 488.49 s|2.41 / 57.32 ms|
|E03 FNO / Poseidon-T|78.20 s / 1,473.57 s|2.51 / 58.76 ms|
|E04 Poseidon-T (8 epochs)|10,806.96 s (3.00 h)|Not measured comparably|


### A. Transfer learning and target-domain scaling


Experiment 04 demonstrates improved prediction by a Poseidon-T checkpoint adapted to relativistic nuclear hydrodynamics. More target-domain examples may help specialize reused generic PDE representations, but the measured gain belongs to the complete E04 configuration. Dataset composition, normalization, mask weighting, schedule and epoch count also change.


The primary milestone is successful cross-domain fine-tuning at larger scale. We cannot yet quantify the incremental value of pretraining because randomly initialized Poseidon-T was not evaluated under the same conditions. A matched 5,000-event FNO is also absent, and earlier paired confidence intervals do not apply to E04.


### B. Practical compute and HPC motivation


Earlier GPU timing favors FNO by a substantial margin in inference latency. E04 required approximately three hours in the training loop; the Colab disconnect illustrates the importance of persistent compute and checkpoint/restart. Larger controlled event pools, multiple seeds and broader physical parameter scans motivate parallel data preparation and distributed training.


The recovery evaluation ran on CPU. No comparable E04 GPU inference number or complete MUSIC timing on the same workload is supplied. Throughput, accuracy, memory and end-to-end cost must be measured explicitly in a future HPC campaign.


### C. Physical validity and independent checks


Only temperature errors and recorded support are reported at the new operating point. While the network has six predicted physical fields, their complete validation is necessary. A small temperature RMSE does not by itself guarantee conservation, an equation of state, accurate flow, centrality generalization or stable rollouts.


The next critical step is to freeze the selected checkpoint and evaluate once on the newly reserved, untouched holdout. Report per-centrality and per-event metrics for all fields, confidence intervals derived from paired event-level data, equation-of-state consistency, conservation residuals and failure examples. Train FNO on identical 5,000-event splits and compare matched examples, optimizer choices, compute, parameter count and repeated seeds.


A nested training-size study, with fixed evaluation and split protocol, can distinguish data scaling from other changes. Compare pretrained and randomly initialized Poseidon-T, then extend to longer proper-time intervals, new collision species and independent physical observables.


## VIII. CONCLUSION


This work demonstrates the feasibility of adapting Poseidon-T from generic PDE pretraining to early-time relativistic nuclear hydrodynamics. Full fine-tuning on 5,000 Ne+Ne events yields 2.801 MeV temperature RMSE on the preserved 30-event subset, a 19.07% improvement over earlier Poseidon-T. The historical FNO comparison provides context. The milestone motivates further scientific foundation-model adaptation in nuclear physics, but independent validation, pretrained-vs-random controls and physics checks are needed before claiming a general nuclear-matter foundation model or a MUSIC replacement.


## APPENDIX A: TRAINING LOG AND REPRODUCIBILITY


**Table IV.** Reported training history for the eight completed E04 epochs. Initial validation loss, RMSE and IoU were 0.975336, 30.135 MeV and 0.01434. Patience 3; minimum improvement 10⁻⁴; stale counter 1/3 at interruption.

|Epoch|Train loss|Validation loss|Val RMSE (MeV)|Val IoU|Train time (s)|
|---|---|---|---|---|---|
|1|0.157496|0.148638|4.895578|0.831552|1350.32|
|2|0.139289|0.142521|4.483108|0.835032|1328.74|
|3|0.135903|0.140337|4.494804|0.818201|1322.85|
|4|0.133705|0.139666|4.273239|0.837088|1328.14|
|5|0.132004|0.138345|4.200643|0.852512|1348.97|
|6|0.130616|0.137300|4.128510|0.844615|1380.14|
|7|0.129408|0.136593|4.141776|0.846358|1377.51|
|8|0.128298|0.136606|4.090975|0.848825|1370.30|


### A. Configuration and artifacts


Model: camlab-ethz/Poseidon-T. Pinned checkpoint revision: ec976ed5d25883ec9db4e486ebbeeefa9e08303b. Poseidon repository commit: b8fa28f59bd7f7673323f28d11a12c6f3a215c61. Training notebook: Experiment_04_LargeScale_PoseidonT_Finetuning.ipynb (not bundled).


Reported artifacts in Google Drive: poseidon_best.pt (79.62 MiB, epoch 7), poseidon_last.pt (238.86 MiB, epoch 8), poseidon_loss_history.csv, normalization.npz, event_manifest.csv, run_manifest.json, and dataset cache. The original checkpoint files, raw fields, full manifests and notebook were not supplied for this paper. Exact centrality allocations and new split counts remain to be recovered.


### B. Publication data and provenance


The accompanying website package contains benchmark CSVs, the reported E04 history and checkpoint summary, archived E02/E03 training and latency records, paired summaries, manifests, the historical E03 field-map PNG, regenerated aggregate plots, a transfer-workflow schematic (PNG and vector PDF), and plot source. E04 results originate from the supplied recovered checkpoint/CPU evaluation report; they have not been independently rerun for this manuscript.


## REFERENCES


[1] MUSIC documentation, <i>Relativistic hydrodynamics</i>. <a href="https://webhome.phy.duke.edu/~jp401/music_manual/hydro.html" color="#176c66">MUSIC manual</a>.


[2] Z. Li et al., <i>Fourier Neural Operator for Parametric Partial Differential Equations</i>, arXiv:2010.08895. <a href="https://arxiv.org/abs/2010.08895" color="#176c66">arXiv</a>.


[3] M. Herde et al., <i>Poseidon: Efficient Foundation Models for PDEs</i>, arXiv:2405.19101 (2024). <a href="https://arxiv.org/abs/2405.19101" color="#176c66">arXiv</a>; <a href="https://github.com/camlab-ethz/poseidon" color="#176c66">code</a>.


[4] D. Stewart and J. Putschke, <i>Fast prediction of the hydrodynamic QGP evolution in ultra-relativistic heavy-ion collisions using Fourier Neural Operators</i>, arXiv:2507.23598v1 (reference manuscript provided). <a href="https://arxiv.org/abs/2507.23598" color="#176c66">arXiv</a>.


[5] <i>Event-by-event hydrodynamic evolution for 20Ne+20Ne @ 5.36 TeV from IP-Glasma + JIMWLK + MUSIC + UrQMD framework</i>, Zenodo. <a href="https://doi.org/10.5281/zenodo.15750450" color="#176c66">doi:10.5281/zenodo.15750450</a>.


[6] ColliderAI, <i>From Classical Fluids to Quark-Gluon Plasma: Fine-Tuning Scientific Foundation Models for Relativistic Hydrodynamics</i>, Experiment 01–04 project record, 29 December 2026 (bundled source/experiment_record.md).


### Manuscript status


Preliminary project report [6]. Authorship and affiliations must be finalized by the researcher before formal submission. No journal acceptance, peer review or arXiv submission is claimed.
