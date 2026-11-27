# -*- coding: utf-8 -*-
"""Build a clean, auditable GitHub release package for the CMAME manuscript."""
import csv
import hashlib
import shutil
from pathlib import Path

ROOT = Path(r"D:/Paper/FEM")
OUT = ROOT / "07_GitHub"
MAN = ROOT / "05_manuscript"
PROT = ROOT / "04_prototype"


def ensure_clean_dir(rel):
    p = OUT / rel
    if p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True, exist_ok=True)
    return p


def copy_one(src, dst_rel):
    src = Path(src)
    dst = OUT / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree(src, dst_rel):
    src = Path(src)
    dst = OUT / dst_rel
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# manuscript
ensure_clean_dir("manuscript")
for rel in [
    "paper_v2.md",
    "Latex/manuscript.tex",
    "Latex/manuscript.pdf",
    "Latex/Supplementary_Tables.tex",
    "Latex/Supplementary_Tables.pdf",
    "Latex/cover_letter.md",
    "Latex/highlights.txt",
    "Latex/README.md",
    "parts/title_abstract.md",
    "parts/methods_rewritten.md",
    "parts/results_fixed.md",
    "parts/intro_discussion.md",
    "parts/references.md",
    "parts/refs.bib",
]:
    src = MAN / rel
    if src.exists():
        copy_one(src, "manuscript/" + Path(rel).name if "/" in rel and not rel.startswith("parts/") else "manuscript/source/" + Path(rel).name)

# figures
copy_tree(MAN / "figures_v2" / "out", "figures")
ensure_clean_dir("figures/source")
for name in ["make_figs.py", "style.py", "data.py", "verify_fig_data.py", "FIGURE_SPEC.md", "preview.pdf", "preview.tex"]:
    src = MAN / "figures_v2" / name
    if src.exists():
        copy_one(src, "figures/source/" + name)

# tables and source markdown
ensure_clean_dir("tables")
for name in ["TABLE_INDEX.md"]:
    pass
copy_one(MAN / "Latex/Supplementary_Tables.tex", "tables/Supplementary_Tables.tex")
copy_one(MAN / "Latex/Supplementary_Tables.pdf", "tables/Supplementary_Tables.pdf")

# data: all archived results (CSV, NPZ, JSON, MD, logs) needed for verification
copy_tree(PROT / "results", "data/results")

# code
copy_tree(PROT / "code", "code/prototype")
ensure_clean_dir("code/manuscript")
for rel in ["merge.py", "Latex/build_tex.py", "figures_v2/make_figs.py",
            "figures_v2/style.py", "figures_v2/data.py", "figures_v2/verify_fig_data.py",
            "audit/verify_numbers.py", "audit/v2_conformance.py", "audit/style_scan.py"]:
    src = MAN / rel
    if src.exists():
        copy_one(src, "code/manuscript/" + Path(rel).name)

# audit reports (exclude third-party full-text extractions)
copy_tree(MAN / "audit", "audit")
third_party = OUT / "audit" / "_pdf_extract"
if third_party.exists():
    shutil.rmtree(third_party)

# remove temporary or backup artifacts copied with result directories
for junk in list((OUT / "data" / "results").rglob("*.bak")) + list((OUT / "code").rglob("__pycache__")):
    if junk.is_dir():
        shutil.rmtree(junk)
    elif junk.exists():
        junk.unlink()

# manuscript build dependencies
ensure_clean_dir("manuscript/figs")
for pdf in sorted((OUT / "figures").glob("fig*.pdf")):
    copy_one(pdf, "manuscript/figs/" + pdf.name)
for dep in ["elsarticle.cls", "elsarticle-num.bst"]:
    src = MAN / "Latex" / dep
    if src.exists():
        copy_one(src, "manuscript/" + dep)

# compact Fig.1 example arrays (avoid redistributing the full public dataset)
import numpy as np

ensure_clean_dir("data/cache")
img = np.load(PROT / "cache" / "mechmnist_img.npz")
disp = np.load(PROT / "cache" / "mechmnist_disp.npz")
np.savez_compressed(
    OUT / "data" / "cache" / "fig1_examples.npz",
    digit=img["test"][4958].reshape(28, 28),
    dispY=disp["y_test"][4958].reshape(28, 28),
)

# data availability / provenance
ensure_clean_dir("provenance")
for rel in ["FACTS.md", "benchmark_analysis.md", "journal_spec.md"]:
    src = MAN / rel
    if src.exists():
        copy_one(src, "provenance/" + Path(rel).name)

# manifest
manifest = []
for path in sorted(OUT.rglob("*")):
    if path.is_file() and path.name != "MANIFEST.csv":
        rel = path.relative_to(OUT).as_posix()
        manifest.append([rel, path.stat().st_size, sha256(path)])
with open(OUT / "MANIFEST.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["path", "bytes", "sha256"])
    w.writerows(manifest)

print("package files", len(manifest))
print("package bytes", sum(int(x[1]) for x in manifest))
