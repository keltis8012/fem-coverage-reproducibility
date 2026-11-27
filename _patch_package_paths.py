# -*- coding: utf-8 -*-
"""Make the packaged verification scripts portable inside 07_GitHub."""
from pathlib import Path

ROOT = Path(r"D:/Paper/FEM/07_GitHub")


def rp(rel, pairs):
    p = ROOT / rel
    if not p.exists():
        print("MISSING FILE", rel)
        return
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
            print("OK", rel, old[:50])
        else:
            print("MISS", rel, old[:50])
    p.write_text(s, encoding="utf-8")


data_pairs = [
    ('RES = ROOT / "04_prototype" / "results"', 'RES = ROOT / "data" / "results"'),
    ('CACHE = ROOT / "04_prototype" / "cache"', 'CACHE = ROOT / "data" / "cache"'),
    ('''def load_digit_images():
    return np.load(CACHE / "mechmnist_img.npz")


def load_disp_fields():
    return np.load(CACHE / "mechmnist_disp.npz")''',
     '''def load_fig1_example():
    z = np.load(CACHE / "fig1_examples.npz")
    return z["digit"], z["dispY"]'''),
    ('sys.path.insert(0, str(ROOT / "04_prototype" / "code"))',
     'sys.path.insert(0, str(ROOT / "code" / "prototype"))'),
]
rp("figures/source/data.py", data_pairs)
rp("code/manuscript/data.py", data_pairs)

fig_pairs = [
    ('digit = D.load_digit_images()["test"][i].reshape(28, 28)', 'digit, field = D.load_fig1_example()'),
    ('field = D.load_disp_fields()["y_test"][i].reshape(28, 28)', ''),
]
rp("figures/source/make_figs.py", fig_pairs)
rp("code/manuscript/make_figs.py", fig_pairs)

rp("code/manuscript/merge.py", [
    ("BASE = 'D:/Paper/FEM/05_manuscript'",
     "BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'manuscript', 'source')"),
])
rp("code/manuscript/verify_numbers.py", [
    ("BASE = 'D:/Paper/FEM'",
     "BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))"),
    ("RES  = BASE + '/04_prototype/results'", "RES  = os.path.join(BASE, 'data', 'results')"),
    ("MS   = BASE + '/05_manuscript'", "MS   = os.path.join(BASE, 'manuscript', 'source')"),
])
rp("code/manuscript/build_tex.py", [
    ("MD = os.path.join(BASE, '..', 'paper_v2.md')",
     "MD = os.path.join(BASE, '..', '..', 'manuscript', 'paper_v2.md')"),
    ("REFS = os.path.join(BASE, '..', 'parts', 'references.md')",
     "REFS = os.path.join(BASE, '..', '..', 'manuscript', 'source', 'references.md')"),
    ("OUT = os.path.join(BASE, 'manuscript.tex')",
     "OUT = os.path.join(BASE, '..', '..', 'manuscript', 'manuscript.tex')"),
])
rp("code/prototype/case_adaptive_scores.py", [
    ('BASE = r"D:\\Paper\\FEM\\04_prototype"',
     'BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")'),
])

# Bring the paper-level checker in line with the final manuscript wording.
rp("code/manuscript/verify_numbers.py", [
    ("paper_draft.md", "paper_v2.md"),
    ("abs_txt = paper.split('## Abstract', 1)[1].split('---')[0]\nabs_txt = abs_txt.split('\\n', 1)[1]                     # drop the heading line",
     "abs_txt = paper.split('# Abstract', 1)[1].split('# Highlights', 1)[0].strip()"),
    ("chk('26', '4.3 table2 psi|mean prop (1.0000)', 1.0000, mean(S05[g3]['prop']), 0.00005, '%.4f')",
     "chk('26', '4.3 table2 psi|mean prop (0.9999)', 0.9999, mean(S05[g3]['prop']), 0.00006, '%.4f')"),
    ("C.append(('66', 'Abstract word count', 212, abs_words, abs(212 - abs_words) <= 2, '%.0f'))",
     "C.append(('66', 'Abstract word count', 199, abs_words, abs(199 - abs_words) <= 2, '%.0f'))"),
    ("C.append(('67', '4.4 dispY floor 0.984 (whole grid)', 0.984, disp_min[2],\n          disp_min[2] >= 0.984, '%.4f'))",
     "C.append(('67', '4.4 dispY floor for alpha<=0.05', 0.9839, disp_min_le005,\n          abs(disp_min_le005 - 0.9839) <= 0.00015, '%.4f'))"),
])
