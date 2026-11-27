# E-M3 Darcy 5-fold external test — summary

- Data: `darcy32.npz` X/Y = (10000, 1024); 5 folds, each fit=6000 / cal=2000 / test=2000, mutually disjoint; five test sets partition all 10000 samples.
- Seeds per fold: [0, 1]; model = MLP 512-512, 60 epochs (same as `case_darcy.py`); alpha grid = [0.08, 0.07, 0.06, 0.05, 0.04, 0.03, 0.02, 0.01, 0.005, 0.001, 0.0005, 0.0001]; direct conformal ALPHA_Q=0.1. No sample count is fabricated.
- 95% binomial half width: 2k test ≈ ±1.31pp; 10k pooled ≈ ±0.59pp.

## Crossing alpha* (max functional, gap_pp = 0)

| fold | seed | alpha* | bracket (hi, lo) |
|---|---|---|---|
| 0 | 0 | 0.05000 | (0.06, 0.05) |
| 0 | 1 | 0.04909 | (0.05, 0.04) |
| 1 | 0 | 0.05414 | (0.06, 0.05) |
| 1 | 1 | 0.05481 | (0.06, 0.05) |
| 2 | 0 | 0.04750 | (0.05, 0.04) |
| 2 | 1 | 0.05107 | (0.06, 0.05) |
| 3 | 0 | 0.04692 | (0.05, 0.04) |
| 3 | 1 | 0.04667 | (0.05, 0.04) |
| 4 | 0 | 0.05143 | (0.06, 0.05) |
| 4 | 1 | 0.05292 | (0.06, 0.05) |

Range over folds/seeds: **0.04667 – 0.05481** (mean 0.05046).

## Pooled 10k test — coverage at each alpha (max functional, seed 0)

| alpha | field cov | prop cov | direct cov | gap_pp | prop 95% hw(pp) |
|---|---|---|---|---|---|
| 0.08 | 0.9206 | 0.8562 | 0.9018 | +4.560 | ±0.69 |
| 0.07 | 0.9304 | 0.8715 | 0.9018 | +3.030 | ±0.66 |
| 0.06 | 0.9403 | 0.8876 | 0.9018 | +1.420 | ±0.62 |
| 0.05 | 0.9500 | 0.9019 | 0.9018 | -0.010 | ±0.58 |
| 0.04 | 0.9596 | 0.9157 | 0.9018 | -1.390 | ±0.54 |
| 0.03 | 0.9696 | 0.9309 | 0.9018 | -2.910 | ±0.50 |
| 0.02 | 0.9798 | 0.9459 | 0.9018 | -4.410 | ±0.44 |
| 0.01 | 0.9900 | 0.9657 | 0.9018 | -6.390 | ±0.36 |
| 0.005 | 0.9951 | 0.9785 | 0.9018 | -7.670 | ±0.28 |
| 0.001 | 0.9990 | 0.9928 | 0.9018 | -9.100 | ±0.17 |
| 0.0005 | 0.9995 | 0.9953 | 0.9018 | -9.350 | ±0.13 |
| 0.0001 | 0.9998 | 0.9985 | 0.9018 | -9.670 | ±0.08 |

Pooled crossing alpha* (seed 0): **0.05007**, bracket (0.06, 0.05).

## Pooled 10k test — coverage at each alpha (max functional, seed 1)

| alpha | field cov | prop cov | direct cov | gap_pp | prop 95% hw(pp) |
|---|---|---|---|---|---|
| 0.08 | 0.9210 | 0.8534 | 0.8987 | +4.530 | ±0.69 |
| 0.07 | 0.9307 | 0.8715 | 0.8987 | +2.720 | ±0.66 |
| 0.06 | 0.9403 | 0.8866 | 0.8987 | +1.210 | ±0.62 |
| 0.05 | 0.9500 | 0.8999 | 0.8987 | -0.120 | ±0.59 |
| 0.04 | 0.9596 | 0.9142 | 0.8987 | -1.550 | ±0.55 |
| 0.03 | 0.9695 | 0.9297 | 0.8987 | -3.100 | ±0.50 |
| 0.02 | 0.9796 | 0.9454 | 0.8987 | -4.670 | ±0.45 |
| 0.01 | 0.9897 | 0.9642 | 0.8987 | -6.550 | ±0.36 |
| 0.005 | 0.9948 | 0.9783 | 0.8987 | -7.960 | ±0.29 |
| 0.001 | 0.9988 | 0.9915 | 0.8987 | -9.280 | ±0.18 |
| 0.0005 | 0.9993 | 0.9947 | 0.8987 | -9.600 | ±0.14 |
| 0.0001 | 0.9998 | 0.9983 | 0.8987 | -9.960 | ±0.08 |

Pooled crossing alpha* (seed 1): **0.05090**, bracket (0.06, 0.05).

## Sign-flip check

| functional | flips / (fold×seed) |
|---|---|
| max | 10/10 |
| mean | 0/10 |
| p90 | 10/10 |

Gap>0 at alpha=0.08 and gap<0 at alpha=1e-4 means the propagated-vs-direct ordering flips within the grid.

## Conclusion

- Original 2k single-split reported crossing ≈0.050 with ±1.3pp noise. 10k 5-fold max crossing = 0.04667–0.05481 across folds/seeds, pooled 0.05007. **SUPPORTED**: the 0.050 crossing is reproduced within the finer grid resolution.
- Sign flip on the dense grid: **YES** for max (10/10 fold×seed); p90 listed above; mean never crosses (propagated coverage stays above direct across the grid).
