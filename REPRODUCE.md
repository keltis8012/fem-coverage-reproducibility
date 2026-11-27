# Reproduction notes

## Environment

Core dependencies: `numpy`, `pandas`, `matplotlib`, `torch`, `scikit-learn`, `pyarrow`/`fastparquet` where required by the original data loaders. The archived scripts were run under Python 3.11/3.13 equivalents.

On Windows hosts where very large injected environment variables crash native extensions, use `code/prototype/pt_safe.py` as a wrapper.

## Verify reported numbers from archived results

From the package root:

```bash
cd figures/source
python verify_fig_data.py
# expected: 23/23 PASS, ALL_PASS

cd ../../code/manuscript
python verify_numbers.py
# expected: 71/71 PASS, 0 FAIL
```

These scripts use package-relative paths and the archived CSV/NPZ files under `data/results/`.

## Regenerate figures

```bash
cd figures/source
python make_figs.py
```

The figure scripts read `data/results/` and the compact `data/cache/fig1_examples.npz`. Outputs are written to `figures/source/out/`.

## Rebuild manuscript

A local, non-public `manuscript/` folder contains `manuscript.tex`, `paper_v2.md`, `elsarticle.cls`, `elsarticle-num.bst`, and `figs/` so the LaTeX source can be rebuilt locally. This folder is excluded from the public Git repository.

```bash
cd manuscript
pdflatex manuscript
pdflatex manuscript
pdflatex Supplementary_Tables
pdflatex Supplementary_Tables
```

## What is not rerun by default

- Full model training on the original Mechanical MNIST dataset.
- Download of the original public dataset.
- Regeneration of the large NPZ archives.

`code/prototype/` documents how those archives were generated; `CHECKS.md` records the traceability audit.
