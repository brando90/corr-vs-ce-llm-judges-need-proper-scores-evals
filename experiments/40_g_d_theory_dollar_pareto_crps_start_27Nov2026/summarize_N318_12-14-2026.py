"""Old vs new tables for the Exp 40 VeriBench native_main blocks (added 12-14-2026, post hoc, not preregistered)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "results_12-14-2026"
fz_all = json.load(open(HERE / "results.json"))
fz = fz_all["datasets"]["veribench_fsc_native_main"]
rp_all = json.load(open(D / "results_veribench_native_main_N250_frozen_reproduction.json"))
nw_all = json.load(open(D / "results_veribench_native_main_N318_12-14-2026.json"))
rp, nw = rp_all["datasets"]["veribench_fsc_native_main"], nw_all["datasets"]["veribench_fsc_native_main"]


def f(x, d=4):
    return "n/a" if x is None else (x if isinstance(x, str) else f"{x:.{d}f}")


def ci(c):
    return f"[{f(c['lo'])}, {f(c['hi'])}]"


L = ["### Allocation at fixed rating budget B (test = 40 items of the frozen exp27_split)", "",
     "| B | Block | Old frozen (N=250) | Old reproduced here | New (N=318) |", "| --- | --- | --- | --- | --- |"]
bud = lambda d, B: next((b for b in d["allocation"]["budgets"] if b["B"] == B), None)
for B in (32, 64, 128):
    rows = [bud(d, B) for d in (fz, rp, nw)]
    def cell(fn):
        return " | ".join(fn(b) if b else "not on the feasible grid" for b in rows)
    L.append(f"| {B} | D-study (k, N) | " + cell(lambda b: f"k={b['dstudy']['k']}, N={b['dstudy']['N']}") + " |")
    L.append(f"| {B} | oracle (k, N), chosen on test CE | " + cell(lambda b: f"k={b['oracle_ce']['k']}, N={b['oracle_ce']['N']}") + " |")
    L.append(f"| {B} | validation-chosen (k, N) | " + cell(lambda b: f"k={b['validation_chosen']['k']}, N={b['validation_chosen']['N']}") + " |")
    L.append(f"| {B} | D-study test CE | " + cell(lambda b: f"{f(b['dstudy']['test']['ce'])} {ci(b['dstudy']['test']['ce_ci'])}") + " |")
    L.append(f"| {B} | oracle test CE | " + cell(lambda b: f"{f(b['oracle_ce']['test']['ce'])} {ci(b['oracle_ce']['test']['ce_ci'])}") + " |")
    L.append(f"| {B} | D-study sqrt(RPS) | " + cell(lambda b: f"{f(b['dstudy']['test']['sqrt_rps'])} {ci(b['dstudy']['test']['sqrt_rps_ci'])}") + " |")
    L.append(f"| {B} | D-study minus oracle, CE (positive = D-study worse) | " + cell(lambda b: f"{f(b['dstudy_minus_oracle_ce']['point'])} {ci(b['dstudy_minus_oracle_ce'])}") + " |")
L += ["", "### G-study (crossed person design, Henderson III)", "", "| Quantity | Old frozen | Old reproduced | New |", "| --- | --- | --- | --- |"]
for scope in ("gstudy_train", "gstudy_all"):
    for key in ("n_items", "n_raters", "n_cells", "sigma_c2", "sigma_r2", "sigma_res2"):
        L.append(f"| {scope}: {key} | " + " | ".join(f(d[scope][key]) if not isinstance(d[scope][key], int) else str(d[scope][key]) for d in (fz, rp, nw)) + " |")
    L.append(f"| {scope}: recommended k (Phi>=0.80), Phi(k) | " + " | ".join(f"k={d[scope]['recommendation']['k']}, Phi={f(d[scope]['recommendation']['Phi'])}, E_rho2={f(d[scope]['recommendation']['E_rho2'])}" for d in (fz, rp, nw)) + " |")
L += ["", "### Dollar frontier (smallest B within +0.05 nats of full-train CE)", "", "| Quantity | Old frozen | Old reproduced | New |", "| --- | --- | --- | --- |"]
for key in ("full_train_ce", "full_train_sqrt_rps", "B_ce", "B_sqrt_rps"):
    L.append(f"| {key} | " + " | ".join(f(d["dollars"][key]) if isinstance(d["dollars"][key], float) else str(d["dollars"][key]) for d in (fz, rp, nw)) + " |")
L += ["", "### Rebinned CE head vs MSE head, held-out test CE (MSE-head CE is infinite for K=3 and native, so only K=2 has a paired difference)", "",
      "| Scale | k ratings kept | Old frozen: CE-head CE; MSE-head minus CE-head, CE | New: CE-head CE; MSE-head minus CE-head, CE |", "| --- | --- | --- | --- |"]
old_rows = [x for x in fz_all["rebin"] if x["dataset"] == "veribench_fsc_native_main"]
key = lambda x: (x["mode"], x["k_ratings"])
o = {key(x): x for x in old_rows}
n = {key(x): x for x in nw_all["rebin"]}
for kk in sorted(set(o) | set(n), key=lambda t: (["K2", "K3", "native"].index(t[0]), t[1])):
    def cell(x):
        if x is None:
            return "not run (fewer than 8 eligible train items or no item with that many ratings)"
        d = x["mse_minus_ce"]
        pt = f(d["point"]) if d.get("point") is not None else "point not defined (MSE-head CE infinite on some item)"
        return f"{f(x['ce']['ce'])}; {pt} {ci(d) if d.get('lo') is not None else ''}"
    L.append(f"| {kk[0]} | {kk[1]} | {cell(o.get(kk))} | {cell(n.get(kk))} |")
(D / "comparison_tables_N318_12-14-2026.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
