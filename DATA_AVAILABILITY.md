# Data availability statement

The source Mechanical MNIST dataset is public and is referenced in the manuscript. It is not redistributed in this repository because of its size.

This repository contains:

- all derived scalar tables used in the manuscript;
- all per-seed prediction archives needed for the reported figures and secondary analyses;
- bootstrap, adaptive-score, Darcy-fold, mechanism, local-index, and κ-threshold outputs;
- scripts that generated the archived results and the figures.

A compact `data/cache/fig1_examples.npz` contains only the input digit and displacement field used in Fig. 1; the full source dataset is not redistributed.

Exact correspondence between reported numbers and archived files is documented in `CHECKS.md` and the reports under `audit/`.
