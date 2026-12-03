
"""Consistency checker for the v3 manuscript.

Recomputes every summary number quoted in the main text from the archived CSVs
in results/ and compares it with the value the manuscript quotes.  Exits with a
non-zero status on any mismatch.

Run from the v3 directory:  python code/verify.py
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(V3, "..", ".."))
def first(*paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return paths[0]
RES_LEAD = os.path.join(V3, "results", "lead")
RES_E1B = os.path.join(V3, "results", "e1b")
RES_E3 = os.path.join(V3, "results", "e3_v3")
RES_E4 = os.path.join(V3, "results", "e4")

REQUIRED = [
    os.path.join(RES_LEAD, "summary.csv"),
    os.path.join(RES_E1B, "metrics.csv"),
    os.path.join(RES_E3, "e3_main_table.csv"),
    os.path.join(RES_E4, "e4_summary.json"),
]
_missing = [p for p in REQUIRED if not os.path.exists(p)]
if _missing:
    print("FAIL missing required inputs:")
    for p in _missing:
        print("  " + p)
    sys.exit(2)


def rd(path):
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def close(a, b, tol):
    return abs(a - b) <= tol


def main():
    fails = []
    checks = 0

    def check(name, got, want, tol):
        nonlocal checks
        checks += 1
        ok = close(got, want, tol)
        print(("PASS " if ok else "FAIL ") + name + " got=%.4f want=%.4f" % (got, want))
        if not ok:
            fails.append(name)

    # ---- main table (reference architecture) ----
    lead = rd(os.path.join(RES_LEAD, "summary.csv"))
    def row(arch, target, func):
        for r in lead:
            if r["arch"] == arch and r["target"] == target and r["functional"] == func:
                return r
        return None
    r = row("A1_MLP", "psi", "max")
    if r:
        check("main psi propagated", float(r["prop05"]), 0.6883, 5e-4)
        check("main psi direct", float(r["direct05"]), 0.9023, 5e-4)
        check("main psi gap", float(r["gap05"]), 21.41, 0.02)
        check("main psi kappa", float(r["kappa"]), 8.11, 0.02)
        check("main psi alpha*", float(r["alpha_star"]), 1.29e-2, 2e-4)
    r = row("A1_MLP", "dispY", "max")
    if r:
        check("main dispY propagated", float(r["prop05"]), 1.000, 5e-4)
        check("main dispY gap", float(r["gap05"]), -9.99, 0.02)
    r = row("A1_MLP", "psi", "mean")
    if r:
        check("mean psi gap", float(r["gap05"]), -9.49, 0.02)
    # ---- architecture family ----
    for arch, gap in (("A2_CNN", 22.18), ("A3_UNet", 21.91), ("A4_FNO", 20.89), ("A5_DeepONet", 21.56)):
        r = row(arch, "psi", "max")
        if r:
            check("arch gap " + arch, float(r["gap05"]), gap, 0.05)
    # ---- external cases ----
    e1b = rd(os.path.join(RES_E1B, "metrics.csv"))
    for case, want in (("confined_psi", 20.44), ("equibiaxial_psi", 22.78), ("shear_psi", 20.91)):
        v = [float(r["gap_pp_max"]) for r in e1b if r["case"] == case and abs(float(r["alpha_field"]) - 0.05) < 1e-9]
        if v:
            check("external gap " + case, sum(v) / len(v), want, 0.05)
    # ---- E3 local index ----
    e3 = rd(os.path.join(RES_E3, "e3_main_table.csv"))
    for r in e3:
        if abs(float(r["alpha"]) - 0.05) < 1e-9 and r["m"] == "64":
            check("E3 cert mass m=64", float(r["cert_mass"]), 0.932, 2e-3)
            check("E3 cert bound m=64", float(r["cert_lb"]), 0.920, 2e-3)
        if abs(float(r["alpha"]) - 0.05) < 1e-9 and r["m"] == "1024":
            check("E3 finite mass m=1024", float(r["finite_mass"]), 0.172, 2e-3)
    # ---- E4 decision ----
    p4 = os.path.join(RES_E4, "e4_summary.json")
    if os.path.exists(p4):
        s = json.load(open(p4))["summary"]
        check("E4 gap", s["gap_pp"]["mean"], 34.84, 0.02)
        check("E4 far propagated", s["far_prop"]["mean"], 0.0092, 5e-4)
        check("E4 far direct", s["far_direct"]["mean"], 0.0008, 2e-4)
        check("E4 c*", s["c_star"]["mean"], 1.94, 0.02)
    # ---- consistency of the reported page count / file count ----
    n_fig = len([f for f in os.listdir(os.path.join(V3, "figs")) if f.endswith(".pdf")])
    if n_fig != 14:
        fails.append("figure count (%d)" % n_fig)
    # Structural macro audit: numbers.tex must contain all generated macros
    # and none of the placeholder values used during drafting.
    npath = os.path.join(V3, "numbers.tex")
    if not os.path.exists(npath):
        fails.append("numbers.tex missing")
    else:
        ntxt = open(npath, encoding="utf-8").read()
        nmac = re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", ntxt)
        if len(nmac) < 100:
            fails.append("numbers.tex has only %d macros" % len(nmac))
        if re.search(r"\{--\}|\{nan\}|\{X\}", ntxt, re.I):
            fails.append("numbers.tex contains placeholder values")
        print("macro audit: %d macros in numbers.tex" % len(nmac))
    if checks < 22:
        fails.append("only %d of 22 core checks executed" % checks)
    print("\n%d checks, %d failures" % (checks, len(fails)))
    if fails:
        print("FAILED:", fails)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
