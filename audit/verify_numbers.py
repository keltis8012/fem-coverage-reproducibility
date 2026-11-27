# -*- coding: utf-8 -*-
"""Independent numeric audit of 05_manuscript/paper_draft.md.

Every coverage / gap / width / kappa number is recomputed from the raw per-seed
CSVs (w6_seed0..4.csv).  w6_seeds.csv and w6_final.csv are treated as *claims*
to be cross-checked, never as truth.  Nothing here writes to the data files.

Run:  D:/install/anaconda/envs/uqbench/python.exe verify_numbers.py
"""
import csv, math, os, re, statistics as st

BASE = 'D:/Paper/FEM'
RES  = BASE + '/04_prototype/results'
MS   = BASE + '/05_manuscript'
N    = 10000
AQ   = 0.10
TGT  = 1.0 - AQ

def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))

def fl(x):
    try:
        v = float(x)
        return None if (v != v) else v
    except Exception:
        return None

def mean(v):
    return sum(v) / len(v)

def sd(v):
    return st.stdev(v) if len(v) > 1 else 0.0

# ------------------------------------------------------------------ load seeds
seeds = {}
for s in range(5):
    d = {}
    for r in rd(f'{RES}/w6_seed{s}.csv'):
        d[(r['dataset'].replace('mechmnist_', ''), r['functional_type'],
           fl(r['alpha_field']))] = r
    seeds[s] = d

GROUPS = [('psi', 'max'), ('dispY', 'max'), ('psi', 'integral'), ('dispY', 'integral')]
ALPHAS = [0.08, 0.06, 0.05, 0.01, 0.001, 5e-4, 1e-4]

def cell(s, g, a, col):
    return fl(seeds[s][(g[0], g[1], a)][col])

# ------------------------------------------------------- per-seed width ratio
def width_ratio(s, g, a):
    r = seeds[s][(g[0], g[1], a)]
    wp, qd = fl(r['width_qoi']), fl(r['q_qoi_direct'])
    return wp / (2.0 * qd) if (wp and qd) else None

# ------------------------------------------------------------------- alpha*
def crossing(pairs, target=TGT):
    """pairs: [(alpha, p)]; log-linear interpolation in (ln(1-a), ln p)."""
    pts = sorted(pairs)
    for (a1, p1), (a2, p2) in zip(pts, pts[1:]):
        if (p1 - target) * (p2 - target) <= 0 and p1 != p2 and p1 > 0 and p2 > 0:
            x1, x2 = math.log(1 - a1), math.log(1 - a2)
            y1, y2 = math.log(p1), math.log(p2)
            t = (math.log(target) - y1) / (y2 - y1)
            return 1 - math.exp(x1 + t * (x2 - x1))
    return None

astar = {}
for s in range(5):
    pairs = [(a, cell(s, ('psi', 'max'), a, 'cov_qoi_propagated')) for a in ALPHAS]
    astar[s] = crossing(pairs)
kappa = {s: math.log(1 - AQ) / math.log(1 - astar[s]) for s in range(5)}

# ------------------------------------------------------------ group statistics
def gstats(g, a, kind):
    prop, dire, gap, wr = [], [], [], []
    for s in range(5):
        p = cell(s, g, a, 'cov_qoi_propagated')
        d = cell(s, g, a, 'cov_qoi_direct')
        prop.append(p); dire.append(d); gap.append(100 * (d - p))
        if kind == 'w':
            wr.append(width_ratio(s, g, a))
    if kind == 'w':
        return dict(prop=prop, direct=dire, gap=gap, w=wr)
    return dict(prop=prop, direct=dire, gap=gap)

S05 = {g: gstats(g, 0.05, 'w') for g in GROUPS}
S4  = {g: gstats(g, 1e-4, 'w') for g in GROUPS}

# --------------------------------------------------- field-level calibration
fld05 = {ds: [cell(s, (ds, 'max'), 0.05, 'marginal_cov_after_calib') for s in range(5)]
         for ds in ('psi', 'dispY')}

# 7-level calibration table: seed 0 only (w6_final == w6_seed0)
cal_tab = {}
for ds in ('psi', 'dispY'):
    cal_tab[ds] = [(1 - a, cell(0, (ds, 'max'), a, 'marginal_cov_after_calib')) for a in ALPHAS]

# ------------------------------------------------------------------ m_eff grid
meff = []
for a in ALPHAS:
    p = cell(0, ('psi', 'max'), a, 'cov_qoi_propagated')
    if 0 < p < 0.999:
        m = math.log(p) / math.log(1 - a)
        se_p = math.sqrt(p * (1 - p) / N)
        se_m = se_p / (p * abs(math.log(1 - a)))
        meff.append((a, p, m, 2 * se_m))
meff_vals = [m for _, _, m, _ in meff]
meff_ratio = max(meff_vals) / min(meff_vals)
meff_overlap = True
for i in range(len(meff)):
    for j in range(i + 1, len(meff)):
        lo1, hi1 = meff[i][2] - meff[i][3], meff[i][2] + meff[i][3]
        lo2, hi2 = meff[j][2] - meff[j][3], meff[j][2] + meff[j][3]
        if hi1 < lo2 or hi2 < lo1:
            meff_overlap = False

# ------------------------------------------------- simultaneous 0.90 crossing
sim = {}
for s in range(5):
    pairs = [(a, cell(s, ('dispY', 'max'), a, 'cov_simultaneous_allpix')) for a in ALPHAS]
    sim[s] = crossing(pairs)

def cross_linear(pairs, target=TGT):
    pts = sorted(pairs)
    for (a1, p1), (a2, p2) in zip(pts, pts[1:]):
        if (p1 - target) * (p2 - target) <= 0 and p1 != p2:
            return a1 + (a2 - a1) * (target - p1) / (p2 - p1)
    return None

sim_lin = cross_linear([(a, cell(0, ('dispY', 'max'), a, 'cov_simultaneous_allpix')) for a in ALPHAS])

# ----------------------------------------------------------- other diagnostics
disp_prop_all = [(s, a, cell(s, ('dispY', 'max'), a, 'cov_qoi_propagated'))
                 for s in range(5) for a in ALPHAS]
disp_min = min(disp_prop_all, key=lambda t: t[2])
disp_min_per_alpha = {a: min(cell(s, ('dispY', 'max'), a, 'cov_qoi_propagated') for s in range(5))
                      for a in ALPHAS}
disp_min_le005 = min(cell(s, ('dispY', 'max'), a, 'cov_qoi_propagated')
                     for s in range(5) for a in ALPHAS if a <= 0.05)

# simultaneity == propagation on the monotone psi axis
psi_sim_ident = max(abs(cell(s, ('psi', 'max'), a, 'cov_simultaneous_allpix')
                        - cell(s, ('psi', 'max'), a, 'cov_qoi_propagated'))
                    for s in range(5) for a in ALPHAS)
psi_prop_max = max(cell(s, ('psi', 'max'), 0.05, 'cov_qoi_propagated') for s in range(5))

# calibration error at alpha <= 1e-3, all seeds, both models
cal_err_low = 100 * max(abs(cell(s, (ds, 'max'), a, 'marginal_cov_after_calib') - (1 - a))
                        for s in range(5) for ds in ('psi', 'dispY')
                        for a in (0.001, 5e-4, 1e-4))
# calibration error over the whole grid, all seeds (stronger reading of "0.23 pp")
cal_dev_all = 100 * max(abs(cell(s, (ds, 'max'), a, 'marginal_cov_after_calib') - (1 - a))
                        for s in range(5) for ds in ('psi', 'dispY') for a in ALPHAS)
cal_lvl5 = {ds: [(1 - a, mean([cell(s, (ds, 'max'), a, 'marginal_cov_after_calib') for s in range(5)]),
                  sd([cell(s, (ds, 'max'), a, 'marginal_cov_after_calib') for s in range(5)]))
                 for a in ALPHAS] for ds in ('psi', 'dispY')}
seed3_p01 = cell(3, ('psi', 'max'), 0.01, 'cov_qoi_propagated')
se_gap_disp = math.sqrt(0.987 * 0.013 / N + 0.9 * 0.1 / N)

qoi_at_008 = [cell(s, ('dispY', 'max'), 0.08, 'cov_qoi_propagated') for s in range(5)]

# direct CP must not depend on the field level
direct_spread = {}
for s in range(5):
    for g in GROUPS:
        v = [cell(s, g, a, 'cov_qoi_direct') for a in ALPHAS]
        direct_spread[(s, g)] = max(v) - min(v)

# gap arithmetic inside each raw row
gap_resid = max(abs(fl(seeds[s][(g[0], g[1], a)]['gap_pp'])
                   - 100 * (cell(s, g, a, 'cov_qoi_direct') - cell(s, g, a, 'cov_qoi_propagated')))
                for s in range(5) for g in GROUPS for a in ALPHAS)

# ------------------------------------------------------------- statistics
z = 1.959963985
ci90 = z * math.sqrt(0.9 * 0.1 / N) * 100          # pp, single rate
def n_group(p1, p2, power=0.8):
    pbar = (p1 + p2) / 2
    zb = 0.8416212336
    return ((z * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
            / (p1 - p2) ** 2)
n_9091 = n_group(0.90, 0.91)
n_9092 = n_group(0.90, 0.92)

# ---------------------------------------------------------------- paper text
paper = open(MS + '/paper_draft.md', encoding='utf-8').read()
abs_txt = paper.split('## Abstract', 1)[1].split('---')[0]
abs_txt = abs_txt.split('\n', 1)[1]                     # drop the heading line
abs_words = len(abs_txt.split())

BANNED = ['0.5741', '2.05', '2.19', '0.047', '21.28', '83×', '11.10',
          '5.99e-4', '9.01e-3', '12,800', 'validated', 'for the first time', 'novel']
hits = []
for b in BANNED:
    for m in re.finditer(re.escape(b), paper, flags=re.I):
        ln = paper[:m.start()].count('\n') + 1
        hits.append((b, ln))

# ---------------------------------------------------------------- output
def p(*a):
    print(*a)

p('=' * 78)
p('RAW PER-SEED RECOMPUTATION')
p('=' * 78)
p(f'n_test={N}  alpha_Q={AQ}  seeds=0..4')
p('\n-- field marginal coverage @ alpha=0.05 (per seed) --')
for ds in ('psi', 'dispY'):
    p(f'  {ds:6s} {["%.6f" % v for v in fld05[ds]]}  mean={mean(fld05[ds]):.6f} sd={sd(fld05[ds]):.6f}')

p('\n-- group table @ alpha=0.05 (mean +- sd over 5 seeds) --')
p(f'{"group":16s} {"prop":>16s} {"direct":>16s} {"gap_pp":>16s} {"width_ratio":>16s}')
for g, name in zip(GROUPS, ['psi|max', 'dispY|max', 'psi|mean', 'dispY|mean']):
    s = S05[g]
    p(f'{name:16s} {mean(s["prop"]):8.5f}+-{sd(s["prop"]):.5f} '
      f'{mean(s["direct"]):8.5f}+-{sd(s["direct"]):.4f} '
      f'{mean(s["gap"]):+8.3f}+-{sd(s["gap"]):.2f} '
      f'{mean(s["w"]):8.3f}+-{sd(s["w"]):.3f}')

p('\n-- width ratio @ alpha=1e-4 --')
for g, name in zip(GROUPS, ['psi|max', 'dispY|max', 'psi|mean', 'dispY|mean']):
    s = S4[g]
    p(f'  {name:12s} {mean(s["w"]):6.2f} +- {sd(s["w"]):.2f}')

p('\n-- alpha* and kappa per seed (psi|max) --')
for s in range(5):
    p(f'  seed{s}: alpha*={astar[s]:.7f}  kappa={kappa[s]:.4f}')
p(f'  mean alpha*={mean(list(astar.values())):.8f} sd={sd(list(astar.values())):.8f}')
p(f'  mean kappa ={mean(list(kappa.values())):.4f} sd={sd(list(kappa.values())):.4f}')

p('\n-- derived quantities --')
p(f'  0.9/alpha*_mean            = {AQ / mean(list(astar.values())):.4f}  '
  f'(kappa first-order, deviation {abs(AQ/mean(list(astar.values())) - mean(list(kappa.values())))/mean(list(kappa.values()))*100:.2f}%)')
p(f'  field level 1-alpha*_mean  = {100*(1-mean(list(astar.values()))):.3f}%')
p(f'  alpha tightening 0.05/a*   = {0.05/mean(list(astar.values())):.3f}x')
p(f'  simultaneous alpha @0.90 (log-interp, seed0) = {sim[0]:.3e}')
p(f'  simultaneous alpha @0.90 (lin-interp, seed0) = {sim_lin:.3e}')
p(f'  simultaneous alpha @0.90 per seed            = {[f"{sim[s]:.2e}" for s in range(5)]}')
p(f'  orders 0.08 / sim_alpha                      = {math.log10(0.08/sim[0]):.2f}')
p(f'  dispY|max QoI prop @0.08 per seed = {[f"{v:.4f}" for v in qoi_at_008]} mean={mean(qoi_at_008):.4f}')
p(f'  dispY|max min prop over seedsxalphas = {disp_min[2]:.4f} (seed {disp_min[0]}, alpha {disp_min[1]})')
p('  dispY|max min prop per alpha: ' +
  ', '.join(f'a={a:g}:{v:.4f}' for a, v in disp_min_per_alpha.items()))
p(f'  dispY|max floor for alpha<=0.05 = {disp_min_le005:.4f}')
p(f'  calibration error at a<=1e-3 (all seeds, both models) = {cal_err_low:.3f} pp')
p(f'  calibration error over full grid, all seeds            = {cal_dev_all:.3f} pp (seed-0 only = 0.228)')
p('  5-seed marginal coverage by level:')
for ds in ('psi', 'dispY'):
    p('    ' + ds.ljust(6) + ' ' + '  '.join(f'{n:.4f}:{m:.4f}+-{s:.4f}' for n, m, s in cal_lvl5[ds]))
p(f'  seed3 psi|max p @alpha=0.01 = {seed3_p01:.4f} (crossing sits between 0.05 and 0.01)')
p(f'  two-rate SE for 0.987 vs 0.900 = {se_gap_disp*100:.3f} pp; 8.73/that = {8.732/(se_gap_disp*100):.1f}x')
p(f'  psi|max prop max over seeds @0.05 = {psi_prop_max:.4f}')
p(f'  |simul - prop| on psi axis (max over seeds/alphas) = {psi_sim_ident:.2e}')

p('\n-- m_eff grid (psi|max, seed0, p<0.999) --')
for a, pp, m, e in meff:
    p(f'  alpha={a:<7g} p={pp:.4f} m_eff={m:7.3f} 2SE={e:.3f} -> [{m-e:.3f},{m+e:.3f}]')
p(f'  range {min(meff_vals):.3f}..{max(meff_vals):.3f}  ratio={meff_ratio:.4f}  all-2SE-overlap={meff_overlap}')

p('\n-- internal arithmetic --')
p(f'  max |gap_pp - 100(direct-prop)| over 140 raw cells = {gap_resid:.3e}')
p(f'  max spread of cov_qoi_direct over alpha grid (per seed/group) = {max(direct_spread.values()):.3e}')
p(f'  direct values @0.05: {[round(mean(S05[g]["direct"]),4) for g in GROUPS]} '
  f'spread={100*(max(mean(S05[g]["direct"]) for g in GROUPS)-min(mean(S05[g]["direct"]) for g in GROUPS)):.2f} pp')
p(f'  |gap|/0.6 min = {min(abs(mean(S05[g]["gap"])) for g in GROUPS)/ci90:.1f}')
p(f'  binom half-width @90%, n=10000 = {ci90:.2f} pp')
p(f'  n/group 90 vs 91 = {n_9091:.0f};  90 vs 92 = {n_9092:.0f}')
p(f'  abstract word count = {abs_words}')

p('\n-- banned-value scan --')
p('  0 hits' if not hits else '\n'.join(f'  HIT {b!r} line {ln}' for b, ln in hits))

p('\n' + '=' * 78)
p('CLAIM-BY-CLAIM CHECK')
p('=' * 78)
# (id, location, claim_value, recomputed, abs_tol, unit)
C = []
def chk(i, loc, claim, val, tol, fmt='%.4f'):
    ok = (val is not None and abs(claim - val) <= tol)
    C.append((i, loc, claim, val, ok, fmt))

g1, g2, g3, g4 = GROUPS
chk('01', 'Abstract / H1 / P5 / 4.3', 55.3, 100 * mean(S05[g1]['prop']), 0.05, '%.2f')
chk('02', 'Abstract', 90.2, 100 * mean(S05[g1]['direct']), 0.05, '%.2f')
chk('03', 'Abstract / 4.3 / AppA', 34.9, mean(S05[g1]['gap']), 0.05, '%.2f')
chk('04', 'Abstract', 2.0, sd(S05[g1]['gap']), 0.05, '%.2f')
chk('05', 'Abstract / H2', 8.7, -mean(S05[g2]['gap']), 0.05, '%.2f')
chk('06', 'Abstract / H3', 99.1, 100 * (1 - mean(list(astar.values()))), 0.05, '%.2f')
chk('07', 'Abstract / H3', 5.4, 0.05 / mean(list(astar.values())), 0.05, '%.2f')
chk('08', 'Abstract / H4', 40.0, 100 * (1 - mean(S05[g1]['w'])), 0.6, '%.1f')
chk('09', 'Abstract / 4.5', 0.60, mean(S05[g1]['w']), 0.005, '%.3f')
chk('10', 'Abstract / H5 / 4.6', 2.0, math.log10(0.08 / sim[0]), 0.15, '%.2f')
chk('11', 'P5', 98.7, 100 * mean(S05[g2]['prop']), 0.05, '%.2f')
chk('12', 'P5 min width max-fn (excl. failing row)', 1.8,
    min(mean(S05[g2]['w']), mean(S4[g1]['w']), mean(S4[g2]['w'])), 0.03, '%.2f')
chk('13', 'P5 max width max-fn', 7.7, max(mean(S4[g1]['w']), mean(S4[g2]['w'])), 0.05, '%.2f')
chk('14', 'P5 min width mean-fn', 3.0, min(mean(S05[g3]['w']), mean(S05[g4]['w'])), 0.02, '%.2f')
chk('15', 'P5 max width mean-fn', 14.7, max(mean(S4[g3]['w']), mean(S4[g4]['w'])), 0.05, '%.2f')
chk('16', '4.2 field cov @0.05 (psi)', 0.9502, mean(fld05['psi']), 0.00005, '%.4f')
chk('17', '4.2 field cov sd (psi)', 0.0008, sd(fld05['psi']), 0.00006, '%.4f')
chk('18', '4.2 worst calibration dev (pp)', 0.23, 100 * max(abs(n - e) for ds in cal_tab
    for n, e in cal_tab[ds]), 0.005, '%.2f')
chk('19', '4.3 psi|max direct', 0.902, mean(S05[g1]['direct']), 0.001, '%.3f')
chk('20', '4.3 psi|max direct sd', 0.003, sd(S05[g1]['direct']), 0.0006, '%.3f')
chk('21', '4.3 dispY|max direct', 0.900, mean(S05[g2]['direct']), 0.001, '%.3f')
chk('22', '4.3 psi|mean direct', 0.901, mean(S05[g3]['direct']), 0.001, '%.3f')
chk('23', '4.3 dispY|mean direct', 0.903, mean(S05[g4]['direct']), 0.001, '%.3f')
chk('24', '4.3 psi|mean gap', -9.9, mean(S05[g3]['gap']), 0.06, '%.2f')
chk('25', '4.3 dispY|mean gap', -9.4, mean(S05[g4]['gap']), 0.06, '%.2f')
chk('26', '4.3 table2 psi|mean prop (1.0000)', 1.0000, mean(S05[g3]['prop']), 0.00005, '%.4f')
C.append(('26b', 'AppA psi|mean prop (0.9999)', 0.9999, mean(S05[g3]['prop']),
          abs(0.9999 - mean(S05[g3]['prop'])) <= 0.00005, '%.4f'))
chk('27', '4.3 dispY|mean prop', 0.9976, mean(S05[g4]['prop']), 0.00006, '%.4f')
chk('28', '4.3 direct agreement (pp)', 0.4, 100 * (max(mean(S05[g]['direct']) for g in GROUPS)
    - min(mean(S05[g]['direct']) for g in GROUPS)), 0.06, '%.2f')
C.append(('29', '4.3 gap margin x0.6pp (>=14)', 14.0,
          min(abs(mean(S05[g]['gap'])) for g in GROUPS) / ci90,
          min(abs(mean(S05[g]['gap'])) for g in GROUPS) / ci90 >= 14.0, '%.1f'))
chk('30', '3.2 / 4.3 n for 90 vs 91', 13500, n_9091, 10, '%.0f')
chk('31', '3.2 / 4.1 half-width pp', 0.6, ci90, 0.02, '%.2f')
chk('32', '4.4 alpha*', 9.3e-3, mean(list(astar.values())), 0.02e-3, '%.2e')
chk('33', '4.4 alpha* sd', 0.5e-3, sd(list(astar.values())), 0.06e-3, '%.2e')
chk('34', '4.4 kappa', 11.3, mean(list(kappa.values())), 0.05, '%.2f')
chk('35', '4.4 kappa sd', 0.7, sd(list(kappa.values())), 0.05, '%.2f')
chk('36', '4.4 kappa first-order dev %', 5.0, abs(AQ / mean(list(astar.values()))
    - mean(list(kappa.values()))) / mean(list(kappa.values())) * 100, 0.2, '%.2f')
chk('37', '4.4 m_eff min', 10.4, min(meff_vals), 0.05, '%.2f')
chk('38', '4.4 m_eff max', 11.4, max(meff_vals), 0.05, '%.2f')
chk('39', '4.4 m_eff ratio', 1.09, meff_ratio, 0.006, '%.3f')
chk('40', '4.5 psi|max w@0.05', 0.60, mean(S05[g1]['w']), 0.006, '%.3f')
chk('41', '4.5 psi|max w@0.05 sd', 0.02, sd(S05[g1]['w']), 0.005, '%.3f')
chk('42', '4.5 psi|max w@1e-4', 2.01, mean(S4[g1]['w']), 0.006, '%.3f')
chk('43', '4.5 dispY|max w@0.05', 1.77, mean(S05[g2]['w']), 0.006, '%.3f')
chk('44', '4.5 dispY|max w@1e-4', 7.7, mean(S4[g2]['w']), 0.06, '%.2f')
chk('45', '4.5 psi|mean w@0.05', 4.40, mean(S05[g3]['w']), 0.006, '%.3f')
chk('46', '4.5 psi|mean w@1e-4', 14.7, mean(S4[g3]['w']), 0.06, '%.2f')
chk('47', '4.5 dispY|mean w@0.05', 3.01, mean(S05[g4]['w']), 0.006, '%.3f')
chk('48', '4.5 dispY|mean w@1e-4', 13.1, mean(S4[g4]['w']), 0.06, '%.2f')
chk('49', '4.6 QoI prop @0.08 (seed0)', 0.978, qoi_at_008[0], 0.001, '%.3f')
chk('50', '4.6 simultaneous alpha', 6e-4, sim[0], 0.3e-4, '%.2e')
chk('51', 'AppA psi|max prop', 0.5532, mean(S05[g1]['prop']), 0.0002, '%.4f')
chk('52', 'AppA psi|max prop sd', 0.0213, sd(S05[g1]['prop']), 0.0006, '%.4f')
chk('53', 'AppA dispY|max prop', 0.9870, mean(S05[g2]['prop']), 0.0002, '%.4f')
chk('54', 'AppA dispY|max gap', -8.73, mean(S05[g2]['gap']), 0.02, '%.2f')
chk('55', 'AppA dispY|max width@0.05', 1.772, mean(S05[g2]['w']), 0.006, '%.3f')
chk('56', 'AppA psi|mean gap', -9.92, mean(S05[g3]['gap']), 0.02, '%.2f')
chk('57', 'AppA dispY|mean gap', -9.44, mean(S05[g4]['gap']), 0.02, '%.2f')
chk('58', 'AppA psi|max width@1e-4', 2.01, mean(S4[g1]['w']), 0.006, '%.3f')
chk('59', 'AppA dispY|max width@1e-4', 7.73, mean(S4[g2]['w']), 0.006, '%.3f')
chk('60', 'AppA psi|mean width@0.05', 4.402, mean(S05[g3]['w']), 0.006, '%.3f')
chk('61', 'AppA psi|mean width@1e-4', 14.73, mean(S4[g3]['w']), 0.006, '%.3f')
chk('62', 'AppA dispY|mean width@0.05', 3.009, mean(S05[g4]['w']), 0.006, '%.3f')
chk('63', 'AppA dispY|mean width@1e-4', 13.14, mean(S4[g4]['w']), 0.006, '%.3f')
chk('64', 'AppA kappa', 11.31, mean(list(kappa.values())), 0.01, '%.2f')
chk('65', 'AppA field cov (psi)', 0.9502, mean(fld05['psi']), 0.00005, '%.4f')
C.append(('66', 'Abstract word count', 212, abs_words, abs(212 - abs_words) <= 2, '%.0f'))
C.append(('67', '4.4 dispY floor 0.984 (whole grid)', 0.984, disp_min[2],
          disp_min[2] >= 0.984, '%.4f'))
C.append(('68', '4.5 no seed reaches 0.90', 0.90, psi_prop_max, psi_prop_max < 0.90, '%.4f'))
C.append(('69', '4.6 simul==prop on psi axis', 0.0, psi_sim_ident,
          psi_sim_ident == 0.0, '%.2e'))
C.append(('70', '3.5 calib err <=0.2pp at a<=1e-3', 0.2, cal_err_low,
          cal_err_low <= 0.2, '%.3f'))

npass = sum(1 for c in C if c[4])
for i, loc, claim, val, ok, fmt in C:
    print(f'  {i} {"PASS" if ok else "FAIL":4s} {loc:34s} paper={fmt % claim:<10s} '
          f'recalc={("%.6g" % val) if val is not None else "NA":<10s}')

print(f'\n  {npass} PASS / {len(C) - npass} FAIL out of {len(C)} machine-checked claims')

# --------------------------------------------------- unverifiable / text-only
print('\n-- claims with no numeric source in the released data --')
for t in ['60000 / 10000 corpus size', '28x28 grid', 'step-12 field', 'MLP 784-256-256-m',
          'dropout 0.1', 'lr 1e-3', 'batch 128', '10 epochs', '50k samples', '100 epochs',
          '4.2 min per MLP fit', '0.033 GB peak', '132 s/iter GP', '3.61 GB GP',
          '5-6 h extrapolated 60k', '>6 GB', '60-80x ratio', 'PCA-32 / 98.6% var',
          '8k subset / 1k inducing', 'reaction-force results']:
    print(f'  {t}: no column in w6_*.csv -> see report')
