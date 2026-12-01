# E1b external cases under the v3 protocol - automatic summary

All four cases are retrained from scratch with the E1 protocol (fixed split seed 0, training seeds 0-4 changing only initialisation/dropout/shuffling, MLP-256x2, Adam 1e-3, cosine annealing, batch 128, at most 300 epochs, early stopping patience 20, best validation weights). No archived v2 prediction is reused.

The three boundary variants share the Mechanical MNIST inputs and the 40k/20k/10k split of E1; their psi column count is recorded per run (11 for confined and shear, 13 for equibiaxial in the released archives). Darcy: split fit pool 6,000 / cal 2,000 / test 2,000, with 1,000 of the pool held out for early stopping (fit 5,000); alpha grid stops at 5e-4 because n_cal = 2,000 cannot support 1e-4.


## Table. External cases at the 95% field level (mean and s.d. over five seeds)

| Case | m | field cov | QoI | prop | direct | gap (pp) | width ratio | alpha* | kappa | level needed |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| confined | 11 | 0.9494 | max | 0.6951 | 0.8995 | +20.44 +- 0.36 | 0.55 | 0.0133 ± 0.0006 | 7.89 | 0.9867 |
| confined | 11 | 0.9494 | mean | 0.9944 | 0.8991 | -9.53 +- 0.46 | 2.23 | 0.1448 ± 0.0024 | 0.67 | 0.8552 |
| equibiaxial | 13 | 0.9512 | max | 0.6752 | 0.9030 | +22.78 +- 1.13 | 0.52 | 0.0119 ± 0.0005 | 8.78 | 0.9881 |
| equibiaxial | 13 | 0.9512 | mean | 0.9965 | 0.9040 | -9.25 +- 0.10 | 2.52 | 0.1837 ± 0.0792 | 0.52 | 0.8163 |
| shear | 11 | 0.9515 | max | 0.6971 | 0.9062 | +20.91 +- 0.81 | 0.57 | 0.0139 ± 0.0005 | 7.52 | 0.9861 |
| shear | 11 | 0.9515 | mean | 0.9969 | 0.9055 | -9.14 +- 0.15 | 2.27 | 0.1564 ± 0.0010 | 0.62 | 0.8436 |
| Darcy | 1024 | 0.9554 | max | 0.9084 | 0.9077 | -0.07 +- 0.62 | 1.00 | 0.0562 ± 0.0027 | 1.82 | 0.9438 |
| Darcy | 1024 | 0.9554 | p90 | 0.9221 | 0.9082 | -1.39 +- 0.78 | 1.19 | 0.0707 ± 0.0030 | 1.44 | 0.9293 |
| Darcy | 1024 | 0.9554 | mean | 0.9640 | 0.9114 | -5.26 +- 0.66 | 2.17 | 0.1500 ± 0.0075 | 0.65 | 0.8500 |


## Simultaneous coverage crossing and model quality

| Case | alpha_simul(0.90) | test RMSE (std) | R^2 | max sigma_j/sigma | best epoch |
|---|---:|---:|---:|---:|---:|
| confined | 0.013 ± 0.001 | 0.0281 | 0.9992 | 2.40 | 72.4 |
| equibiaxial | 0.012 ± 0.000 | 0.0193 | 0.9996 | 2.52 | 55.6 |
| shear | 0.014 ± 0.000 | 0.0246 | 0.9994 | 2.33 | 52.0 |
| Darcy | 0.012 ± 0.001 | 0.1539 | 0.9748 | 1.67 | 41.2 |


## Notes

- The propagated interval for a functional f is [f(mu - q), f(mu + q)]; for the 90th percentile this is the interval propagation used in v2, not an exact quantile of the conditional law.
- alpha* is interpolated per seed in (ln(1-alpha), ln p) on the extended grid; values above 0.10 indicate that the field interval already over-covers the functional.
- Every number is computed by code/analyze_e1b.py from results/preds/E1b_*.npz and results/runs/E1b_*.json.