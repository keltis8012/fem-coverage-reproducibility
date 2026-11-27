# CMAME manuscript: reproducible release package

This directory contains the manuscript, figures, tables, analysis code, archived results, and audits for the paper

**Pooled constant-width field coverage does not transmit to peak quantities of finite-element surrogates**.

## Contents

- `manuscript/` — final manuscript sources and compiled PDFs, plus the source parts used by `merge.py`. **Excluded from the public Git repository.**
- `figures/` — the ten final main-text figures (PDF and PNG) and their source scripts.
- `tables/` — the supplementary tables; main-text tables are embedded in `manuscript/paper_v2.md`.
- `data/results/` — archived CSV/JSON/NPZ/log files used to produce every reported number.
- `code/prototype/` — experiment scripts that generated the archived results.
- `code/manuscript/` — figure generation, manuscript assembly, and numeric verification scripts.
- `audit/` — consistency, readability, figure/table, and numeric audits.
- `provenance/` — background notes used during study design.
- `MANIFEST.csv` — SHA-256 checksums for all packaged files.

**Public-repository scope.** The manuscript text, compiled manuscript PDF, LaTeX source, cover letter, and author-information files under `manuscript/` are deliberately excluded from the Git repository. The repository publishes the data, code, figures, tables, and verification record that support the paper, but not the paper text itself.

The source Mechanical MNIST dataset is **not** redistributed here. It must be obtained from its original public archive; all derived tables and per-seed prediction archives needed to reproduce the reported numbers are included.

## Large files

No single file exceeds GitHub's 100 MB hard limit, so Git LFS is not required. Binary artifacts are marked as binary in `.gitattributes`.

## Verification

See `REPRODUCE.md` and `CHECKS.md`.
