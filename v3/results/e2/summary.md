# E2 field-resolution sensitivity - automatic summary

Target: the vertical displacement channel of Mechanical MNIST step 12, block-mean pooled to 28x28 (m=784), 14x14 (m=196) or 7x7 (m=49) and retrained at that resolution (A1 and A2, five training seeds). Fixed split and training protocol identical to E1; the m=784 cells are the E1 dispY cells and are re-used rather than retrained.


## Table A. Resolution series of the displacement field (mean and s.d. over the seeds used)

| Surrogate | m | grid | field cov@.05 | prop max@.05 | simul@.05 | simul@1e-4 | gap (pp)@.05 | width ratio | alpha* (max) | kappa | alpha_simul(0.90) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MLP-256x2 | 784 | 28x28 | 0.9518 | 1.00000 | 0.0125 | 0.9939 | -9.57 +- 0.39 | 40.73 ± 3.55 | none | none | 0.0011 ± 0.0000 |
| MLP-256x2 | 196 | 14x14 | 0.9519 | 1.00000 | 0.1299 | 0.9971 | -9.89 +- 0.19 | 16.08 ± 1.47 | none | none | 0.0023 ± 0.0000 |
| MLP-256x2 | 49 | 7x7 | 0.9518 | 0.99997 | 0.4428 | 0.9986 | -9.73 +- 0.47 | 6.64 ± 0.01 | none | none | 0.0060 ± 0.0001 |
| CNN | 784 | 28x28 | 0.9506 | 1.00000 | 0.0006 | 0.9841 | -9.14 +- 0.29 | 21.54 ± 5.67 | none | none | 0.0007 ± 0.0000 |
| CNN | 196 | 14x14 | 0.9502 | 1.00000 | 0.0000 | 0.9864 | -9.38 +- 0.33 | 40.78 ± 2.48 | none | none | 0.0009 ± 0.0000 |
| CNN | 49 | 7x7 | 0.9501 | 1.00000 | 0.0745 | 0.9949 | -9.26 +- 0.10 | 17.85 ± 0.86 | none | none | 0.0025 ± 0.0000 |


## Table B. psi axis thinned from 13 to 7 loading steps (mean and s.d. over five seeds)

| Surrogate | Variant | m | prop max | gap (pp) | width ratio | alpha* | kappa |
|---|---|---:|---:|---:|---:|---:|---:|
| MLP-256x2 | psi13 | 13 | 0.6916 | +20.87 +- 1.07 | 0.54 +- 0.00 | 0.0127 ± 0.0003 | 8.26 ± 0.21 |
| MLP-256x2 | psi7_subsample | 7 | 0.7324 | +16.79 +- 0.57 | 0.60 +- 0.00 | 0.0165 ± 0.0003 | 6.33 ± 0.10 |
| MLP-256x2 | psi7_retrain | 7 | 0.7255 | +17.48 +- 0.58 | 0.60 +- 0.00 | 0.0160 ± 0.0002 | 6.54 ± 0.07 |
| CNN | psi13 | 13 | 0.6871 | +22.29 +- 0.31 | 0.55 +- 0.01 | 0.0134 ± 0.0002 | 7.80 ± 0.10 |
| CNN | psi7_subsample | 7 | 0.7311 | +17.89 +- 0.27 | 0.61 +- 0.00 | 0.0173 ± 0.0002 | 6.04 ± 0.07 |
| CNN | psi7_retrain | 7 | 0.7322 | +17.50 +- 0.14 | 0.61 +- 0.00 | 0.0174 ± 0.0005 | 6.02 ± 0.19 |
| U-Net | psi13 | 13 | 0.6811 | +22.11 +- 0.56 | 0.55 +- 0.00 | 0.0124 ± 0.0007 | 8.48 ± 0.51 |
| U-Net | psi7_subsample | 7 | 0.7267 | +17.54 +- 0.60 | 0.62 +- 0.00 | 0.0166 ± 0.0005 | 6.31 ± 0.18 |
| FNO2d | psi13 | 13 | 0.6929 | +20.76 +- 0.42 | 0.55 +- 0.00 | 0.0138 ± 0.0004 | 7.60 ± 0.23 |
| FNO2d | psi7_subsample | 7 | 0.7346 | +16.59 +- 0.43 | 0.60 +- 0.00 | 0.0175 ± 0.0004 | 5.96 ± 0.14 |
| DeepONet | psi13 | 13 | 0.6900 | +21.64 +- 0.14 | 0.55 +- 0.00 | 0.0132 ± 0.0003 | 7.92 ± 0.16 |
| DeepONet | psi7_subsample | 7 | 0.7342 | +17.22 +- 0.14 | 0.61 +- 0.00 | 0.0173 ± 0.0005 | 6.03 ± 0.16 |


## Notes

- alpha* is located on the extended level grid [0.5 ... 1e-4] by per-seed interpolation in (ln(1-alpha), ln p). 'none' means the propagated max coverage stays above 0.90 over the whole grid, i.e. the field interval over-covers the maximum at every level tested and no tightening exponent is defined.
- simul@a is the simultaneous (all-site) coverage at field level a. It decreases steeply with m, whereas the propagated maximum coverage stays near 1 for every resolution: the separation between the joint-coverage level and the QoI level is governed by m, while the over-coverage sign of the propagation gap is not.
- Every number in this file is computed by code/analyze_e2.py from results/preds/*.npz and results/runs/*.json.