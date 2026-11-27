# Verification and cross-check record

This file records the systematic verification performed before GitHub release.

## Verification design

Five independent audit lines were run against the packaged files:

1. **Text-number provenance** — every important number in the abstract, highlights, introduction, methods, results, discussion, and conclusion was mapped to a data file or deterministic derivation.
2. **Figure-data audit** — all 10 figures and 22 panels were checked against `data/results` and their generation scripts.
3. **Table-data audit** — every cell in main Tables 1–4 and Supplementary Tables S1–S4 was checked against archived data.
4. **Independent recomputation** — a separate agent recomputed headline values directly from CSV/NPZ without using the project's verification scripts.
5. **Package integrity audit** — file inventory, checksums, PDFs, stale files, paths, and GitHub-readiness were checked.

## Headline results

| Check | Result |
|---|---|
| Text-number provenance | All named headline numbers traceable; no numerical FAIL |
| Figure-data audit | 5 PASS / 4 PARTIAL / 1 FAIL before fixes; all blocking issues fixed |
| Table-data audit | 7 tables PASS; S1 κ column FAIL before fix; fixed |
| Independent recomputation | 8/8 key groups PASS |
| Package integrity | 20/20 sampled checksums PASS; 10/10 figure PDF/PNG pairs PASS; build blockers fixed |

## Issues found and fixed

1. **Supplementary Table S1 κ column** — Darcy max κ was 1.90, which mixed Darcy max with Darcy p90. The κ column is now the **median over five seeds**: `1.98, none, 1.83, 10.17, 13.69, 10.77`. The main text now says "case-level κ medians from 1.83 to 13.69".
2. **Figure 8 panel (a)** — q_pool and q_j were computed at the 0.90 quantile while the caption and panel (c) use the α=.05 / 0.95 field level. The script now uses the 0.95 quantile; the unexplained 2.0 reference line was removed.
3. **Figure 7 / Figure 9 captions** — bands were drawn as ±1 seed s.d. while captions said seed range. Captions now say seed s.d.
4. **Figure 3 / Figure 4** — the crossing line and κ band are now computed from `w6_seeds.csv` instead of being hard-coded.
5. **Package paths** — packaged verification scripts now resolve `data/results`, `data/cache`, and manuscript sources relative to the package root.
6. **Fig.1 cache** — instead of redistributing the full Mechanical MNIST cache, the package includes a compact `data/cache/fig1_examples.npz` containing only the two arrays used in Fig.1.
7. **Cleanup** — removed `w6_seed0.csv.bak`, `__pycache__`, and third-party full-text extractions from the package.
8. **Manifest** — regenerated after cleanup to include all release files and SHA-256 checksums.

## Final regression commands

From package root:

```bash
cd figures/source
python verify_fig_data.py
# expected: 23/23 PASS, ALL_PASS

cd ../../code/manuscript
python verify_numbers.py
# expected: 71/71 PASS, 0 FAIL
```

Final compiled artifacts:

- `manuscript/manuscript.pdf` — 40 pages, 10 figures, 4 tables, 0 undefined references.
- `manuscript/Supplementary_Tables.pdf` — 2 pages, S1–S4.
- `tables/Supplementary_Tables.pdf` — identical copy.

## Known limitations

- The manuscript text, compiled manuscript PDF, LaTeX source, cover letter, and author-information files are deliberately excluded from the public Git repository.
- Full Mechanical MNIST source data are not redistributed; all derived results needed for the manuscript are included.
- `code/prototype/` scripts are archived in their original experimental form and assume the original data layout. Portable verification is provided by `figures/source/` and `code/manuscript/`.
- Repository size is about 507 MB; no single file exceeds GitHub's 100 MB hard limit, so Git LFS is not required. Binary files are marked as binary in `.gitattributes`.
- Submission placeholders remain in the manuscript and cover letter and must be replaced at acceptance/submission.
