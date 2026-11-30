"""Writes results/real_data_main.md from results/real_data_main.json and real_data_sensitivity.json."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "results"
m = json.loads((R / "real_data_main.json").read_text())
sens = json.loads((R / "real_data_sensitivity.json").read_text())
LAB = {"chaosnli_snli": "ChaosNLI SNLI", "chaosnli_mnli": "ChaosNLI MNLI-m", "chaosnli_alphanli": "ChaosNLI alphaNLI (K=2)",
       "dices350": "DICES-350", "dices990": "DICES-990"}
NAMES = {"pearson_fit": "Pearson-fit", "spearman_fit": "Spearman-fit", "brier_fit": "Brier-fit", "rps_fit": "RPS-fit",
         "ce_fit": "CE-fit", "corr_ls_tilt": "Pearson-fit + LS + tilt", "corr_ls_maxent": "Pearson-fit + LS + max-ent",
         "select_pearson": "raw judge chosen by Pearson", "select_spearman": "raw judge chosen by Spearman",
         "select_proper": "raw judge chosen by proper risk", "base_rate": "base rate (train marginal)"}
L = []
L.append("## Primary paired differences (held-out test primary risk; positive = the primary proper fit is better)\n")
L.append("| Set | primary rule | test items | C1: Pearson-fit minus proper fit [95% CI], Holm p | C2: Pearson-fit+LS+tilt minus proper fit [95% CI], Holm p | Spearman-fit minus proper fit [95% CI] |")
L.append("|---|---|---|---|---|---|")
for s in m["sets"]:
    d = s["diffs"]
    f = lambda e: f"{e['estimate']:+.4f} [{e['lo']:+.4f}, {e['hi']:+.4f}]"
    L.append(f"| {LAB[s['dataset']]} | {s['primary']} | {s['n_test']} | {f(d['C1_pearson_minus_proper'])}, {d['C1_pearson_minus_proper']['p_holm']:.3g} | "
             f"{f(d['C2_corr_ls_tilt_minus_proper'])}, {d['C2_corr_ls_tilt_minus_proper']['p_holm']:.3g} | {f(d['S_spearman_minus_proper'])} |")
L.append("\n## Held-out test metrics per method\n")
L.append("Brier, nRPS (normalized ranked probability score), CE (cross-entropy) and TVD (mean total variation distance to the item's empirical rating distribution): lower is better. Skill = 1 - risk / base-rate risk: higher is better, 0 = base rate. Pearson and Spearman: readout E_q[r] against the item's mean human rating, higher is better.\n")
for s in m["sets"]:
    L.append(f"### {LAB[s['dataset']]} (train {s['n_train']} items, test {s['n_test']} items; selections: " +
             ", ".join(f"{NAMES[k]} = {v}" for k, v in s["selected"].items()) + ")\n")
    L.append("| method | Brier | nRPS | CE | TVD | skill (primary) | Pearson | Spearman | fitted tau |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for k, v in s["methods"].items():
        tau = s["fitted"].get(k, {}).get("tau")
        L.append(f"| {NAMES[k]} | {v['brier']:.4f} | {v['nrps']:.4f} | {v['ce']:.4f} | {v['tvd']:.4f} | {v['skill_' + s['primary']]:+.4f} | "
                 f"{v['pearson']:.4f} | {v['spearman']:.4f} | {'' if tau is None else f'{tau:.3f}'} |")
    L.append("")
L.append("## Sensitivity: ten more random splits per set (no bootstrap)\n")
L.append("| Set | splits with C1 > 0 | splits with C2 > 0 | C1 range | C2 range |")
L.append("|---|---|---|---|---|")
for ds in LAB:
    r = [x for x in sens if x["dataset"] == ds]
    c1 = [x["C1"] for x in r]; c2 = [x["C2"] for x in r]
    L.append(f"| {LAB[ds]} | {sum(v > 0 for v in c1)}/10 | {sum(v > 0 for v in c2)}/10 | {min(c1):+.4f} to {max(c1):+.4f} | {min(c2):+.4f} to {max(c2):+.4f} |")
(R / "real_data_main.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
