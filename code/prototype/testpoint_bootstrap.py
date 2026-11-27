# -*- coding: utf-8 -*-
"""E-M5: test-point paired bootstrap for the conformal results.

Five seeds share one fixed test set.  To preserve the correlation between a
seed's error and the particular test-point realization, every bootstrap draw
resamples test-point indices ONCE and applies the very same indices to all
five seeds ("paired" across seeds).  Only test points are resampled; the
calibration quantiles q(alpha) and q_Q are kept fixed because they do not
depend on the test set.

Pure numpy + stdlib.  No project modules are imported.  B is exactly 2000.

Outputs (under results/bootstrap/):
  bootstrap_coverage.csv   coverage / direct coverage / gap, point estimates,
                           bootstrap means, 95% percentile CIs, seed spread,
                           and a variance decomposition.
  bootstrap_crossing.csv   alpha* where propagated coverage crosses 0.90,
                           with 95% bootstrap CI.
  bootstrap_summary.md     human-readable summary and caveats.
"""
import csv
import math
import os
import time

import numpy as np

BASE = r"D:\Paper\FEM\04_prototype"
RESULTS = os.path.join(BASE, "results")
OUTDIR = os.path.join(RESULTS, "bootstrap")
os.makedirs(OUTDIR, exist_ok=True)

B = 2000                    # number of bootstrap replicates (not faked)
BOOT_SEED = 20261127        # fixed RNG seed for reproducibility
CHUNK = 50                  # replicates per vectorized batch
ALPHA_Q = 0.10              # direct-CP level (as in the original protocols)
TARGET = 0.90               # crossing target for propagated coverage

GRID = [0.08, 0.06, 0.05, 0.01, 1e-3, 5e-4, 1e-4]  # loose -> tight
SEEDS = [0, 1, 2, 3, 4]

# case -> (npz directory, filename template, functionals)
CASES = {
    "psi":         (os.path.join(RESULTS, "case_mnist"),    "psi_seed{}.npz",    ("max", "mean")),
    "confined":    (os.path.join(RESULTS, "case_variants"), "confined_seed{}.npz",    ("max", "mean")),
    "equibiaxial": (os.path.join(RESULTS, "case_variants"), "equibiaxial_seed{}.npz", ("max", "mean")),
    "shear":       (os.path.join(RESULTS, "case_variants"), "shear_seed{}.npz",       ("max", "mean")),
    "darcy":       (os.path.join(RESULTS, "case_darcy"),    "pred_seed{}.npz",   ("max", "mean", "p90")),
}

METRICS = ("field_cov", "cov_prop", "cov_dir", "gap_pp")


def cp_q(scores, alpha):
    """Calibration quantile: ceil((n+1)(1-alpha))-th smallest flattened score."""
    s = np.sort(np.asarray(scores).ravel())
    n = s.size
    k = int(math.ceil((n + 1) * (1.0 - alpha)))
    return float("inf") if k > n else float(s[k - 1])


def functional(a, name):
    if name == "max":
        return a.max(axis=1)
    if name == "mean":
        return a.mean(axis=1)
    if name == "p90":
        return np.quantile(a, 0.90, axis=1)
    raise ValueError(name)


def crossing_alpha(alphas_desc, pvals):
    """alpha* where propagated coverage crosses TARGET upward along the grid.

    alphas_desc: grid sorted loose -> tight.  pvals: same-order coverages.
    Interpolation is performed on (ln(1-alpha), ln p), matching the paper's
    crossing convention.  Returns nan when no adjacent pair brackets TARGET.
    """
    p = np.asarray(pvals, dtype=float)
    for i in range(len(alphas_desc) - 1):
        p1, p2 = p[i], p[i + 1]
        if not (np.isfinite(p1) and np.isfinite(p2)):
            continue
        if p1 <= TARGET < p2:
            a1, a2 = alphas_desc[i], alphas_desc[i + 1]
            x1, y1 = math.log(1.0 - a1), math.log(p1)
            x2, y2 = math.log(1.0 - a2), math.log(p2)
            x = x1 + (math.log(TARGET) - y1) * (x2 - x1) / (y2 - y1)
            return float(1.0 - math.exp(x))
    return float("nan")


def crossing_alpha_vectorized(pmat):
    """pmat: (B, n_alpha) coverages.  Returns (B,) alpha* (nan if no crossing)."""
    n = pmat.shape[1]
    out = np.full(pmat.shape[0], np.nan, dtype=float)
    for i in range(n - 1):
        p1, p2 = pmat[:, i], pmat[:, i + 1]
        ok = (p1 <= TARGET) & (p2 > TARGET) & np.isfinite(p1) & np.isfinite(p2) & np.isnan(out)
        if not np.any(ok):
            continue
        a1, a2 = GRID[i], GRID[i + 1]
        x1, y1 = math.log(1.0 - a1), np.log(p1[ok])
        x2, y2 = math.log(1.0 - a2), np.log(p2[ok])
        x = x1 + (math.log(TARGET) - y1) * (x2 - x1) / (y2 - y1)
        out[ok] = 1.0 - np.exp(x)
    return out


def fmt(x, nd=6):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "NA"
    return f"{float(x):.{nd}f}"


def load_case(case):
    """Build per-point indicator stacks.

    Returns
      n_test,
      field_stack[a]        : (S, N)   per-point field coverage indicator mean over steps
      ind_stack[a][func]    : (S, N, 2) columns = (cov_prop, cov_dir) per test point
      point_est[a][func]    : dict metric -> (S,) full-test per-seed means
      point_field[a]        : (S,) full-test per-seed field coverage
    """
    directory, template, funcs = CASES[case]
    data = []
    for s in SEEDS:
        d = np.load(os.path.join(directory, template.format(s)), allow_pickle=False)
        data.append({k: d[k].astype(np.float64) for k in ("mu_cal", "mu_te", "Y_cal", "Y_te")})
    n_test = data[0]["Y_te"].shape[0]
    for s in SEEDS:
        for k in ("mu_cal", "mu_te", "Y_cal", "Y_te"):
            assert data[s][k].shape[0] == n_test or k.endswith("cal"), (case, s, k)

    # q_Q per seed and functional: computed from calibration only (independent of alpha)
    q_q = {}
    for s in SEEDS:
        Yc, Mc = data[s]["Y_cal"], data[s]["mu_cal"]
        for f in funcs:
            fc, mc = functional(Yc, f), functional(Mc, f)
            q_q[(s, f)] = cp_q(np.abs(fc - mc), ALPHA_Q)

    field_stack, ind_stack = {}, {}
    point_field, point_est = {}, {}
    for a in GRID:
        fld, ind = [], {}
        for s in SEEDS:
            Yc, Mc = data[s]["Y_cal"], data[s]["mu_cal"]
            Yt, Mt = data[s]["Y_te"], data[s]["mu_te"]
            q = cp_q(np.abs(Yc - Mc), a)
            lo, hi = Mt - q, Mt + q
            fcov = ((Yt >= lo) & (Yt <= hi)).mean(axis=1).astype(np.float32)
            fld.append(fcov)
            for f in funcs:
                yq, lq, hq, cq = functional(Yt, f), functional(lo, f), functional(hi, f), functional(Mt, f)
                cp_i = ((yq >= lq) & (yq <= hq)).astype(np.float32)
                cd_i = (np.abs(yq - cq) <= q_q[(s, f)]).astype(np.float32)
                ind.setdefault(f, []).append(np.stack([cp_i, cd_i], axis=1))
        field_stack[a] = np.stack(fld).astype(np.float32)  # (S, N)
        for f in funcs:
            ind_stack.setdefault(a, {})[f] = np.stack(ind[f]).astype(np.float32)  # (S, N, 2)
        # full-test per-seed point estimates
        point_field[a] = field_stack[a].mean(axis=1).astype(float)
        for f in funcs:
            arr = ind_stack[a][f]  # (S, N, 2)
            seed_cp = arr[:, :, 0].mean(axis=1)
            seed_cd = arr[:, :, 1].mean(axis=1)
            point_est.setdefault(a, {})[f] = {
                "field_cov": point_field[a],
                "cov_prop": seed_cp,
                "cov_dir": seed_cd,
                "gap_pp": 100.0 * (seed_cd - seed_cp),
            }
    return n_test, field_stack, ind_stack, point_est


def bootstrap_case(case, n_test, field_stack, ind_stack):
    """Paired test-point bootstrap.  Returns replicate arrays.

    rep_field[a]        : (B, S)
    rep_ind[a][f]       : (B, S, 2)
    """
    funcs = CASES[case][2]
    rep_field = {a: np.empty((B, len(SEEDS)), dtype=np.float64) for a in GRID}
    rep_ind = {a: {f: np.empty((B, len(SEEDS), 2), dtype=np.float64) for f in funcs} for a in GRID}
    rng = np.random.default_rng(BOOT_SEED)
    start = 0
    while start < B:
        m = min(CHUNK, B - start)
        # ONE index set per replicate, reused for all seeds (paired design)
        idx = rng.integers(0, n_test, size=(m, n_test), dtype=np.int32)
        for a in GRID:
            rep_field[a][start:start + m] = field_stack[a][:, idx].mean(axis=2).T
            for f in funcs:
                rep_ind[a][f][start:start + m] = ind_stack[a][f][:, idx, :].mean(axis=2).transpose(1, 0, 2)
        start += m
    return rep_field, rep_ind


def metric_replicates(metric, a, rep_field, rep_ind, f):
    """Return (B, S) replicate matrix for one metric/functional/alpha."""
    if metric == "field_cov":
        return rep_field[a]
    if metric == "cov_prop":
        return rep_ind[a][f][:, :, 0]
    if metric == "cov_dir":
        return rep_ind[a][f][:, :, 1]
    if metric == "gap_pp":
        return 100.0 * (rep_ind[a][f][:, :, 1] - rep_ind[a][f][:, :, 0])
    raise ValueError(metric)


def main():
    t0 = time.time()
    coverage_rows = []
    crossing_rows = []
    case_info = {}

    for case in CASES:
        print(f"[{case}] loading and preparing indicators ...", flush=True)
        n_test, field_stack, ind_stack, point_est = load_case(case)
        print(f"[{case}] n_test={n_test}; bootstrap B={B} ...", flush=True)
        rep_field, rep_ind = bootstrap_case(case, n_test, field_stack, ind_stack)
        case_info[case] = dict(n_test=n_test, point_est=point_est)

        funcs = CASES[case][2]
        for a in GRID:
            for f in funcs:
                pe = point_est[a][f]
                for metric in METRICS:
                    reps = metric_replicates(metric, a, rep_field, rep_ind, f)  # (B, S)
                    pooled = reps.mean(axis=1)                                # (B,)
                    ci_lo, ci_hi = np.percentile(pooled, [2.5, 97.5])
                    seed_pt = pe[metric]                                      # (S,)
                    seed_sd = float(np.std(seed_pt, ddof=1))
                    seed_rng = float(seed_pt.max() - seed_pt.min())
                    hw = float((ci_hi - ci_lo) / 2.0)
                    # variance decomposition of the pooled (across-seed) bootstrap
                    var_seed = reps.var(axis=0, ddof=1)                       # (S,)
                    mean_seed_var = float(var_seed.mean())
                    covs = [np.cov(reps[:, i], reps[:, j], ddof=1)[0, 1]
                            for i in range(len(SEEDS)) for j in range(i + 1, len(SEEDS))]
                    mean_cross_cov = float(np.mean(covs)) if covs else float("nan")
                    cross_corr = (mean_cross_cov / mean_seed_var) if mean_seed_var > 0 else float("nan")
                    coverage_rows.append({
                        "case": case, "functional": f, "alpha": a, "metric": metric,
                        "n_test": n_test, "n_seeds": len(SEEDS), "B": B,
                        "point_estimate": fmt(float(seed_pt.mean())),
                        "boot_mean": fmt(float(pooled.mean())),
                        "ci_lo": fmt(float(ci_lo)), "ci_hi": fmt(float(ci_hi)),
                        "ci_halfwidth": fmt(hw),
                        "seed_sd": fmt(seed_sd), "seed_range": fmt(seed_rng),
                        "ratio_ci_hw_over_seed_sd": fmt(hw / seed_sd if seed_sd > 0 else float("nan")),
                        "mean_within_seed_boot_var": fmt(mean_seed_var, 10),
                        "mean_cross_seed_boot_cov": fmt(mean_cross_cov, 10),
                        "cross_seed_test_corr": fmt(cross_corr),
                        "pooled_boot_var": fmt(float(pooled.var(ddof=1)), 10),
                    })

        # assemble the full alpha grid of propagated coverage replicates, then cross
        for f in funcs:
            pmat = np.stack([rep_ind[a][f][:, :, 0].mean(axis=1) for a in GRID], axis=1)  # (B, n_alpha)
            boot_a = crossing_alpha_vectorized(pmat)
            p_point = np.array([point_est[a][f]["cov_prop"].mean() for a in GRID])
            a_star = crossing_alpha(GRID, p_point)
            finite = boot_a[np.isfinite(boot_a)]
            if finite.size >= 2:
                b_lo, b_hi = np.percentile(finite, [2.5, 97.5])
                b_mean = float(finite.mean())
            else:
                b_lo = b_hi = b_mean = float("nan")
            crossing_rows.append({
                "case": case, "functional": f, "target_cov": TARGET,
                "n_test": n_test, "B": B, "n_valid": finite.size,
                "n_no_crossing": B - finite.size,
                "point_alpha_star": fmt(a_star, 8),
                "boot_mean_alpha_star": fmt(b_mean, 8),
                "ci_lo": fmt(b_lo, 8), "ci_hi": fmt(b_hi, 8),
                "ci_halfwidth": fmt((b_hi - b_lo) / 2.0 if np.isfinite(b_hi) else float("nan"), 8),
            })
        print(f"[{case}] done.", flush=True)

    # ---- write CSVs -------------------------------------------------------
    cov_path = os.path.join(OUTDIR, "bootstrap_coverage.csv")
    keys = ["case", "functional", "alpha", "metric", "n_test", "n_seeds", "B",
            "point_estimate", "boot_mean", "ci_lo", "ci_hi", "ci_halfwidth",
            "seed_sd", "seed_range", "ratio_ci_hw_over_seed_sd",
            "mean_within_seed_boot_var", "mean_cross_seed_boot_cov",
            "cross_seed_test_corr", "pooled_boot_var"]
    with open(cov_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(coverage_rows)

    cross_path = os.path.join(OUTDIR, "bootstrap_crossing.csv")
    ckeys = ["case", "functional", "target_cov", "n_test", "B", "n_valid",
             "n_no_crossing", "point_alpha_star", "boot_mean_alpha_star",
             "ci_lo", "ci_hi", "ci_halfwidth"]
    with open(cross_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ckeys)
        w.writeheader()
        w.writerows(crossing_rows)

    write_summary(coverage_rows, crossing_rows, case_info, time.time() - t0)
    print(f"Wrote {cov_path}")
    print(f"Wrote {cross_path}")
    print(f"Wrote {os.path.join(OUTDIR, 'bootstrap_summary.md')}")
    print(f"elapsed {time.time() - t0:.1f} s")


def write_summary(coverage_rows, crossing_rows, case_info, elapsed):
    path = os.path.join(OUTDIR, "bootstrap_summary.md")
    L = []
    L.append("# E-M5: test-point paired bootstrap（固定 10k 测试集，seed 与测试点相关）")
    L.append("")
    L.append("## 方法")
    L.append("")
    L.append(f"- 重采样单元：**测试点索引**。每个 bootstrap 批次先抽取一组索引 `idx`，**同一组索引同时施加到全部 5 个 seed**，因此保留了“seed 误差 ↔ 该固定测试集实现”的相关性。")
    L.append(f"- 重采样次数 **B = {B}**（真实抽样，未伪造）；RNG 固定 seed = {BOOT_SEED}。psi / confined / equibiaxial / shear 各 N = 10000 个测试点，Darcy 为 N = 2000。")
    L.append("- 校准分位数 `q(α)` 与直接 CP 分位数 `q_Q` 仅由 calibration 集算出，与测试点无关，故在 bootstrap 中保持固定。")
    L.append("- 指标定义：`field_cov` = 逐点按加载步平均的场覆盖；`cov_prop` = 传播区间对 functional 的覆盖；`cov_dir` = 直接 CP 覆盖；`gap_pp` = 100 × (cov_dir − cov_prop)，均按测试点逐点计算后再平均。")
    L.append("- 区间为跨 B 次重采样、聚合 5 个 seed 后统计量的 **2.5% / 97.5% percentile CI**。")
    L.append("")
    L.append("## 关键区间（α = 0.05, functional = max）")
    L.append("")
    L.append("| case | metric | point | 95% CI | CI 半宽 | seed sd | 半宽/seed sd |")
    L.append("|---|---|---:|---:|---:|---:|---:|")
    for r in coverage_rows:
        if r["alpha"] == 0.05 and r["functional"] == "max":
            L.append(f"| {r['case']} | {r['metric']} | {r['point_estimate']} | [{r['ci_lo']}, {r['ci_hi']}] | "
                     f"{r['ci_halfwidth']} | {r['seed_sd']} | {r['ratio_ci_hw_over_seed_sd']} |")
    L.append("")
    L.append("## 方差对照与分解（α = 0.05, functional = max）")
    L.append("")
    L.append("| case | seed sd（点估计跨 seed） | 平均 seed 内 bootstrap 方差 | 平均跨 seed bootstrap 协方差 | 跨 seed 测试点相关 | pooled bootstrap 方差 |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for r in coverage_rows:
        if r["alpha"] == 0.05 and r["functional"] == "max" and r["metric"] == "cov_prop":
            L.append(f"| {r['case']} | {r['seed_sd']} | {r['mean_within_seed_boot_var']} | "
                     f"{r['mean_cross_seed_boot_cov']} | {r['cross_seed_test_corr']} | {r['pooled_boot_var']} |")
    L.append("")
    L.append("说明：跨 seed 协方差为正，说明同一批测试点的实现效应对各 seed 是共享的；这正是“同一组索引跨 seed 复用”的必要性。"
             "`seed sd` 与 bootstrap CI 是**两种不同的量**：前者是 5 个训练 seed 在该固定测试集上的点估计离散度，"
             "后者是在给定这 5 个模型条件下、对测试点重采样得到的均值不确定性。二者比值仅作量级对照，"
             "**不能把 seed spread 解释为总不确定度，也不能把该 bootstrap CI 解释为总不确定度**；"
             "总不确定度需要同时对 seed 与测试点做分层/交叉重采样，本实验不声称给出该量。")
    L.append("")
    L.append("## crossing alpha*（传播覆盖穿过 0.90）")
    L.append("")
    L.append("| case | functional | point α* | bootstrap α* 均值 | 95% CI | 有效/B | 无交点/B |")
    L.append("|---|---|---:|---:|---:|---:|---:|")
    for r in crossing_rows:
        L.append(f"| {r['case']} | {r['functional']} | {r['point_alpha_star']} | "
                 f"{r['boot_mean_alpha_star']} | [{r['ci_lo']}, {r['ci_hi']}] | {r['n_valid']}/{r['B']} | "
                 f"{r['n_no_crossing']}/{r['B']} |")
    L.append("")
    L.append("交点在 `ln(1-α)`–`ln p` 上线性插值；无交点的 bootstrap 批次记为缺失，不参与 CI 统计（有效数与缺失数已在表中如实列出）。")
    L.append("")
    L.append("## 产物")
    L.append("")
    L.append("- `code/testpoint_bootstrap.py`")
    L.append("- `results/bootstrap/bootstrap_coverage.csv`")
    L.append("- `results/bootstrap/bootstrap_crossing.csv`")
    L.append(f"- 运行耗时 {elapsed:.1f} s；所有数值由脚本实际计算生成，未伪造 B 数。")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
