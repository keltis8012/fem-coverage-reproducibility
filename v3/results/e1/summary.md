# E1 architecture family - automatic summary

Protocol: fixed split seed 0, cal 20,000 / fit 35,000 / val 5,000 / official test 10,000; Adam 1e-3, batch 128, cosine annealing, at most 300 epochs, early stopping patience 20, best validation weights restored. Five training seeds change initialisation, dropout and shuffling only.

gap_pp = 100 x (direct coverage at alpha_Q = 0.10 - propagated coverage); width_ratio = propagated width / direct width; kappa = ln(0.9)/ln(1-alpha*). alpha* is located on the extended grid [0.5 ... 1e-4] by per-seed interpolation in (ln(1-alpha), ln p); it is smaller than 0.10 when the field level must be tightened and larger than 0.10 when the field interval already over-covers the maximum.


## Table A. Model quality and coverage at the 95% field level (mean and s.d. over 5 seeds)

| Target | Surrogate | Params | test RMSE (std) | R^2 | max sigma_j/sigma | field cov | prop max | direct max | gap (pp) | width ratio |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dispY | MLP-256x2 | 468240 | 0.0407 | 0.9983 | 1.50 | 0.9517 | 1.0000 | 0.9084 | -9.99 +- 0.65 | 37.53 +- 5.05 |
| dispY | CNN | 96643 | 0.2294 | 0.9471 | 1.89 | 0.9506 | 1.0000 | 0.9057 | -9.14 +- 0.25 | 23.90 +- 6.33 |
| dispY | U-Net | 70433 | 0.2289 | 0.9474 | 1.89 | 0.9506 | 1.0000 | 0.9074 | -9.09 +- 0.18 | 26.23 +- 7.83 |
| dispY | FNO2d | 1239185 | 0.1137 | 0.9870 | 3.49 | 0.9503 | 0.9926 | 0.8982 | -9.24 +- 1.42 | 2.37 +- 0.28 |
| dispY | DeepONet | 65249 | 0.0609 | 0.9963 | 1.72 | 0.9508 | 1.0000 | 0.9137 | -9.36 +- 0.50 | 5.91 +- 0.39 |
| psi | MLP-256x2 | 270093 | 0.0252 | 0.9994 | 2.50 | 0.9507 | 0.6883 | 0.8991 | +21.41 +- 1.34 | 0.54 +- 0.00 |
| psi | CNN | 46528 | 0.0164 | 0.9997 | 2.47 | 0.9519 | 0.6877 | 0.9098 | +22.18 +- 0.28 | 0.55 +- 0.00 |
| psi | U-Net | 57326 | 0.0101 | 0.9999 | 2.44 | 0.9507 | 0.6828 | 0.9097 | +21.91 +- 0.48 | 0.55 +- 0.00 |
| psi | FNO2d | 1189070 | 0.0169 | 0.9997 | 2.50 | 0.9510 | 0.6935 | 0.9040 | +20.89 +- 0.37 | 0.55 +- 0.00 |
| psi | DeepONet | 65121 | 0.0151 | 0.9998 | 2.48 | 0.9520 | 0.6906 | 0.9046 | +21.56 +- 0.21 | 0.55 +- 0.00 |


## Table B. Crossing levels and tightening exponent (mean and s.d. over 5 seeds)

| Target | Surrogate | alpha* (max) | kappa (max) | level needed | alpha_simul(0.90) | ratio simul/QoI | p(prop, alpha=0.08) | p(prop, alpha=1e-4) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| dispY | MLP-256x2 | - | - | - | 0.001 ± 0.000 | - | 1.0000 | 1.0000 |
| dispY | CNN | - | - | - | 0.001 ± 0.000 | - | 1.0000 | 1.0000 |
| dispY | U-Net | - | - | - | 0.001 ± 0.000 | - | 1.0000 | 1.0000 |
| dispY | FNO2d | 0.2660 ± 0.0357 | 0.35 ± 0.05 | 0.7340 ± 0.0000 | 0.003 ± 0.000 | 0.0 ± 0.0 | 0.9844 | 1.0000 |
| dispY | DeepONet | - | - | - | 0.001 ± 0.000 | - | 1.0000 | 1.0000 |
| psi | MLP-256x2 | 0.0129 ± 0.0004 | 8.12 ± 0.28 | 0.9871 ± 0.0000 | 0.013 ± 0.000 | 1.0 ± 0.0 | 0.5612 | 0.9995 |
| psi | CNN | 0.0134 ± 0.0002 | 7.81 ± 0.14 | 0.9866 ± 0.0000 | 0.013 ± 0.000 | 1.0 ± 0.0 | 0.5633 | 0.9988 |
| psi | U-Net | 0.0125 ± 0.0008 | 8.41 ± 0.57 | 0.9875 ± 0.0000 | 0.012 ± 0.001 | 1.0 ± 0.0 | 0.5570 | 0.9988 |
| psi | FNO2d | 0.0140 ± 0.0005 | 7.48 ± 0.27 | 0.9860 ± 0.0000 | 0.014 ± 0.001 | 1.0 ± 0.0 | 0.5671 | 0.9991 |
| psi | DeepONet | 0.0132 ± 0.0003 | 7.95 ± 0.21 | 0.9868 ± 0.0000 | 0.013 ± 0.000 | 1.0 ± 0.0 | 0.5643 | 0.9987 |


## Table C. Mean functional at alpha = 0.05 (mean and s.d.)

| Target | Surrogate | prop mean | direct mean | gap mean (pp) | width ratio mean |
|---|---|---:|---:|---:|---:|
| dispY | MLP-256x2 | 0.9984 | 0.9058 | -9.26 +- 0.23 | 4.07 +- 0.06 |
| dispY | CNN | 1.0000 | 0.8966 | -10.34 +- 0.18 | 5.82 +- 0.05 |
| dispY | U-Net | 0.9999 | 0.8952 | -10.48 +- 0.20 | 5.78 +- 0.08 |
| dispY | FNO2d | 0.9878 | 0.9006 | -8.72 +- 0.55 | 4.14 +- 0.25 |
| dispY | DeepONet | 0.9997 | 0.9052 | -9.45 +- 0.23 | 5.68 +- 0.11 |
| psi | MLP-256x2 | 0.9958 | 0.9009 | -9.49 +- 0.28 | 2.36 +- 0.02 |
| psi | CNN | 0.9970 | 0.9087 | -8.83 +- 0.13 | 2.39 +- 0.02 |
| psi | U-Net | 0.9967 | 0.9030 | -9.37 +- 0.45 | 2.37 +- 0.07 |
| psi | FNO2d | 0.9926 | 0.9031 | -8.95 +- 0.35 | 2.35 +- 0.02 |
| psi | DeepONet | 0.9971 | 0.9076 | -8.95 +- 0.25 | 2.32 +- 0.05 |


## Table D. Optimisation outcome (mean and s.d.)

| Target | Surrogate | best epoch | epochs run | best val MSE | final train MSE | wall time (s) |
|---|---|---:|---:|---:|---:|---:|
| dispY | MLP-256x2 | 210.2 | 230.2 | 0.00169 | 0.00233 | 302.9 |
| dispY | CNN | 114.0 | 134.0 | 0.05316 | 0.05025 | 465.2 |
| dispY | U-Net | 119.6 | 139.6 | 0.05299 | 0.04967 | 322.7 |
| dispY | FNO2d | 88.2 | 108.2 | 0.01123 | 0.00242 | 487.4 |
| dispY | DeepONet | 291.8 | 300.0 | 0.00375 | 0.00347 | 899.0 |
| psi | MLP-256x2 | 61.2 | 81.2 | 0.00064 | 0.00040 | 179.4 |
| psi | CNN | 115.2 | 135.2 | 0.00028 | 0.00021 | 263.4 |
| psi | U-Net | 54.8 | 74.8 | 0.00011 | 0.00009 | 203.4 |
| psi | FNO2d | 79.0 | 99.0 | 0.00031 | 0.00002 | 461.0 |
| psi | DeepONet | 106.0 | 126.0 | 0.00024 | 0.00021 | 349.4 |


## Crossings per seed (alpha* for the maximum)

| Target | Surrogate | seed 0 | seed 1 | seed 2 | seed 3 | seed 4 |
|---|---|---|---|---|---|---|
| dispY | MLP-256x2 | none | none | none | none | none |
| dispY | CNN | none | none | none | none | none |
| dispY | U-Net | none | none | none | none | none |
| dispY | FNO2d | 0.2655 | 0.2189 | 0.3195 | 0.2623 | 0.264 |
| dispY | DeepONet | none | none | none | none | none |
| psi | MLP-256x2 | 0.01302 | 0.01238 | 0.01266 | 0.01356 | 0.01291 |
| psi | CNN | 0.01345 | 0.01356 | 0.01323 | 0.01307 | 0.01367 |
| psi | U-Net | 0.01306 | 0.01245 | 0.01162 | 0.0136 | 0.01177 |
| psi | FNO2d | 0.01426 | 0.01352 | 0.01352 | 0.014 | 0.01473 |
| psi | DeepONet | 0.01305 | 0.01309 | 0.01354 | 0.01347 | 0.0127 |


## Key findings (auto-generated; every number above has a CSV source)

- **psi | max, alpha=0.05**: gap ranges 20.89 to 22.18 pp over the five architectures; the sign is positive (5/5 positive).
- **dispY | max, alpha=0.05**: gap ranges -9.99 to -9.09 pp over the five architectures; the sign is negative (0/5 positive).

## Provenance

- Raw per-run predictions: results/preds/*.npz (mu_cal 20000 x m, mu_test 10000 x m, float32).
- Per-run training info: results/runs/*.json (history, best epoch, normalisation statistics).
- This file is produced by code/analyze.py from those artefacts only; no number is hand-entered.