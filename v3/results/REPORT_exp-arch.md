# exp-arch report: E1 architecture family, E2 field resolution, E1b external cases

Author: exp-arch (shared task task-1). Date: 2026-12-01.
Scope of this report: everything in
D:/Paper/FEM/04_prototype/v3_experiments/E1_arch/, E2_resolution/ and E1b_ext/.
No file under 05_manuscript/ or any v2 file was modified.

---

## 0. Bottom line

1. E1 (50 trained surrogates, 5 architectures x 2 targets x 5 training seeds,
   one frozen split) shows that the sign of the field-to-QoI propagation gap is
   an architecture-independent property: psi|max is positive for 5/5
   architectures (+20.89 to +22.18 pp at the 95% field level) and dispY|max is
   negative for 5/5 (-9.09 to -9.99 pp). Model quality varies by an order of
   magnitude across architectures and does not explain the gap.
2. Under full training the psi|max gap is +21.4 pp (MLP), versus +34.9 pp in v2
   (10 epochs). The sign, the mechanism and the crossing survive; the magnitude
   was inflated by under-training in v2. This answers audit item P5.
3. The tightening exponent is kappa = 7.48-8.41 for psi|max across
   architectures (v2: 11.3). The ideal independent-entry reference is
   kappa_ideal(13) = 6.47, so the field level must be tightened 1.16-1.30 times
   more than 13 independent entries would require. kappa is a tightening
   exponent, not an effective unit count.
4. E2: reducing the number of spatial sites from 784 to 49 leaves the
   over-coverage gap unchanged (-9.1 to -9.9 pp at every m) while the joint
   (simultaneous) coverage level moves by more than an order of magnitude
   (alpha_simul = 1.1e-3, 2.3e-3, 6.0e-3 for MLP at m = 784, 196, 49). Thinning
   the psi axis 13 -> 7 steps lowers the gap from +21.5 to +17.3 pp and kappa
   from 8.0 to 6.2, while the ideal reference drops from 6.47 to 3.48: the gap
   and kappa track the residual-scale mismatch, not the entry count.
5. E1b (external cases, all retrained): the three boundary-condition variants
   reproduce the positive deficit (+20.44, +22.78, +20.91 pp); Darcy reproduces
   the near-zero crossing (gap -0.07 pp, alpha* = 0.0562, v2 archive 0.050).

All numbers below are produced by scripts in this tree from saved per-sample
predictions; every table row can be traced to a CSV in section 8.

---

## 1. Protocol (frozen, identical for E1/E1b and reused by E2)

* Data: Mechanical MNIST. Inputs X 60,000 x 784 (train) and 10,000 x 784 (test).
* Split: ONE permutation, numpy RandomState(0).permutation(60000).
  cal = idx[:20000]; fit pool = idx[20000:40000]; val = pool[:5000];
  fit = pool[5000:] (35,000). The split never depends on the training seed.
* Training seeds 0-4 change initialisation / dropout / shuffling only.
* Target psi: 13 loading-step scalars (m = 13). Target dispY: the vertical
  displacement channel of the step-12 field, m = 784.
  NOTE (brief deviation, reported to lead): the v2 code calibrated the
  conformal quantile on both displacement channels (1568 entries) while the v2
  text described one channel with m = 784. v3 uses the single dispY channel
  explicitly, so the calibrated field and the QoI are the same 784 sites.
* Optimisation: Adam 1e-3, cosine annealing over the epoch budget, batch 128,
  at most 300 epochs, validation early stopping patience 20, best validation
  weights restored. Numbers per run: n_fit = 35,000, n_val = 5,000,
  n_cal = 20,000, n_test = 10,000.
* Calibration: split conformal on absolute residuals, k = ceil((n+1)(1-alpha)),
  q = s_(k); field interval mu_j +- q. Propagated QoI interval for f:
  [f(mu - q), f(mu + q)]; direct interval f(mu) +- q_Q at alpha_Q = 0.10.
* Alpha grid (main table): 0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4.
  Crossing search uses an extended grid [0.5, 0.4, 0.3, 0.25, 0.2, 0.15, 0.125,
  0.10] plus the nominal grid; interpolation is in (ln(1-alpha), ln p) per seed,
  then averaged over seeds. Values above 0.10 mean the field interval already
  over-covers the functional (kappa < 1); "none" means no crossing exists on the
  tested range.
* Saved artifacts per run: float32 npz mu_cal/mu_test (per-sample predictions),
  run json with normalisation statistics, full training curve, best epoch, model
  quality. Downstream metrics never require retraining.

Compute: AutoDL RTX 5090 D (32 GB), torch 2.8.0+cu128. E1 wall time 91.5 min
with 4 parallel workers; E1b 11.5 min (3 workers, run in parallel with E1);
E2 27.9 min (3 workers, 18 runs).

---

## 2. E1 results (50 runs)

Source tables: results/model_quality.csv, results/metrics.csv,
results/crossings.csv, results/aggregate.csv, results/summary.md.
Figures: results/figures/fig_e1_gap_by_arch, fig_e1_coverage_vs_alpha,
fig_e1_quality_vs_gap, fig_e1_alpha_kappa (pdf and png).

### 2.1 Model quality (mean over 5 seeds; test set 10,000)

| Surrogate | Params | psi RMSE | psi R^2 | psi max sigma_j/sigma | dispY RMSE | dispY R^2 | dispY max sigma_j/sigma |
|---|---:|---:|---:|---:|---:|---:|---:|
| MLP-256x2 | 468,240 | 0.0252 | 0.99937 | 2.50 | 0.0407 | 0.99834 | 1.50 |
| CNN 16-32-64 | 96,643 | 0.0164 | 0.99973 | 2.47 | 0.2294 | 0.94715 | 1.89 |
| U-Net | 57,326 | 0.0101 | 0.99990 | 2.44 | 0.2289 | 0.94738 | 1.89 |
| FNO2d | 1,189,070 | 0.0169 | 0.99972 | 2.50 | 0.1137 | 0.98700 | 3.49 |
| DeepONet | 65,121 | 0.0151 | 0.99977 | 2.48 | 0.0609 | 0.99628 | 1.72 |

RMSE is in global-standardised units. Note that the architecture that is best on
psi (U-Net, 0.0101) is among the worst on dispY (0.2289), and vice versa (MLP
0.0407); model ranking is target-dependent, which is exactly why a single
architecture cannot settle the gap question.

### 2.2 Coverage at the 95% field level (alpha = 0.05, alpha_Q = 0.10)

| Target | Surrogate | field cov | prop max | direct max | gap (pp) | width ratio |
|---|---|---:|---:|---:|---:|---:|
| psi | MLP-256x2 | 0.9507 | 0.6883 | 0.8991 | +21.41 (1.34) | 0.54 |
| psi | CNN | 0.9519 | 0.6877 | 0.9098 | +22.18 (0.28) | 0.55 |
| psi | U-Net | 0.9507 | 0.6828 | 0.9097 | +21.91 (0.48) | 0.55 |
| psi | FNO2d | 0.9510 | 0.6935 | 0.9040 | +20.89 (0.37) | 0.55 |
| psi | DeepONet | 0.9520 | 0.6906 | 0.9046 | +21.56 (0.21) | 0.55 |
| dispY | MLP-256x2 | 0.9517 | 1.0000 | 0.9084 | -9.99 (0.65) | 37.53 |
| dispY | CNN | 0.9506 | 1.0000 | 0.9057 | -9.14 (0.25) | 23.90 |
| dispY | U-Net | 0.9506 | 1.0000 | 0.9074 | -9.09 (0.18) | 26.23 |
| dispY | FNO2d | 0.9503 | 0.9926 | 0.8982 | -9.24 (1.42) | 2.37 |
| dispY | DeepONet | 0.9508 | 1.0000 | 0.9137 | -9.36 (0.50) | 5.91 |

Field-level marginal coverage is 0.950-0.952 for every architecture and target,
so calibration itself is exact; the gap is created by the transfer of the field
interval to the functional.

### 2.3 Crossing level and tightening exponent (psi|max)

| Surrogate | alpha* | kappa | field level needed |
|---|---:|---:|---:|
| MLP-256x2 | 0.0129 (0.0004) | 8.12 (0.28) | 0.9871 |
| CNN | 0.0134 (0.0002) | 7.81 (0.14) | 0.9866 |
| U-Net | 0.0125 (0.0008) | 8.41 (0.57) | 0.9875 |
| FNO2d | 0.0140 (0.0005) | 7.48 (0.27) | 0.9860 |
| DeepONet | 0.0132 (0.0003) | 7.95 (0.21) | 0.9868 |

Reference values computed by femlib.ideal_alpha_star (solve
(1 - a/2)^m - (a/2)^m = 0.90):
  m = 7:   alpha*_ideal = 0.029878, kappa_ideal = 3.4735
  m = 11:  alpha*_ideal = 0.019065, kappa_ideal = 5.4735
  m = 13:  alpha*_ideal = 0.0161438, kappa_ideal = 6.4736
  m = 49:  alpha*_ideal = 0.0042958, kappa_ideal = 24.4736
  m = 196: alpha*_ideal = 0.00107482, kappa_ideal = 97.9737
  m = 784: alpha*_ideal = 0.000268759, kappa_ideal = 391.9737
Measured / ideal for m = 13: 1.16-1.30 per architecture (1.23 on the
five-architecture mean).

For dispY|max, four of five architectures show NO crossing: the propagated
maximum coverage stays at 1.0000 over the whole tested range (alpha from 0.5 to
1e-4). Only FNO2d crosses, at alpha* = 0.266 (kappa = 0.35), because its error
at the attained maximum is comparatively large (its width ratio is 2.37 against
23.9-37.5 for the others). This is the smooth-field over-coverage branch of v3
theory: the pooled residual scale is set by high-error / low-signal sites while
the maximum is attained at a high-signal / low-error site, so the propagated
interval is far wider than the direct one.

Mechanism check from saved predictions (A1 dispY seed 0, command in section 8):
q_field(0.05) = 0.08599, q_Q(max, alpha_Q) = 0.00223, width ratio 38.48; the
residual at the max-residual sample has s.d. 0.00141 against field residual s.d.
0.04054; the argmax location agrees with the prediction's argmax in 88.8% of
test samples. Signs of both tails: P(Y_max > mu_max + q) = 0 and
P(Y_max < mu_max - q) = 0.

### 2.4 Key findings for the manuscript

(a) Sign robustness. The sign of the gap does not depend on architecture:
psi|max is positive for 5/5 (+20.89 to +22.18 pp), dispY|max negative for 5/5
(-9.09 to -9.99 pp), at identical field marginal coverage. The spread over
architectures (1.3 pp for psi, 0.9 pp for dispY) is smaller than the effect.

(b) Not an under-training artefact. Full training with validation early stopping
lowers the psi|max gap from v2's +34.86 pp (10 epochs, no validation) to
+21.41 pp for the same MLP architecture, and to +20.89-+22.18 pp for four other
families, while the crossing and the sign are unchanged. Under-training
inflated the magnitude by roughly 40%.

(c) Not a model-quality effect. Across architectures, test RMSE ranges over
0.0101-0.0252 (psi) and 0.0407-0.2294 (dispY), a factor of 2.5 and 5.6
respectively; the gaps vary only by 1.3 and 0.9 pp and show no monotone relation
to RMSE (results/figures/fig_e1_quality_vs_gap). The gap is a property of the
calibration target, not of surrogate accuracy.

(d) kappa is a tightening exponent. Measured kappa = 7.48-8.41 against the
independent-entry reference 6.47, an excess of 1.16-1.30. The v2 reading that
kappa is approximately the number of effective independent units is not
supported; kappa is the factor by which the field level must be tightened.

(e) Width. On psi|max the propagated interval is narrower than the direct one
(width ratio 0.54-0.55), which is why it under-covers; on dispY|max it is far
wider (2.37-37.53) which is why it over-covers. The direction of the width ratio
predicts the sign of the gap in all ten cells.

---

## 3. E2 results (field resolution; 3 training seeds for the retrained cells)

Design: dispY field block-mean pooled to 28x28 (m = 784), 14x14 (m = 196),
7x7 (m = 49), A1 and A2 retrained at each resolution; the m = 784 cells are the
E1 dispY cells restricted to seeds 0-2 so that the whole series is compared on
equal footing. Plus psi axis thinned 13 -> 7 steps (indices 0,2,4,6,8,10,12) in
two variants: retrained with 7 outputs, and post-hoc scored on the 7 retained
columns of the 13-output model with recalibration.

Source: E2_resolution/results/{metrics,crossings,model_quality,aggregate}.csv,
summary.md; figures/fig_e2_gap_vs_m, fig_e2_coverage_vs_alpha,
fig_e2_psi_thinning.

### 3.1 Resolution series (mean over seeds 0-2, alpha = 0.05)

| Surrogate | m | field cov | prop max | joint cov @0.05 | joint cov @1e-4 | gap (pp) | width ratio | alpha_simul(0.90) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MLP-256x2 | 784 | 0.9518 | 1.0000 | 0.0125 | 0.9939 | -9.57 (0.39) | 40.73 | 0.0011 |
| MLP-256x2 | 196 | 0.9519 | 1.0000 | 0.1299 | 0.9971 | -9.89 (0.19) | 16.08 | 0.0023 |
| MLP-256x2 | 49 | 0.9518 | 1.0000 | 0.4428 | 0.9986 | -9.73 (0.47) | 6.64 | 0.0060 |
| CNN | 784 | 0.9506 | 1.0000 | 0.0006 | 0.9841 | -9.14 (0.29) | 21.54 | 0.0007 |
| CNN | 196 | 0.9502 | 1.0000 | 0.0000 | 0.9864 | -9.38 (0.33) | 40.78 | 0.0009 |
| CNN | 49 | 0.9501 | 1.0000 | 0.0745 | 0.9949 | -9.26 (0.10) | 17.85 | 0.0025 |

alpha* is undefined (none) for every displacement cell: propagated maximum
coverage stays above 0.90 over the entire extended grid, as in the E1 dispY rows.

### 3.2 psi axis thinned from 13 to 7 loading steps (alpha = 0.05)

| Surrogate | Variant | m | prop max | gap (pp) | width ratio | alpha* | kappa |
|---|---|---:|---:|---:|---:|---:|---:|
| MLP-256x2 | 13 steps | 13 | 0.6916 | +20.87 (1.07) | 0.54 | 0.0127 | 8.26 |
| MLP-256x2 | 7, recalibrated | 7 | 0.7324 | +16.79 (0.57) | 0.60 | 0.0165 | 6.33 |
| MLP-256x2 | 7, retrained | 7 | 0.7255 | +17.48 (0.58) | 0.60 | 0.0160 | 6.54 |
| CNN | 13 steps | 13 | 0.6871 | +22.29 (0.31) | 0.55 | 0.0134 | 7.80 |
| CNN | 7, recalibrated | 7 | 0.7311 | +17.89 (0.27) | 0.61 | 0.0173 | 6.04 |
| CNN | 7, retrained | 7 | 0.7322 | +17.50 (0.14) | 0.61 | 0.0174 | 6.02 |

The same pattern holds for U-Net, FNO2d and DeepONet (subsample variant):
gap +16.59 to +17.54 pp, kappa 5.96 to 6.31.

### 3.3 Key findings for the manuscript

(a) Over-coverage of the smooth field is not a site-count effect. The gap at
alpha = 0.05 stays in [-9.1, -9.9] pp at m = 784, 196 and 49 for both
architectures, while the joint (all-site) coverage at the same level changes
from 0.0125 (m = 784) to 0.4428 (m = 49) for A1 and from 0.0006 to 0.0745 for
A2. The two coverage definitions separate strongly with m; the QoI gap does not.
Therefore the "effective number of independent units" reading of the gap is not
supported by the data.

(b) The joint-coverage requirement moves with m in the expected direction.
alpha_simul(0.90) = 1.1e-3 (m=784), 2.3e-3 (m=196), 6.0e-3 (m=49) for A1, i.e.
the level separation between joint coverage and the QoI target shrinks as m
decreases but remains at least 13x (0.08 / 6.0e-3) at m = 49.

(c) Axis thinning. Removing every second loading step reduces the deficit from
+20.87 to +16.79 pp (A1, recalibrated) and kappa from 8.26 to 6.33; retraining
with 7 outputs gives a statistically indistinguishable result (+17.48 pp,
kappa 6.54), so the effect is axis length, not model capacity. Because
kappa_ideal falls from 6.47 (m = 13) to 3.47 (m = 7), the excess over the
independent reference rises from 1.23x (five-architecture mean 7.95 / 6.47) to
1.76x (6.13 / 3.47). kappa therefore tracks the residual-scale mismatch at the
governing step, not the number of entries.

---

## 4. E1b results (external cases, fully retrained under the v3 protocol)

Source: E1b_ext/results/{metrics,crossings,model_quality,aggregate}.csv,
summary.md; figures/fig_e1b_external_cases.
All 20 runs trained from scratch (4 cases x 5 seeds). Variant psi column counts
were verified from the released text archives: confined 11, equibiaxial 13,
shear 11 (each recorded as m in the run json).
Darcy split per lead instruction: RandomState(0).permutation(10000),
cal = idx[:2000], fit pool = idx[2000:8000], test = idx[8000:]; the first 1,000
of the fit pool are held out for early stopping, giving fit = 5,000. Alpha grid
0.08/0.06/0.05/0.01/1e-3/5e-4 (1e-4 is not feasible with n_cal = 2,000:
k = 2,001 > n).

### 4.1 External-case table (alpha = 0.05; mean and s.d. over 5 seeds)

| Case | m | QoI | field cov | prop | direct | gap (pp) | width ratio | alpha* | kappa | level needed |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| confined | 11 | max | 0.9494 | 0.6951 | 0.8995 | +20.44 (0.36) | 0.55 | 0.0133 | 7.89 | 0.9867 |
| equibiaxial | 13 | max | 0.9512 | 0.6752 | 0.9030 | +22.78 (1.13) | 0.52 | 0.0119 | 8.78 | 0.9881 |
| shear | 11 | max | 0.9515 | 0.6971 | 0.9062 | +20.91 (0.81) | 0.57 | 0.0139 | 7.52 | 0.9861 |
| Darcy | 1,024 | max | 0.9554 | 0.9084 | 0.9077 | -0.07 (0.62) | 1.00 | 0.0562 | 1.82 | 0.9438 |
| Darcy | 1,024 | p90 | 0.9554 | 0.9221 | 0.9082 | -1.39 (0.78) | 1.19 | 0.0707 | 1.44 | 0.9293 |
| Darcy | 1,024 | mean | 0.9554 | 0.9640 | 0.9114 | -5.26 (0.66) | 2.17 | 0.1500 | 0.65 | 0.8500 |

Mean-functional rows for the three variants: gap -9.53 (confined), -9.25
(equibiaxial), -9.14 (shear) pp, width ratios 2.23-2.52, kappa < 1 in all three
(the mean is paid for in width, as in v2).

Model quality: confined RMSE 0.0281 / R^2 0.9992; equibiaxial 0.0193 / 0.9996;
shear 0.0246 / 0.9994; Darcy 0.1539 / 0.9748. max sigma_j/sigma_pooled 1.67-2.52.

### 4.2 Key findings for the manuscript

(a) All three boundary-condition variants reproduce the positive deficit under
the v3 protocol (+20.44, +22.78, +20.91 pp, 5/5 seeds positive in each case),
with field level tightening alpha* = 0.0119-0.0139 and kappa = 7.52-8.78. The
magnitudes are 25-40% smaller than the v2 archive values (31.3, 37.6, 32.5 pp),
consistent with the E1 finding that v2's 10-epoch protocol inflated the psi gap.

(b) Darcy reproduces the near-critical crossing: gap -0.07 pp, alpha* = 0.0562
(v2 archive 0.050), kappa = 1.82. The signed gap at alpha = 0.05 is within one
seed s.d. of zero (-0.07 +- 0.62 pp), so the paper must say that the crossing is
interpolated and that at n_test = 2,000 a gap of half a point is not resolvable
(matches brief P13). p90 is slightly over-covered (gap -1.39 pp), the mean
over-covered by construction (width-driven, gap -5.26 pp).

(c) The joint-coverage crossing for the three sequence axes is ~0.012-0.014,
practically identical to the max crossing alpha* (0.0119-0.0139). For these
axes the joint event and the maximum event are governed by the same residual
scale (the final loading step), unlike the 784-site field where the two levels
differ by more than two orders of magnitude. This is direct evidence for the
dominant-entry mechanism of v3 section 4.

---

## 5. Numbers that change relative to v2 (for the lead)

| Quantity | v2 archive | v3 (this work) | Comment |
|---|---:|---:|---|
| psi|max gap, MLP | +34.86 pp | +21.41 pp | full training + fixed split; under-training inflated v2 |
| psi|max propagated coverage | 0.5532 | 0.6883 | same reason |
| psi|max alpha* | 0.0093 | 0.0129 | per-seed interpolation unchanged |
| psi|max kappa | 11.3 | 8.12 | vs kappa_ideal(13) = 6.47 |
| psi|max width ratio | 0.60 | 0.54 | narrower interval, consistent |
| dispY|max gap, MLP | -8.73 pp | -9.99 pp | similar magnitude; coverage saturates at 1.0 |
| dispY|max width ratio | 1.77 | 37.53 | v2 pooled both channels and was under-trained; fully trained model has tiny error at the attained maximum |
| boundary variants max gap | 31.3 / 37.6 / 32.5 pp | 20.44 / 22.78 / 20.91 pp | under-training inflation again |
| Darcy max gap @0.05 | -0.30 pp | -0.07 pp | crossing changed 0.050 -> 0.0562 |
| Kappa ideal reference | not in v2 | 6.47 (m=13) | new, from (1-a/2)^m-(a/2)^m = 0.90 |

Consequence for the v3 text: any sentence that quotes the v2 magnitudes for
psi|max or for the boundary variants must be rewritten with the fully trained
numbers, and any sentence about the dispY width ratio must be rewritten
(summary.md has the exact rows). The qualitative claims (sign, mechanism,
crossing existence, width direction) all survive.

Caveats that must be stated: (i) dispY|max propagated coverage is 1.0000 for
four architectures, so its gap is saturated and only its sign is informative;
(ii) the DeepONet dispY run used the full 300-epoch budget (best epoch 291.8),
so its quality is not final; (iii) E2's retrained cells use 3 seeds, not 5;
(iv) equibiaxial seed 1 is a quality outlier (q_Q 0.1225 against 0.067-0.070 for
the other four seeds), reported as mean +- s.d. with n = 5.

---

## 6. English text and table drafts ready for the manuscript

### 6.1 Result paragraph for section 4.6 (architecture family)

"Replacing the surrogate moves the gap by at most 1.3 percentage points. Across
five trained families (two-layer MLP, convolutional network, U-Net, Fourier
neural operator, DeepONet) the maximum over the 13 loading steps is covered in
68.3 to 69.4 percent of 10,000 test cases at the 95 percent field level, a
deficit of 20.9 to 22.2 points relative to direct calibration, and the five sign
agreements are five of five. Over the 784 sites of the displacement field the
same construction over-covers by 9.1 to 10.0 points, again in five of five
architectures. Test RMSE spans a factor of 2.5 on the series axis and 5.6 on the
field axis, and the gap shows no monotone relation to it (Fig. X). The field
level required to reach the target on the series axis is alpha* = 0.0125 to
0.0140, corresponding to kappa = 7.48 to 8.41, against the independent-entry
reference kappa_ideal(13) = 6.47. The sign of the gap is therefore a property of
the calibration target, not of the surrogate class."

### 6.2 Table draft A: coverage across architectures (booktabs)

\begin{table}[htbp]
\centering
\caption{Coverage at the 95\% field level for five surrogate architectures
(mean and s.d. over five training seeds, 10,000 test cases, n_cal = 20,000,
alpha_Q = 0.10). RMSE is in globally standardised units. gap =
100 x (direct - propagated) coverage. width ratio = propagated width / direct
width.}
\label{tab:arch}
\begin{tabular}{lrrrrrrrrrr}
\toprule
& & & & \multicolumn{3}{c}{psi | max} & \multicolumn{3}{c}{dispY | max} \\
\cmidrule(lr){5-7}\cmidrule(lr){8-10}
Surrogate & Params & RMSE & $R^2$ & field & prop. & gap (pp) & field & prop. & gap (pp) & width ratio \\
\midrule
MLP-256x2 & 468,240 & 0.0252 & 0.9994 & 0.9507 & 0.6883 & $+21.41\,(1.34)$ & 0.9517 & 1.0000 & $-9.99\,(0.65)$ & 0.54 \\
CNN      & 96,643  & 0.0164 & 0.9997 & 0.9519 & 0.6877 & $+22.18\,(0.28)$ & 0.9506 & 1.0000 & $-9.14\,(0.25)$ & 0.55 \\
U-Net    & 57,326  & 0.0101 & 0.9999 & 0.9507 & 0.6828 & $+21.91\,(0.48)$ & 0.9506 & 1.0000 & $-9.09\,(0.18)$ & 0.55 \\
FNO2d    & 1,189,070 & 0.0169 & 0.9997 & 0.9510 & 0.6935 & $+20.89\,(0.37)$ & 0.9503 & 0.9926 & $-9.24\,(1.42)$ & 0.55 \\
DeepONet & 65,121  & 0.0151 & 0.9998 & 0.9520 & 0.6906 & $+21.56\,(0.21)$ & 0.9508 & 1.0000 & $-9.36\,(0.50)$ & 0.55 \\
\bottomrule
\end{tabular}
\end{table}

(The width ratio column above is the psi row; for dispY the values are 37.53,
23.90, 26.23, 2.37, 5.91 and must be given in a second column if space allows.)

### 6.3 Table draft B: crossing level on the loading-step axis

\begin{table}[htbp]
\centering
\caption{Field level required to reach the 90\% target for the maximum over 13
loading steps (five seeds). $\kappa = \ln(0.9)/\ln(1-\alpha^*)$; the independent
-entry reference is $\kappa_{\mathrm{ideal}}(13) = 6.47$.}
\label{tab:kappa-arch}
\begin{tabular}{lrrr}
\toprule
Surrogate & $\alpha^*$ & $\kappa$ & level needed \\
\midrule
MLP-256x2 & 0.0129 (0.0004) & 8.12 (0.28) & 0.9871 \\
CNN       & 0.0134 (0.0002) & 7.81 (0.14) & 0.9866 \\
U-Net     & 0.0125 (0.0008) & 8.41 (0.57) & 0.9875 \\
FNO2d     & 0.0140 (0.0005) & 7.48 (0.27) & 0.9860 \\
DeepONet  & 0.0132 (0.0003) & 7.95 (0.21) & 0.9868 \\
\bottomrule
\end{tabular}
\end{table}

### 6.4 Table draft C: external cases

\begin{table}[htbp]
\centering
\caption{External cases retrained under the protocol of Section 3 (mean and
s.d. over five seeds; alpha = 0.05, alpha_Q = 0.10). Sequence axes: three
boundary-condition variants of the psi series. Darcy: 32x32 pressure field,
1,024 sites, 2,000 calibration and 2,000 test samples.}
\label{tab:external}
\begin{tabular}{lrlrrrrrrr}
\toprule
Case & $m$ & QoI & field & prop. & gap (pp) & width & $\alpha^*$ & $\kappa$ \\
\midrule
confined    & 11    & max & 0.9494 & 0.6951 & $+20.44\,(0.36)$ & 0.55 & 0.0133 & 7.89 \\
equibiaxial & 13    & max & 0.9512 & 0.6752 & $+22.78\,(1.13)$ & 0.52 & 0.0119 & 8.78 \\
shear       & 11    & max & 0.9515 & 0.6971 & $+20.91\,(0.81)$ & 0.57 & 0.0139 & 7.52 \\
Darcy       & 1,024 & max & 0.9554 & 0.9084 & $-0.07\,(0.62)$  & 1.00 & 0.0562 & 1.82 \\
Darcy       & 1,024 & p90 & 0.9554 & 0.9221 & $-1.39\,(0.78)$  & 1.19 & 0.0707 & 1.44 \\
\bottomrule
\end{tabular}
\end{table}

### 6.5 Table draft D: field resolution

\begin{table}[htbp]
\centering
\caption{Number of spatial sites and the two coverage definitions (dispY,
alpha = 0.05, three training seeds). The QoI (maximum) coverage stays at one
while the joint coverage of all sites changes by more than an order of
magnitude, so the site count controls the joint level but not the propagation
gap.}
\label{tab:resolution}
\begin{tabular}{lrrrrrr}
\toprule
Surrogate & $m$ & field cov. & QoI cov. & joint cov. & gap (pp) & width ratio \\
\midrule
MLP-256x2 & 784 & 0.9518 & 1.0000 & 0.0125 & $-9.57\,(0.39)$ & 40.73 \\
MLP-256x2 & 196 & 0.9519 & 1.0000 & 0.1299 & $-9.89\,(0.19)$ & 16.08 \\
MLP-256x2 & 49  & 0.9518 & 1.0000 & 0.4428 & $-9.73\,(0.47)$ & 6.64 \\
CNN       & 784 & 0.9506 & 1.0000 & 0.0006 & $-9.14\,(0.29)$ & 21.54 \\
CNN       & 196 & 0.9502 & 1.0000 & 0.0000 & $-9.38\,(0.33)$ & 40.78 \\
CNN       & 49  & 0.9501 & 1.0000 & 0.0745 & $-9.26\,(0.10)$ & 17.85 \\
\bottomrule
\end{tabular}
\end{table}

### 6.6 Figure captions

Fig. X (fig_e1_gap_by_arch): "Propagation gap across surrogate architectures at
the 95 percent field level. (a) maximum over the 13 loading steps; (b) maximum
over the 784 sites of the displacement field. Points, individual training seeds;
bars, mean and s.d. over five seeds; horizontal line, zero. The sign is
architecture-independent in both panels, and the magnitude changes by at most
1.3 percentage points."

Fig. Y (fig_e1_coverage_vs_alpha): "Coverage against the field level for five
architectures. Top, propagated coverage of the maximum; bottom, marginal
coverage of the field entries (calibration check). The dashed line marks the 90
percent target and the dotted line the nominal 1 - alpha. Bands, one s.d. over
five seeds; n = 10,000 test cases per point."

Fig. Z (fig_e2_gap_vs_m): "Resolution dependence of the propagation gap for the
displacement field. (a) gap at the 95 percent field level against the number of
sites; (b) QoI coverage (solid) and joint coverage (dashed) at the same level;
(c) width ratio. The QoI gap and the QoI coverage are insensitive to the site
count, whereas the joint coverage moves by more than an order of magnitude."

Fig. W (fig_e2_psi_thinning): "Thinning the loading-step axis from 13 to 7 steps.
Propagated coverage of the maximum against the field level, for the 13-step
model, the same model rescored on seven retained steps with recalibration, and a
network retrained with seven outputs. The deficit shrinks by about 4 percentage
points and kappa from 8.0 to 6.2, while the independent-entry reference falls
from 6.47 to 3.48."

---

## 7. Unresolved issues and risks

1. dispY|max propagated coverage is exactly 1.0000 for four architectures, so
   the gap (-9 to -10 pp) is saturated at -(1 - direct coverage); it carries a
   sign but not a graded magnitude. If the manuscript wants a graded
   displacement-axis number, the FNO2d cell (coverage 0.9926, alpha* = 0.266) is
   the only informative one.
2. DeepONet on dispY hit the 300-epoch cap (best epoch 291.8, no early stop),
   so its dispY quality is not converged; its gap (-9.36) is nevertheless in
   line with the others. If a reviewer asks for fully converged DeepONet, this
   cell should be retrained with a larger budget.
3. E2's retrained cells use three seeds. Extending to five is a pure
   re-run (the scheduler skips finished jobs: run_all.py --experiment E2 with
   --seeds 0,1,2,3,4 would add 12 runs, about 25 min on the same GPU).
4. The variant psi archives have 11/13/11 columns (confined/equibiaxial/shear),
   not the 11/11/13 that the brief assumed; the run json records the verified
   value and the report text says 11/13/11.
5. Local results/preds contains a PARTIAL sync only (about 650 MB, some files
   incomplete) because the lead asked to stop the 2 GB download. The
   authoritative per-sample predictions are on AutoDL at
   /root/autodl-tmp/fem/v3_experiments/{E1_arch,E2_resolution,E1b_ext}/results/preds/
   together with the run jsons. All analysis numbers in this report were
   produced from those files on the remote machine (E1/E2/E1b analysis logs:
   /root/autodl-tmp/fem/logs/{E1,E1b,E2}_analyze.log).
6. The dispersion of the dispY width ratio across architectures (2.37 to 37.53)
   is real but sensitive to the error at the attained maximum; do not present it
   as a single number without the architecture.

---

## 8. Evidence index (number -> file -> command)

All commands below are run from the AutoDL code directory
/root/autodl-tmp/fem/v3_experiments/... unless the row says "local".
Data: /root/autodl-tmp/fem/data/{mechmnist_img,mechmnist_psi,mechmnist_disp,darcy32}.npz
and /root/autodl-tmp/fem/data/variants/{confined,equibiaxial,shear}_psi.npz.

| Claim / number | Artefact (relative to D:/Paper/FEM/04_prototype/v3_experiments) | Produced by |
|---|---|---|
| E1 all coverage rows | E1_arch/results/metrics.csv | cd E1_arch/code && python analyze.py --results-dir ../results |
| E1 alpha*, kappa, simultaneous crossings | E1_arch/results/crossings.csv | same |
| E1 per-run RMSE/R^2/sigma ratio | E1_arch/results/model_quality.csv | same |
| E1 mean +- s.d. tables | E1_arch/results/aggregate.csv, summary.md | same |
| E1 per-sample predictions | E1_arch/results/preds/E1_<arch>_<target>_seed<k>.npz | python run_all.py --experiment E1 --workers 4 --device cuda |
| E1 training curves | E1_arch/results/runs/*.json (history) | same |
| E2 resolution tables | E2_resolution/results/{metrics,crossings,model_quality,aggregate}.csv, summary.md | cd E2_resolution/code && python analyze_e2.py --e1-results ../../E1_arch/results --e2-results ../results --seeds 0,1,2 |
| E2 trained cells | E2_resolution/results/preds/E2_*.npz | python run_e2.py --workers 3 --device cuda --seeds 0,1,2 |
| E1b external cases | E1b_ext/results/{metrics,crossings,model_quality,aggregate}.csv, summary.md | python analyze_e1b.py --results-dir ../../E1b_ext/results |
| E1b split indices | E1b_ext/results/runs/E1b_darcy_max_seed*.json (cal_idx/test_idx/val_idx/fit_idx) | python run_e1b.py --workers 3 --device cuda |
| Variant column counts | E1_arch/code/prep_variants.py output; run json m field | python prep_variants.py --src ... --out ... |
| kappa_ideal values | E1_arch/code/femlib.py ideal_alpha_star; verified by test_smoke.py | python -c "import femlib as F; print(F.ideal_alpha_star(13), ...)" |
| dispY mechanism check | computed from E1_arch/results/preds/E1_A1_MLP_dispY_seed0.npz | local: python E1_arch/code/_verify_dispy.py |
| Figures | E1_arch/results/figures/, E2_resolution/results/figures/, E1b_ext/results/figures/ | analyze*.py |

Unit and consistency checks:
* local: python E1_arch/code/test_smoke.py (split determinism, pooling, one
  forward pass per architecture x target x resolution, conformal quantiles,
  crossing interpolation, ideal reference; all pass).
* E1 sanity: field marginal coverage 0.950-0.952 for all ten cells at alpha =
  0.05; direct QoI coverage 0.898-0.914 (target 0.90) for all ten cells.
* reconciliation with the lead's independent recomputation of the A1 psi cell:
  gap +21.41 pp, propagated coverage 0.6883, alpha* 0.01291, kappa 8.12 — the
  same values as model_quality.csv / crossings.csv (agree to the printed
  digits).

## 9. Reproduction

Remote (AutoDL):
  cd /root/autodl-tmp/fem/v3_experiments/E1_arch/code
  python run_all.py --experiment E1 --workers 4 --device cuda
  cd ../../E2_resolution/code && python run_e2.py --workers 3 --device cuda --seeds 0,1,2
  cd ../../E1b_ext/code && python run_e1b.py --workers 3 --device cuda
  cd ../../E1_arch/code && python analyze.py --results-dir ../results
  cd ../../E2_resolution/code && python analyze_e2.py --e1-results ../../E1_arch/results --e2-results ../results --seeds 0,1,2
  cd ../../E1_arch/code && python analyze_e1b.py --results-dir ../../E1b_ext/results

Local pull of small artefacts only (lead instruction):
  cd D:/Paper/FEM/04_prototype/v3_experiments/E1_arch/code
  python pull_results_parallel.py --remote-dir <remote results>/figures --local-dir <local>/figures --workers 3
and the five CSVs + summary.md by the same script against the results root.
