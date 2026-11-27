"""Independent quick implementation for E-M1 and E-M5.

No project modules; writes CSVs under this audit directory.
"""
import csv
import math
from pathlib import Path

import numpy as np

BASE = Path(r'D:\Paper\FEM\04_prototype\results')
OUT = Path(r'D:\Paper\FEM\05_manuscript\audit\em_round')
GRID = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]
CASES = [
    ('psi', BASE / 'case_mnist', 'psi_seed{}.npz'),
    ('confined', BASE / 'case_variants', 'confined_seed{}.npz'),
    ('equibiaxial', BASE / 'case_variants', 'equibiaxial_seed{}.npz'),
    ('shear', BASE / 'case_variants', 'shear_seed{}.npz'),
    ('darcy', BASE / 'case_darcy', 'pred_seed{}.npz'),
]


def cpq(scores, alpha):
    s = np.sort(np.asarray(scores).ravel())
    k = int(math.ceil((len(s) + 1) * (1 - alpha)))
    return float('inf') if k > len(s) else float(s[k - 1])


def crossing(alphas, ps, target=0.90):
    for i in range(len(alphas) - 1):
        a1, a2 = alphas[i], alphas[i + 1]
        p1, p2 = ps[i], ps[i + 1]
        if (p1 - target) * (p2 - target) <= 0 and p1 != p2:
            t = (target - p1) / (p2 - p1)
            la = math.log(1 - a1) + t * (math.log(1 - a2) - math.log(1 - a1))
            return 1 - math.exp(la)
    return None


# ---------------- E-M1 standardized score ----------------
adaptive_rows = []
for name, folder, templ in CASES:
    per = {a: {'common': [], 'scaled': [], 'dir': []} for a in GRID}
    for seed in range(5):
        z = np.load(folder / templ.format(seed))
        mc, yc, mt, yt = [z[k].astype(np.float64) for k in ['mu_cal', 'Y_cal', 'mu_te', 'Y_te']]
        ec = yc - mc
        sigma = np.sqrt(np.mean(ec ** 2, axis=0)) + 1e-12
        yq_c, cq_c = yc.max(1), mc.max(1)
        yq_t, cq_t = yt.max(1), mt.max(1)
        for a in GRID:
            q_common = cpq(np.abs(ec), a)
            q_scaled = cpq(np.abs(ec) / sigma[None, :], a)
            lo_c, hi_c = mc - q_common, mc + q_common
            lo_s, hi_s = mt - q_scaled * sigma[None, :], mt + q_scaled * sigma[None, :]
            lo_t, hi_t = mt - q_common, mt + q_common
            cov_common = float(np.mean((yq_t >= lo_t.max(1)) & (yq_t <= hi_t.max(1))))
            cov_scaled = float(np.mean((yq_t >= lo_s.max(1)) & (yq_t <= hi_s.max(1))))
            q_dir = cpq(np.abs(yq_c - cq_c), 0.10)
            cov_dir = float(np.mean(np.abs(yq_t - cq_t) <= q_dir))
            per[a]['common'].append(cov_common)
            per[a]['scaled'].append(cov_scaled)
            per[a]['dir'].append(cov_dir)
    for a in GRID:
        d = float(np.mean(per[a]['dir']))
        adaptive_rows.append(dict(case=name, alpha=a, method='common_pooled',
                                  prop=float(np.mean(per[a]['common'])), direct=d,
                                  gap_pp=100 * (d - float(np.mean(per[a]['common'])))))
        adaptive_rows.append(dict(case=name, alpha=a, method='site_standardized',
                                  prop=float(np.mean(per[a]['scaled'])), direct=d,
                                  gap_pp=100 * (d - float(np.mean(per[a]['scaled'])))))
p = OUT / 'adaptive_scores_audit.csv'
with open(p, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(adaptive_rows[0])); w.writeheader(); w.writerows(adaptive_rows)
print('written', p)

# ---------------- E-M5 paired test-point bootstrap ----------------
B = 2000
rng = np.random.default_rng(20261127)
boot_rows = []
for name, folder, templ in CASES:
    covs_by_seed = {a: [] for a in GRID}
    dir_by_seed = []
    for seed in range(5):
        z = np.load(folder / templ.format(seed))
        mc, yc, mt, yt = [z[k].astype(np.float64) for k in ['mu_cal', 'Y_cal', 'mu_te', 'Y_te']]
        q_dir = cpq(np.abs(yc.max(1) - mc.max(1)), 0.10)
        dir_by_seed.append((np.abs(yt.max(1) - mt.max(1)) <= q_dir).astype(float))
        row = {}
        for a in GRID:
            q = cpq(np.abs(yc - mc), a)
            row[a] = ((yt.max(1) >= (mt - q).max(1)) & (yt.max(1) <= (mt + q).max(1))).astype(float)
        covs_by_seed['rows'] = covs_by_seed.get('rows', []) + [row]
    n = len(dir_by_seed[0])
    prop05 = np.mean([r[0.05] for r in covs_by_seed['rows']], axis=0)
    dir05 = np.mean(dir_by_seed, axis=0)
    gap05 = dir05 - prop05
    # paired bootstrap on test-point indices
    boot_prop, boot_dir, boot_gap = [], [], []
    for _ in range(B):
        idx = rng.integers(0, n, n)
        bp = float(np.mean(prop05[idx])); bd = float(np.mean(dir05[idx]))
        boot_prop.append(bp); boot_dir.append(bd); boot_gap.append(bd - bp)
    def ci(x):
        return [float(np.quantile(x, 0.025)), float(np.quantile(x, 0.975))]
    boot_rows.append(dict(case=name, n=n,
                          prop=float(np.mean(prop05)), prop_ci_lo=ci(boot_prop)[0], prop_ci_hi=ci(boot_prop)[1],
                          direct=float(np.mean(dir05)), gap_pp=100 * float(np.mean(gap05)),
                          gap_ci_lo=100 * ci(boot_gap)[0], gap_ci_hi=100 * ci(boot_gap)[1]))
p = OUT / 'bootstrap_coverage_audit.csv'
with open(p, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(boot_rows[0])); w.writeheader(); w.writerows(boot_rows)
print('written', p)
for r in boot_rows:
    print(r['case'], 'gap', round(r['gap_pp'], 2), 'CI', round(r['gap_ci_lo'], 2), round(r['gap_ci_hi'], 2))
