#!/usr/bin/env python3
"""Generate every number, table and figure in the paper from committed results files.
Run from this folder: python3 scripts/make_tables.py  (reads ../../experiments/*/results*)."""
import csv, glob, json, os
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
EX = HERE.parent.parent / "experiments"
OUT = HERE / "generated"; OUT.mkdir(exist_ok=True)
def g(p): return json.load(open(glob.glob(str(EX / p))[0]))
NAME = {"chaosnli_snli": "ChaosNLI SNLI", "chaosnli_mnli": "ChaosNLI MNLI-m", "chaosnli_alphanli": r"ChaosNLI $\alpha$NLI", "dices350": "DICES-350",
        "dices990": "DICES-990", "mhs_hate": "MHS", "wiki_toxicity": "Wikipedia Toxicity", "popquorn_offensiveness": "POPQUORN", "md_agreement": "MD-Agreement",
        "humicroedit": "Humicroedit", "sbic_offensive": "SBIC", "dynasent_r1": "DynaSent R1", "dynasent_r2": "DynaSent R2"}
S9 = list(NAME)[:9]; S4 = ["humicroedit", "sbic_offensive", "dynasent_r1", "dynasent_r2"]
def f(x, d=2): return ("$-$" if x < 0 else "+") + f"{abs(x):.{d}f}"
def ci(m, lo, hi, sig=False, d=2):
    s = f"{f(m, d)} [{f(lo, d)}, {f(hi, d)}]"; return r"\textbf{" + s + "}" if sig else s
nums = {}
# ---------------- Exp 92 / 93 (nine seen sets)
s93 = g("93_*/results/summary_two_sided_holm.json")
h92 = g("92_*/results/hypotheses.json"); h92a = g("92_*/results_a02/hypotheses.json")
cells92 = list(csv.DictReader(open(glob.glob(str(EX / "92_*/results/part1_cells.csv"))[0])))
H2 = h92["H2"]
rows = []
for s in S9:
    a = s93["H4_raw_A_minus_C"]["exp93"][s]; b = s93["H4_raw_AP_minus_C"]["exp93"][s]; c = s93["H4_raw_A_minus_C"]["exp92_a02_posthoc"][s]
    h2 = H2["per_set"][s]
    dis = "yes" if s in h92a["H1"]["sets_with_dissociation"] else ""
    rows.append(f"{NAME[s]} & {ci(a['diff'], a['lo'], a['hi'], a['sig'])} & {ci(b['diff'], b['lo'], b['hi'], b['sig'])} & {f(c['diff'])} & "
                f"{ci(100*h2['median_judge_cost_low_minus_high'], 100*h2['ci'][0], 100*h2['ci'][1], d=1)} & {dis} \\\\")
nums["h93_sig_spear"] = sum(s93["H4_raw_A_minus_C"]["exp93"][s]["sig"] for s in S9)
nums["h93_sig_pear"] = sum(s93["H4_raw_AP_minus_C"]["exp93"][s]["sig"] for s in S9)
nums["h2_point"] = H2["n_point_low_gt_high"]; nums["h2_holm"] = H2["n_holm_sig_low_gt_high"]
nums["h1_sets"] = h92a["H1"]["sets_with_dissociation"]
open(OUT / "tab_nine.tex", "w").write("\n".join(rows) + "\n")
h3 = s93["H3_cal_A_minus_B"]["exp93"]
nums["h3_93_range"] = [min(h3[s]["diff"] for s in S9), max(h3[s]["diff"] for s in S9)]
nums["h3_93_eq"] = [s for s in S9 if h3[s]["eq1"]]; nums["h3_93_sig"] = [s for s in S9 if h3[s]["sig"]]
for s in ("dices990", "wiki_toxicity"):
    for x in cells92:
        if x["set"] == s: nums[f"cell_{s}_{x['judge']}"] = [round(float(x["spearman"]), 3), round(float(x["raw_skill"]), 3), round(float(x["raw_lo"]), 3), round(float(x["raw_hi"]), 3)]
nums["h92_prereg_verdict"] = h92["main_verdict"]
# ---------------- Exp 94
h94 = g("94_*/results/hypotheses.json"); P94 = h94["H4_primary"]; sec = h94["secondary"]
rows = []
for s in S4:
    sp, pe = P94["vs_spearman"], P94["vs_pearson"]
    n25 = sec["n25_raw_A_minus_C"]; tv = sec["n100_tvd_A_minus_C"]; acc = sec["n100_raw_Acc_minus_C"]
    def cell(v): m = v["per_set_points"][s]; return ci(*m, sig=s in v["holm_sig_proper_better"]) 
    rows.append(f"{NAME[s]} & {cell(sp)} & {sp['p_holm'][s]:.3f} & {cell(pe)} & {pe['p_holm'][s]:.3f} & {f(n25['per_set_points'][s][0])} & {f(tv['per_set_points'][s][0])} & {cell(acc)} \\\\")
open(OUT / "tab_exp94.tex", "w").write("\n".join(rows) + "\n")
nums["e94_verdict"] = P94["verdict"]; nums["e94_pooled"] = h94["pooled_mean_over_sets"]
rows = []
for s in S4:
    v = sec["n100_cal_A_minus_B"]; m = v["per_set_points"][s]
    w = sec["n100_cal_AP_minus_B"]; m2 = w["per_set_points"][s]
    rows.append(f"{NAME[s]} & {ci(*m, sig=s in v['holm_sig_proper_better'])} & {ci(*m2, sig=s in w['holm_sig_proper_better'])} \\\\")
open(OUT / "tab_exp94_h3.tex", "w").write("\n".join(rows) + "\n")
nums["e94_h3_sig_spear"] = sec["n100_cal_A_minus_B"]["holm_sig_proper_better"]; nums["e94_h3_sig_pear"] = sec["n100_cal_AP_minus_B"]["holm_sig_proper_better"]
nums["e94_acc_sig"] = sec["n100_raw_Acc_minus_C"]["holm_sig_proper_better"]; nums["e94_kappa_sig"] = sec["n100_raw_K_minus_C"]["holm_sig_proper_better"]
c94 = list(csv.DictReader(open(glob.glob(str(EX / "94_*/results/part1_cells.csv"))[0])))
nums["e94_cells"] = len(c94); nums["e94_neg"] = sum(float(x["raw_skill"]) < 0 for x in c94); nums["e94_ci_pos"] = sum(float(x["raw_lo"]) > 0 for x in c94)
nums["e94_humi_raw_range"] = [min(float(x["raw_skill"]) for x in c94 if x["set"] == "humicroedit"), max(float(x["raw_skill"]) for x in c94 if x["set"] == "humicroedit")]
pw = h94["pooled_mean_over_sets"]["raw_A_minus_C"]["mean_points_family_weighted"]; pwp = h94["pooled_mean_over_sets"]["raw_AP_minus_C"]["mean_points_family_weighted"]
nums["e94_humi_share_spear"] = P94["vs_spearman"]["per_set_points"]["humicroedit"][0] / 3 / pw
nums["e94_humi_share_pear"] = P94["vs_pearson"]["per_set_points"]["humicroedit"][0] / 3 / pwp
nums["e94_H1"] = h94["H1_descriptive"]
# ---------------- Exp 96
E96 = "96_frontier_*"
hf = g(E96 + "/results_h4f_ow7_codex/hypotheses.json"); ho = g(E96 + "/results_ow7_only_subset_p/hypotheses.json"); pd = g(E96 + "/results_partD_combined.json")
sel = list(csv.DictReader(open(glob.glob(str(EX / E96 / "results_h4f_ow7_codex/part3_selection.csv"))[0])))
c96 = list(csv.DictReader(open(glob.glob(str(EX / E96 / "results_h4f_ow7_codex/part1_cells.csv"))[0])))
rows = []
for s in S4:
    A = hf["H4_primary"]["vs_spearman"]; B = hf["H4_primary"]["vs_pearson"]; O = ho["H4_primary"]["vs_spearman"]
    sh = [r for r in sel if r["set"] == s and r["n_grid"] == "100"][0]
    cx = [x for x in c96 if x["set"] == s and x["judge"].startswith("codex")][0]
    rows.append(f"{NAME[s]} & {ci(*A['per_set_points'][s], sig=s in A['holm_sig_proper_better'])} & {ci(*B['per_set_points'][s], sig=s in B['holm_sig_proper_better'])} & "
                f"{ci(*O['per_set_points'][s], sig=s in O['holm_sig_proper_better'])} & {float(cx['raw_skill']):.3f} & {100*float(sh['share_oracle_raw_A']):.1f}\\% \\\\")
open(OUT / "tab_exp96.tex", "w").write("\n".join(rows) + "\n")
nums["e96_verdict"] = hf["H4_primary"]["verdict"]; nums["e96_ow_verdict"] = ho["H4_primary"]["verdict"]
nums["e96_pooled"] = hf["pooled_mean_over_sets"]; nums["e96_ow_pooled"] = ho["pooled_mean_over_sets"]
nums["e96_n_used_min"] = sorted({r["n_used_min"] for r in sel if r["n_grid"] == "100"})
nums["e96_n25_spear_up"] = hf["secondary"]["n25_raw_A_minus_C"]["holm_sig_proper_better"]; nums["e96_n25_pear_up"] = hf["secondary"]["n25_raw_AP_minus_C"]["holm_sig_proper_better"]
nums["e96_partD"] = {d: {k: v for k, v in pd[d].items() if k in ("judges", "vs_spearman", "vs_pearson", "n100_tvd_A_minus_C")} for d in pd}
# ---------------- Exp 97
s97 = g("97_*/results_summary_holm2.json")
rows = []
for d, lab in (("results_3way_with_V", "3-class nRPS"), ("results_4way_brier_with_V", "4-class Brier")):
    for k, sl in (("raw_V_minus_C", r"Cram\'er's $V$"), ("raw_A_minus_C", "Spearman"), ("raw_AP_minus_C", "Pearson"), ("raw_Acc_minus_C", "accuracy")):
        v = s97[d]["n100"][k]
        rows.append(f"{lab} & {sl} & {ci(*v['dynasent_r1'][:3], sig=v['dynasent_r1'][3] < 0.05)} & {v['dynasent_r1'][3]:.3f} & {ci(*v['dynasent_r2'][:3], sig=v['dynasent_r2'][3] < 0.05)} & {v['dynasent_r2'][3]:.3f} \\\\")
open(OUT / "tab_exp97.tex", "w").write("\n".join(rows) + "\n")
# ---------------- figure: Exp 93 (seen), Exp 94 (confirmatory), Exp 96 (frontier) vs Spearman at n = 100
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
items = []
for s in S9:
    a = s93["H4_raw_A_minus_C"]["exp93"][s]; items.append(("Exp 93 (seen): " + NAME[s].replace("$\\alpha$", "alpha"), a["diff"], a["lo"], a["hi"], "tab:gray"))
for s in S4:
    m = P94["vs_spearman"]["per_set_points"][s]; items.append(("Exp 94 (prereg.): " + NAME[s], *m, "tab:blue"))
for s in S4:
    m = hf["H4_primary"]["vs_spearman"]["per_set_points"][s]; items.append(("Exp 96 (+frontier): " + NAME[s], *m, "tab:orange"))
fig, ax = plt.subplots(figsize=(6.4, 5.2))
for i, (lab, m, lo, hi, col) in enumerate(items[::-1]):
    ax.errorbar(m, i, xerr=[[max(0, m - lo)], [max(0, hi - m)]], fmt="o", color=col, ms=4, capsize=2)
ax.set_yticks(range(len(items))); ax.set_yticklabels([x[0] for x in items[::-1]], fontsize=7)
ax.axvline(0, color="k", lw=0.8); ax.set_xscale("symlog", linthresh=10); ax.grid(True)
ax.set_xlabel("regret(Spearman-selected) minus regret(proper-selected), skill points, n = 100")
fig.tight_layout(); fig.savefig(HERE / "figures" / "fig_forest_h4.pdf")

print(json.dumps(nums, indent=0, default=float)[:6000])

# ---------------- TikZ version of the same figure (text file, compiles with plain tikz)
import math
def T(x):
    return x / 10 if abs(x) <= 10 else math.copysign(1 + math.log10(abs(x) / 10), x)
U, H = 2.3, 0.33
col = {"tab:gray": "gray", "tab:blue": "blue!70!black", "tab:orange": "orange!90!black"}
L = [r"\begin{tikzpicture}[font=\scriptsize]"]
n = len(items); xmin, xmax = T(-10), T(110)
TICKS = (-10, -5, 0, 5, 10, 30, 100)
for t in TICKS:  # gridlines at every tick (numeric axes carry gridlines)
    if t != 0: L.append(rf"\draw[gray!30,very thin] ({T(t)*U:.3f},-0.35) -- ({T(t)*U:.3f},{(n-1)*H+0.2:.3f});")
L.append(rf"\draw[thin] ({T(0)*U:.3f},-0.35) -- ({T(0)*U:.3f},{(n-1)*H+0.2:.3f});")
for i, (lab, m, lo, hi, c) in enumerate(items):
    y = (n - 1 - i) * H; cc = col[c]
    L.append(rf"\draw[{cc}] ({T(lo)*U:.3f},{y:.3f}) -- ({T(hi)*U:.3f},{y:.3f});")
    L.append(rf"\fill[{cc}] ({T(m)*U:.3f},{y:.3f}) circle (1.4pt);")
    lab = lab.replace("alpha", r"$\alpha$")
    L.append(rf"\node[anchor=east] at ({xmin*U-0.1:.3f},{y:.3f}) {{{lab}}};")
L.append(rf"\draw ({xmin*U:.3f},-0.35) -- ({xmax*U:.3f},-0.35);")
for t in TICKS:
    L.append(rf"\draw ({T(t)*U:.3f},-0.35) -- ({T(t)*U:.3f},-0.43) node[below] {{{t}}};")
L.append(rf"\node at ({(xmin+xmax)/2*U:.3f},-0.95) {{correlation-selected minus proper-selected regret (skill points, $n=100$; symmetric-log axis)}};")
L.append(r"\end{tikzpicture}")
open(HERE / "figures" / "fig_forest_h4.tex", "w").write("\n".join(L) + "\n")

json.dump(nums, open(OUT / "numbers.json", "w"), indent=1, default=float)
