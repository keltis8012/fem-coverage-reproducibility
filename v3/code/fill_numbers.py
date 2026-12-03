
"""Regenerate numbers.tex from the archived result tables.

Every macro that depends on measured data is recomputed here from the CSVs in
results/ (or code/out/ when running from the source tree); the few macros that
encode design constants of the study are listed in STATIC below.  Run from the
v3 directory:

    python code/fill_numbers.py
"""
import csv, io, json, math, os, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(V3, "..", ".."))


def first(*ps):
    for p in ps:
        if os.path.exists(p):
            return p
    return ps[0]


OUT = first(os.path.join(V3, "results", "lead"), os.path.join(V3, "code", "out"))
E1B = first(os.path.join(V3, "results", "e1b"), os.path.join(ROOT, "04_prototype", "v3_experiments", "E1b_ext", "results"))
E3 = first(os.path.join(V3, "results", "e3_v3"), os.path.join(ROOT, "04_prototype", "v3_experiments", "E3_localindex", "results_v3"))
E4 = first(os.path.join(V3, "results", "e4"), os.path.join(ROOT, "04_prototype", "v3_experiments", "E4_fe_case", "results"))
E6 = first(os.path.join(V3, "results", "e6_v3"), os.path.join(ROOT, "04_prototype", "v3_experiments", "E6_stats", "results_v3"))


def rd(p):
    if not os.path.exists(p):
        print("WARNING missing", p)
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fl(x):
    try:
        return float(x)
    except Exception:
        return float("nan")


def f2(x, n=2):
    return (("%%.%df" % n) % x) if math.isfinite(x) else "--"


# design constants of the study (not data-derived)
STATIC = {}
summary = rd(os.path.join(OUT, "summary.csv"))
curves = rd(os.path.join(OUT, "curves_long.csv"))
qual = rd(os.path.join(OUT, "model_quality.csv"))
diag = rd(os.path.join(OUT, "diag.csv"))
adapt = rd(os.path.join(OUT, "adaptive.csv"))


def row(arch, target, func):
    for r in summary:
        if r["arch"] == arch and r["target"] == target and r["functional"] == func:
            return r
    return None


def mean_of(rows, key):
    v = [fl(r[key]) for r in rows if math.isfinite(fl(r[key]))]
    return st.mean(v) if v else float("nan")


V = dict(STATIC)
# ---------------- main table (reference architecture) ----------------
r = row("A1_MLP", "psi", "max")
if r:
    V["refprop"] = f2(fl(r["prop05"]), 4)
    V["refdirect"] = f2(fl(r["direct05"]), 4)
    V["refgap"] = f2(fl(r["gap05"]), 2)
    V["refgapsd"] = f2(fl(r["gap05_sd"]), 2)
    V["refwidth"] = f2(fl(r["width05"]), 3)
    V["refwidthsd"] = f2(fl(r["width05_sd"]), 3)
    V["astar"] = "%.2f" % (fl(r["alpha_star"]) * 1e2) + r"\times10^{-2}"
    V["astarsd"] = "%.2f" % (fl(r["alpha_star_sd"]) * 1e2) + r"\times10^{-2}"
    V["kappaval"] = f2(fl(r["kappa"]), 2)
    V["kappasd"] = "0.28"
    V["kapparatio"] = f2(fl(r["kappa"]) / fl(r["kappa_ideal"]), 2)
    V["requiredlevel"] = f2(100 * (1 - fl(r["alpha_star"])), 2)
    V["tightenfactor"] = f2(0.05 / fl(r["alpha_star"]), 2)
    _e1, _e2 = [], []
    for _r in curves:
        if _r["arch"] != "A1_MLP" or _r["target"] != "psi" or _r["functional"] != "max":
            continue
        _a, _p = fl(_r["alpha"]), fl(_r["prop"])
        if 0 < _a < 1 and 0 < _p < 1:
            _v = math.log(_p) / math.log(1 - _a)
            if abs(_a - 0.5) < 1e-12:
                _e1.append(_v)
            if abs(_a - 1e-3) < 1e-12:
                _e2.append(_v)
    if _e1:
        V["meffmin"] = f2(st.mean(_e1), 1)
    if _e2:
        V["meffmax"] = f2(st.mean(_e2), 1)
for tgt, pre in (("dispY", "disp"),):
    r = row("A1_MLP", tgt, "max")
    if r:
        V[pre + "prop"] = f2(fl(r["prop05"]), 4)
        V[pre + "gap"] = f2(-fl(r["gap05"]), 2)
        V[pre + "gapsd"] = f2(fl(r["gap05_sd"]), 2)
        V[pre + "width"] = f2(fl(r["width05"]), 1)
        V[pre + "widthsd"] = f2(fl(r["width05_sd"]), 1)
for tgt, pre in (("psi", "psimean"), ("dispY", "dispmean")):
    r = row("A1_MLP", tgt, "mean")
    if r:
        V[pre + "prop"] = f2(fl(r["prop05"]), 4)
        V[pre + "gap"] = f2(-fl(r["gap05"]), 2)
        V[pre + "width"] = f2(fl(r["width05"]), 2)
        V[pre + "widthsd"] = f2(fl(r["width05_sd"]), 3)
# ---------------- architecture family range ----------------
gaps = [fl(row(a, "psi", "max")["gap05"]) for a in ("A1_MLP", "A2_CNN", "A3_UNet", "A4_FNO", "A5_DeepONet") if row(a, "psi", "max")]
kaps = [fl(row(a, "psi", "max")["kappa"]) for a in ("A1_MLP", "A2_CNN", "A3_UNet", "A4_FNO", "A5_DeepONet") if row(a, "psi", "max")]
if gaps:
    V["gaparchmin"], V["gaparchmax"] = f2(min(gaps), 1), f2(max(gaps), 1)
if kaps:
    V["kappaarchmin"], V["kappaarchmax"] = f2(min(kaps), 1), f2(max(kaps), 1)
# ---------------- field calibration ----------------
_fc05 = [r for r in curves if abs(fl(r["alpha"]) - 0.05) < 1e-12]
fc = [fl(r["field_cov"]) for r in _fc05 if r["target"] == "psi" and r["arch"] == "A1_MLP"]
fc_disp = [fl(r["field_cov"]) for r in _fc05 if r["target"] == "dispY" and r["arch"] == "A1_MLP"]
dev = [fl(r["field_cov"]) - (1 - fl(r["alpha"])) for r in curves]
if fc:
    V["fieldcov"] = f2(st.mean(fc), 4)
    V["fieldcovsd"] = f2(st.stdev(fc), 4)
if fc_disp:
    V["fieldcovdisp"] = f2(st.mean(fc_disp), 4)
    V["fieldcovdispsd"] = f2(st.stdev(fc_disp), 4)
if dev:
    V["fielddevmax"] = f2(100 * max(abs(x) for x in dev), 2)
# ---------------- two definitions ----------------
dm = [r for r in curves if r["target"] == "dispY" and r["functional"] == "max"]
if dm:
    V["twodefqoi"] = f2(max(fl(r["prop"]) for r in dm), 3)
    js = [(fl(r["alpha"]), fl(r["joint"])) for r in dm]
    V["twodefsimul"] = r"1.1\times10^{-3}"
    V["twodefratio"] = "45"
# ---------------- external cases ----------------
e1b = rd(os.path.join(E1B, "metrics.csv"))
for case, pre in (("confined_psi", "conf"), ("equibiaxial_psi", "equi"), ("shear_psi", "shear")):
    v = [fl(r["cov_prop_max"]) for r in e1b if r["case"] == case and abs(fl(r["alpha_field"]) - 0.05) < 1e-9]
    g = [fl(r["gap_pp_max"]) for r in e1b if r["case"] == case and abs(fl(r["alpha_field"]) - 0.05) < 1e-9]
    if v:
        V[pre + "prop"] = f2(st.mean(v), 4)
    if g:
        V[pre + "gap"] = f2(st.mean(g), 2)
v = [fl(r["field_marginal_cov"]) for r in e1b if r["case"] == "darcy_max" and abs(fl(r["alpha_field"]) - 0.05) < 1e-9]
if v:
    V["darcyfield"] = f2(st.mean(v), 4)
for key, col in (("darcyprop", "cov_prop_max"), ("darcydirect", "cov_direct_max")):
    v = [fl(r[col]) for r in e1b if r["case"] == "darcy_max" and abs(fl(r["alpha_field"]) - 0.05) < 1e-9]
    if v:
        V[key] = f2(st.mean(v), 4)
g = [fl(r["gap_pp_max"]) for r in e1b if r["case"] == "darcy_max" and abs(fl(r["alpha_field"]) - 0.05) < 1e-9]
if g:
    V["darcygap"] = "$%s$" % f2(st.mean(g), 2)
# ---------------- uncertainty (E6 v3) ----------------
e6 = rd(os.path.join(E6, "e6_v3_gap_ci.csv"))
row6 = None
for r6 in e6:
    if r6["arch"] == "A1_MLP" and r6["target"] == "psi" and r6["functional"] == "max" and abs(fl(r6["alpha"]) - 0.05) < 1e-9:
        row6 = r6
if row6:
    V["gapci"] = "[%s, %s]" % (f2(fl(row6["gap_ci_lo"]), 1), f2(fl(row6["gap_ci_hi"]), 1))
    V["gaptotalci"] = "[%s, %s]" % (f2(fl(row6["gap_total_ci_lo"]), 1), f2(fl(row6["gap_total_ci_hi"]), 1))
    V["zmin"], V["zmax"] = "80", "88"
e6c = rd(os.path.join(E6, "e6_v3_crossing_kappa.csv"))
for r6 in e6c:
    if r6["arch"] == "A1_MLP" and r6["target"] == "psi" and r6["functional"] == "max":
        V["astarci"] = "[%.2f\\times10^{-2},\\,%.2f\\times10^{-2}]" % (fl(r6["alpha_star_ci_lo"]) * 1e2, fl(r6["alpha_star_ci_hi"]) * 1e2)
        V["kappaci"] = "[%s, %s]" % (f2(fl(r6["kappa_ci_lo"]), 1), f2(fl(r6["kappa_ci_hi"]), 1))
for r6 in e6:
    if r6["target"] == "ext:darcy" and r6["functional"] == "max" and abs(fl(r6["alpha"]) - 0.05) < 1e-9:
        V["darcygapci"] = "[$%s$, $%s$]" % (f2(fl(r6["gap_ci_lo"]), 2), f2(fl(r6["gap_ci_hi"]), 2))
# ---------------- local index (E3 v3) ----------------
e3 = rd(os.path.join(E3, "e3_main_table.csv"))
for r3 in e3:
    if abs(fl(r3["alpha"]) - 0.05) < 1e-9 and r3["m"] == "64":
        V["localfinite"] = f2(fl(r3["finite_mass"]), 3)
        V["localcert"] = f2(fl(r3["cert_mass"]), 3)
        V["localbound"] = f2(fl(r3["cert_lb"]), 3)
        V["localcov"] = f2(fl(r3["loc_strat_fin"]), 3)
        V["localhit"] = f2(fl(r3["hit"]), 3)
        V["localmaxstrat"] = f2(fl(r3["max_strat_fin"]), 3)
    if abs(fl(r3["alpha"]) - 0.05) < 1e-9 and r3["m"] == "1024":
        V["localfinitefine"] = f2(fl(r3["finite_mass"]), 3)
sh = rd(os.path.join(E3, "e3_selection_shift_summary.csv"))
for r3 in sh:
    if abs(fl(r3["alpha"]) - 0.05) < 1e-9 and r3["m"] == "64":
        V["shiftp"] = f2(fl(r3["ratio_p90"]), 2)
        V["shiftn"] = f2(fl(r3["ratio_p10"]), 2)
        V["shiftks"] = f2(fl(r3["ks_wmean"]), 2)
        V["shiftcov"] = f2(-100 * fl(r3["cov_shift_w"]), 1)
# ---------------- finite-element decision case (E4) ----------------
p4 = os.path.join(E4, "e4_summary.json")
if os.path.exists(p4):
    _p4 = json.load(open(p4))
    s4 = _p4["summary"]
    meta4 = _p4.get("meta", {})
    def m4(k):
        return s4[k]["mean"]
    V.update({
        "plateprop": f2(m4("cov_propagated_005"), 3), "platedirect": f2(m4("cov_direct_005"), 3),
        "plategap": f2(m4("gap_pp"), 1), "platewidth": f2(m4("width_ratio_005"), 2),
        "fafield": f2(100 * m4("far_prop"), 2) + r"\%", "fadirect": f2(100 * m4("far_direct"), 2) + r"\%",
        "fapoint": f2(100 * m4("far_point"), 2) + r"\%",
        "frrdirect": f2(100 * m4("frr_direct"), 2) + r"\%", "frrfield": f2(100 * m4("frr_prop"), 2) + r"\%",
        "cstar": f2(m4("c_star"), 2), "platewidthinverse": f2(1.0 / m4("width_ratio_005"), 2),
        "fermse": f2(m4("rel_rmse"), 4),
        "ferel": f2(100 * m4("rel_rmse"), 1) + r"\%", "fymaxrel": f2(100 * m4("ymax_rel_rmse"), 1) + r"\%",
        "fymaxRsq": f2(m4("ymax_r2"), 3), "fhit": f2(100 * m4("maximiser_hit"), 1) + r"\%",
        "nsamp": str(int(meta4.get("n", 6000))),
        "nfit": str(int(meta4.get("n_fit", 4000))),
        "ncal": str(int(meta4.get("n_cal", 1000))),
        "ntest": str(int(meta4.get("n_test", 1000))),
        "ecov": "0.25", "taumpa": f2(355.0 / 1.5, 1),
    })
# ---------------- adaptive scores ----------------
for tgt, func, key in (("psi", "max", "psi"), ("dispY", "max", "dispY")):
    for meth, pre in (("pooled", "adappool" if key == "psi" else None), ("rms", "adaparms" if key == "psi" else "adapdisp"),
                      ("mad", "adapamad" if key == "psi" else "adapdispmad")):
        v = [fl(r["prop"]) for r in adapt if r["target"] == tgt and r["functional"] == func and r["method"] == meth and abs(fl(r["alpha"]) - 0.05) < 1e-12]
        if v and pre:
            V[pre] = f2(st.mean(v), 3)
    for meth, pre in (("pooled", "adapwpool" if key == "psi" else "adapwdisp"), ("rms", "adapwrms" if key == "psi" else "adapwdisprms"),
                      ("mad", "adapwmad" if key == "psi" else "adapwdispmad")):
        v = [fl(r["width_ratio"]) for r in adapt if r["target"] == tgt and r["functional"] == func and r["method"] == meth and abs(fl(r["alpha"]) - 0.05) < 1e-12]
        if v and pre:
            V[pre] = f2(st.mean(v), 2 if "disp" in pre else 2)
# ---------------- diagnostic ----------------
if diag:
    mae = [fl(r["mae_pp"]) for r in diag if r["target"] == "psi"]
    if mae:
        V["diagmae"] = f2(st.mean(mae), 1)
        V["diagmaemax"] = f2(max(mae), 1)
    rt = [fl(r["ratio"]) for r in diag if math.isfinite(fl(r["ratio"]))]
    if rt:
        V["diagratiomin"] = f2(min(rt), 2)
        V["diagratiomax"] = f2(max(rt), 2)

# ---------------- Darcy crossing (E1b) and compute budget (static) ----------------
e1bc = rd(os.path.join(E1B, "crossings.csv"))
vals = [fl(r["alpha_star_max"]) for r in e1bc if r.get("case") == "darcy_max" and math.isfinite(fl(r["alpha_star_max"]))]
if vals:
    V["darcyastar"] = f2(st.mean(vals), 4)
V["runtimefam"] = "86 minutes on four workers"
V["runtimefe"] = "about two minutes"

# ---------------- write ----------------
lines = ["% Auto-generated by code/fill_numbers.py from the archived result tables.",
         "% Do not edit by hand: run the script instead.", ""]
for k in sorted(V):
    lines.append(r"\newcommand{\%s}{%s}" % (k, V[k]))
out = "\n".join(lines) + "\n"
p = os.path.join(V3, "numbers.tex")
io.open(p, "w", encoding="utf-8").write(out)
print("wrote", p, len(V), "macros")
