"""Derive the final analysis table from w6_smoke.csv.

Adds: p_from, sign_convention, alpha_star, kappa_hat (NA if no crossing),
gap_direction, no_crossing, and asserts the four expected outcomes.
Read-only on the source CSV; writes 04_prototype/results/w6_final.csv.
"""
import csv, math, os, sys

SRC = 'D:/Paper/FEM/04_prototype/results/w6_smoke.csv'
DST = 'D:/Paper/FEM/04_prototype/results/w6_final.csv'
ALPHA_Q = 0.10
TARGET = 1 - ALPHA_Q
CROSSING_COL = 'cov_qoi_propagated'

rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))

def group_of(r):
    return (r['dataset'], r['functional_type'])

by_group = {}
for r in rows:
    by_group.setdefault(group_of(r), []).append(r)

def crossing_alpha(pts):
    """pts: list of (alpha, p) sorted by alpha ascending. Return alpha* where p = TARGET
    by log-linear interpolation in (ln(1-alpha), ln p). None if no bracket."""
    pts = sorted(pts)
    for (a1, p1), (a2, p2) in zip(pts, pts[1:]):
        if (p1 - TARGET) * (p2 - TARGET) <= 0 and p1 != p2:
            x1, x2 = math.log(1 - a1), math.log(1 - a2)
            y1, y2 = math.log(max(p1, 1e-12)), math.log(max(p2, 1e-12))
            yt = math.log(TARGET)
            t = (yt - y1) / (y2 - y1) if y2 != y1 else 0.0
            x = x1 + t * (x2 - x1)
            return 1 - math.exp(x)
    return None

out = []
summary = {}
for (ds, ft), grp in sorted(by_group.items()):
    alpha_nom = 0.05
    nom = [r for r in grp if abs(float(r['alpha_field']) - alpha_nom) < 1e-12]
    assert nom, f'missing nominal row for {ds}|{ft}'
    nom = nom[0]
    p_nom = float(nom[CROSSING_COL])
    p_direct = float(nom['cov_qoi_direct'])
    gap = float(nom['gap_pp'])

    pts = [(float(r['alpha_field']), float(r[CROSSING_COL])) for r in grp]
    a_star = crossing_alpha(pts)

    # direction by coverage status at nominal alpha (not by gap sign)
    all_p = [p for _, p in pts]
    if ft == 'integral' and min(all_p) >= 0.99:
        direction = 'trivial'
    elif p_nom < TARGET:
        direction = 'under'
    else:
        direction = 'over'

    no_crossing = a_star is None
    kappa = (math.log(1 - ALPHA_Q) / math.log(1 - a_star)) if a_star else None
    if no_crossing:
        alpha_needed = None
    else:
        alpha_needed = a_star

    # m_eff(alpha) = ln p / ln(1-alpha), only where 0 < p < 0.9999 (exclude saturation)
    meffs = []
    for a, p_ in pts:
        if 0 < p_ < 0.999:
            meffs.append((a, p_, math.log(p_) / math.log(1 - a)))
    ratio = None
    if a_star is not None and len(meffs) >= 2:
        vals = [m for _, _, m in meffs]
        ratio = max(vals) / min(vals)

    summary[(ds, ft)] = dict(p_nom=p_nom, gap=gap, a_star=a_star, kappa=kappa,
                             direction=direction, no_crossing=no_crossing,
                             meffs=meffs, ratio=ratio)

    for r in grp:
        row = dict(r)
        row['p_from'] = CROSSING_COL
        row['sign_convention'] = 'direct - propagated'
        row['alpha_star'] = 'NA' if a_star is None else f'{a_star:.6g}'
        row['kappa_hat_final'] = 'NA' if kappa is None else f'{kappa:.4f}'
        row['alpha_needed'] = 'NA' if alpha_needed is None else f'{alpha_needed:.6g}'
        row['gap_direction'] = direction
        row['no_crossing'] = 'true' if no_crossing else 'false'
        a_this = float(r['alpha_field']); p_this = float(r[CROSSING_COL])
        row['m_eff_at_alpha'] = (f'{math.log(p_this)/math.log(1-a_this):.3f}'
                                 if 0 < p_this < 0.999 else 'NA')
        row['meff_range_ratio'] = 'NA' if ratio is None else f'{ratio:.3f}'
        try:
            w_prop = float(r['width_qoi']); w_dir = 2 * float(r['q_qoi_direct'])
            row['width_ratio'] = f'{w_prop / w_dir:.3f}' if w_dir > 0 else 'NA'
        except Exception:
            row['width_ratio'] = 'NA'
        out.append(row)

# 统一缺失值字面量为 NA（源表空串也一并规范）
for r in out:
    for k, v in list(r.items()):
        if v is None or (isinstance(v, str) and v.strip() == ''):
            r[k] = 'NA'

fields = list(out[0].keys())
with open(DST, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(out)

print(f'wrote {DST}  rows={len(out)}  cols={len(fields)}')
print(f'\n{"group":22s} {"p_nom":>7s} {"gap_pp":>8s} {"alpha*":>10s} {"kappa":>7s} {"ratio":>6s} {"dir":>8s} {"no_cross":>9s}')
for (ds, ft), s in summary.items():
    g = ds.replace('mechmnist_', '') + '|' + ft
    a = f"{s['a_star']:.4g}" if s['a_star'] else 'NA'
    k = f"{s['kappa']:.2f}" if s['kappa'] else 'NA'
    rr = f"{s['ratio']:.2f}" if s['ratio'] else 'NA'
    print(f'{g:22s} {s["p_nom"]:7.4f} {s["gap"]:+8.2f} {a:>10s} {k:>7s} {rr:>6s} {s["direction"]:>8s} {str(s["no_crossing"]):>9s}')

# ---- assertions ----
def die(msg):
    print('ASSERT FAIL:', msg); sys.exit(1)

psi = summary[('mechmnist_psi', 'max')]
disp = summary[('mechmnist_dispY', 'max')]
if not (5e-3 <= psi['a_star'] <= 2e-2): die(f"psi crossing out of range: {psi['a_star']}")
if psi['direction'] != 'under': die(f"psi direction {psi['direction']}")
if not disp['no_crossing']: die('dispY should have no crossing')
if disp['direction'] != 'over': die(f"dispY direction {disp['direction']}")
for ft in ('integral',):
    for ds in ('mechmnist_psi', 'mechmnist_dispY'):
        s = summary[(ds, ft)]
        if s['direction'] != 'trivial': die(f'{ds}|{ft} not trivial')
if abs(psi['gap'] - 32.10) > 0.05: die(f"psi gap {psi['gap']}")
if abs(disp['gap'] + 8.97) > 0.05: die(f"dispY gap {disp['gap']}")
psi_ratio = summary[('mechmnist_psi', 'max')]['ratio']
if psi_ratio is None or psi_ratio > 1.3:
    die(f"psi meff_range_ratio too large: {psi_ratio}")
print('\nALL ASSERTIONS PASSED')
