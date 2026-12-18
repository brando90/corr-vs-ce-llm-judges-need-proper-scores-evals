"""Render the registered results and keep the two secondary families separate."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_aggregates import read, verify, need

SETS = {"helpsteer2": "HelpSteer2", "summeval_consistency": "SummEval consistency", "mtbench_human": "MT-Bench"}
TARGETS = {"rps": "RPS skill points", "ce": "Cross-entropy in nats", "tvd": "Total variation distance × 100"}
COMP = ("spearman", "pearson")


def adjusted(r, t):
    p = {(s, c): r["selector_summary"][s]["diff"][t + "|" + c]["p_two_sided"]
         for s in SETS for c in COMP}
    corrected = {}
    high = 0
    for i, k in enumerate(sorted(p, key=p.get)):
        high = max(high, min(1., p[k] * (len(p) - i)))
        corrected[k] = high
    if t == "rps":
        need({s + "|" + c: x for (s, c), x in corrected.items()} ==
             r["decision"]["holm_adjusted_p"], "primary p-values")
    return corrected


def interval(m, ci):
    if m is None:
        return "unavailable"
    if ci is None:
        return f"{m:.4f} [unavailable]"
    return f"{m:.4f} [{ci[0]:.4f}, {ci[1]:.4f}]"


def report(r):
    out = ["# Experiment 98 primary analysis, 12-17-2026", "",
           "The registered decision is **" + r["decision"]["verdict"] + "**. This working report awaits independent review.",
           "", "## Selecting a judge", "",
           "We selected one of seven judges using 100 distinct tasks with one human rating each. "
           "We then measured regret on separate source groups. Regret is the selected judge’s loss above the best judge in this pool on those groups. "
           "Each difference subtracts the regret under ranked probability score (RPS) selection from the regret under correlation selection. "
           "A positive difference favors selecting by RPS. The primary scale divides RPS regret by the base-rate forecast’s test RPS and multiplies by 100.",
           "", "The intervals cover the middle 95% of 1,000 source-group bootstrap means, each averaging 50 splits. "
           "The two-sided sign-tail p-values use the registered plus-one correction. "
           "Each block adjusts its six p-values together by Holm’s method. Only the RPS block determines the decision.", ""]
    for t, label in TARGETS.items():
        adj = adjusted(r, t)
        out += ["### " + label + (" (primary)" if t == "rps" else " (secondary)"), "",
                "| Dataset | Selection comparator | Difference [95% interval] | Two-sided p | Holm p |",
                "|---|---|---:|---:|---:|"]
        for s, name in SETS.items():
            for c in COMP:
                x = r["selector_summary"][s]["diff"][t + "|" + c]
                ii = interval(x["mean"], (x["lo"], x["hi"]))
                out.append(f"| {name} | {c.title()} | {ii} | {x['p_two_sided']:.4f} | {adj[s, c]:.4f} |")
        out.append("")
    out += ["## Absolute scores", "",
            "Each task receives equal weight. The intervals are pointwise 95% source-group bootstrap intervals. "
            "Lower values are better for RPS, cross-entropy (CE) and total variation distance (TVD). "
            "Spearman and Pearson compare expected ratings. No hypothesis test applies to these descriptive estimates.", ""]
    for s, name in SETS.items():
        d = r["sets"][s]
        out += ["### " + name, "",
                f"{d['n_tasks']:,} tasks from {d['n_groups']:,} groups, {d['n_votes']:,} ratings, {d['K']} response categories.", "",
                "| Judge | RPS | CE (nats) | TVD | Spearman | Pearson |",
                "|---|---:|---:|---:|---:|---:|"]
        for judge in r["judges"]:
            row = d["judges"][judge]
            cells = [interval(row[k], row["ci95"][k]) for k in ("rps", "ce", "tvd", *COMP)]
            out.append("| " + judge + " | " + " | ".join(cells) + " |")
        out += ["", "### Selection checks for " + name, ""]
        o = r["selector_summary"][s]
        need(o["n_used_min"] == o["n_used_max"] == 100, "complete pools")
        out += ["Every split used 100 labeled tasks. Minimum, median and maximum all equal 100.", "",
                "| Selection rule | Ties (%) | Undefined (%) |",
                "|---|---:|---:|"]
        for k in ("rps", *COMP):
            out.append(f"| {k.title() if k != 'rps' else 'RPS'} | {100*o['tie_rate'][k]:.4f} | {100*o['undefined_rate'][k]:.4f} |")
        out.append("")
    out += ["## Scope", "",
            "This analysis concerns seven fixed judges and the three analysis splits. "
            "Several tasks can come from the same source. Resampling does not increase the number of independent sources. "
            "The pilot was separate. These results do not evaluate a new judge, a smaller rating budget or a training objective.", "",
            "[Protocol](../../PROTOCOL.md) · [Validation](validation.json) · [Analysis](primary_results.json) · "
            "[Original table](PRIMARY_TABLE.md) · [Completion hashes](completed.json) · [Checks](../README.md)"]
    return "\n".join(out)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    verify(folder)
    print(report(read(folder / "primary_results.json")))
