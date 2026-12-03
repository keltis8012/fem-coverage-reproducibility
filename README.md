# fem-coverage-reproducibility

Reproducibility archive for the manuscript on field-level conformal calibration and the
coverage of a scalar functional.

**Pooled constant-width field coverage does not transmit to peak quantities of
finite-element surrogates.**

The released package is under [`v3/`](v3/README.md) and is tagged `v3.0.2`.

| path | content |
|---|---|
| `v3/results/` | archived result tables (coverage curves, per-run metrics, crossing and bootstrap tables, decision tables) |
| `v3/figs/` | the 14 figures, as PDF and as PNG |
| `v3/tables/` | the table floats |
| `v3/code/` | analysis, table and figure generators, and the consistency checker `v3/code/verify.py` |
| `v3/numbers.tex` | every number quoted in the text, as macros |
| `v3/data/` | a 200-sample subset of the plate-with-hole finite-element dataset |
| `v3/MANIFEST_v3.csv` | SHA-256 checksums for the packaged files |

Reproduction steps are in [`v3/README.md`](v3/README.md). Every table and figure that the
manuscript contains is regenerated from `v3/results/`, and `v3/code/verify.py` checks the
reported summary values against the archived tables and exits with a non-zero status on
mismatch.

The manuscript text and the supplement are available from the corresponding author. The
source Mechanical MNIST dataset is not redistributed here; it must be obtained from its
original public archive.

## License

The code in `v3/code/` is released under the MIT license (see [`LICENSE`](LICENSE)). The
archived result tables, the figure files and the 200-sample finite-element subset in
`v3/results/`, `v3/figs/` and `v3/data/` are released under CC BY 4.0 (see
[`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt)). Neither covers the third-party datasets
cited in the paper, which remain under their own terms.
