"""Read only frozen numeric tables. Regenerate POOL_AUDIT.md with Python 3.10+."""
import csv
import json
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPTS = HERE.parent
COMPS = ("spearman", "pearson")
GROUPS = {
    "frontier": ("Frontier", "frontier_exp93_9", 9, 5),
    "open_weight": ("Open-weight", "open_weight_all_7", 7, 7),
}


def folder(number):
    path, = EXPTS.glob(f"{number}_*")
    return path


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def check(valid, label):
    if not valid:
        raise ValueError(label)


def same(x, y, label):
    check(math.isclose(x, y, rel_tol=0, abs_tol=1e-10), label)


def inputs():
    """Recover both contrasts and the roster actually listed for each panel."""
    panel = {}
    sources = []
    for n in (93, 94):
        sub = folder(n) / "results"
        roster_file = sub / "part1_cells.csv"
        selection_file = sub / "part3_selection.csv"
        sources.extend((roster_file, selection_file))
        cells = rows(roster_file)
        selected = [r for r in rows(selection_file) if r["n_grid"] == "100"]
        check(len(selected) == {93: 9, 94: 4}[n], "Unexpected panel count")
        for r in selected:
            name = r["set"]
            check(name not in panel, f"Duplicate panel {name}")
            judges = tuple(i["judge"] for i in cells if i["set"] == name)
            panel[name] = (f"Exp{n}", judges, 100*float(r["raw_A_minus_C"]),
                           100*float(r["raw_AP_minus_C"]))
            if name == "mhs_hate":
                mhs = float(r["n_used_mean"]), int(r["n_used_min"])
            else:
                check(int(r["n_used_min"]) == 100, f"Unexpected cap on {name}")
    primary = folder(98) / "primary_cpu/results_12-17-2026/primary_results.json"
    sources.append(primary)
    frozen = json.loads(primary.read_text())
    check(frozen["design"]["n_labeled"] == 100, "Unexpected budget")
    for name, entry in frozen["selector_summary"].items():
        check(name not in panel and entry["n_used_min"] == 100, name)
        judges = tuple(frozen["judges"])
        check(set(judges) == set(frozen["sets"][name]["judges"]), name)
        panel[name] = ("Exp98", judges, *(entry["diff"]["rps|"+c]["mean"] for c in COMPS))
    return panel, sources, mhs


def audit():
    panel, sources, mhs = inputs()
    synthesis = folder(101) / "results/meta_analysis_16sets.json"
    ref = json.loads(synthesis.read_text())
    data = ref["datasets"]
    check(len(data) == len(panel) == len({r["set"] for r in data}) == 16, "Panel count")
    summary, rosters, detail = [], [], []
    for key, (label, subgroup, count, width) in GROUPS.items():
        group = [r for r in data if r["pool"] == key]
        check(len(group) == count, key)
        roster = panel[group[0]["set"]][1]
        check(len(set(roster)) == len(roster) == width, key)
        rosters.append(f"- **{label}** ({width} judges) " + ", ".join(f"`{j}`" for j in roster) + ".")
        values = []
        for r in group:
            name = r["set"]
            exp, judges, sp, pe = panel[name]
            check(exp == r["exp"] and judges == roster, f"Different roster for {name}")
            check((key == "frontier") == (exp == "Exp93"), f"Different pool for {name}")
            same(sp, r["spearman"]["mean"], name)
            same(pe, r["pearson"]["mean"], name)
            values.append((sp, pe))
            detail.append(f"| {label} | {exp[3:]} | `{name}` | {sp:+.3f} | {pe:+.3f} |")
        for comp, x in zip(COMPS, zip(*values)):
            mean, med = statistics.mean(x), statistics.median(x)
            pos = sum(v > 0 for v in x)
            prior = ref["subgroups"][comp][subgroup]
            same(mean, prior["eq_mean"], comp)
            same(med, prior["eq_median"], comp)
            check(pos == prior["n_pos"] and len(x) == prior["k"], comp)
            summary.append(f"| {label} | {comp.title()} | {mean:+.2f} | {med:+.2f} | "
                           f"{min(x):+.2f} to {max(x):+.2f} | {pos}/{count} |")
    links = [f"- [Experiment {f.parts[0].split('_')[0]} · {f.name}](../{f})"
             for f in (path.relative_to(EXPTS) for path in sources + [synthesis])]
    sections = [
        "# Two judge pools in the 16-panel synthesis (12-25-2026)",
        "**Doc link** [Pool audit](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/"
        + HERE.name + "/POOL_AUDIT.md)",
        "**TLDR** As of 12-25-2026, this post hoc audit found two distinct rosters of judge model identifiers "
        "among the 16 previously analyzed panels. Nine panels used the same five frontier judges. Four panels "
        "in Experiment 94 and three in Experiment 98 used the same seven open-weight judges.",
        "## Held-out loss of the correlation choice minus the proper-score choice",
        "The table weights every panel equally within its pool. Each entry is in skill points. "
        "Positive values favor proper selection. Ranges show the smallest and largest panel means. "
        "Positive counts refer to signs alone.",
        "\n".join(["| Judge pool | Correlation selector | Mean | Median | Range | Positive panels |",
                   "|---|---|---:|---:|---:|---:|", *summary]),
        "The two fixed judge pools cover different tasks and elicitation settings. The open-weight mean is sensitive "
        "to Humicroedit. These summaries describe observed panels only. Two pools provide no basis here for "
        "between-pool inference. We calculated no new hypothesis tests or confidence intervals.",
        "## Reading the differences",
        "Every selector compared all judges in its pool without training. It used one sampled vote per distinct "
        f"validation item, targeting 100 votes. Measuring Hate Speech averaged {mhs[0]:.3f} votes with a minimum of "
        f"{mhs[1]}. Each split evaluated both selections on the same held-out items. For that split, divide the "
        "correlation choice's loss minus the proper choice's loss by the held-out loss of the validation-half "
        "rating frequencies, then multiply by 100. One point represents 1% of that reference loss. "
        "The panel means average these differences over the original splits and bootstrap draws.",
        "The proper selector minimizes normalized ranked probability score (mean squared cumulative probability "
        "error across nonterminal rating cutpoints, 0 to 1) or, for the three ChaosNLI panels, multiclass Brier "
        "score (summed squared probability error against the observed category, 0 to 2). Lower loss is better. "
        "The other selectors maximize Spearman or Pearson correlation of expected ratings with votes. "
        "The two nominal ChaosNLI panels (`chaosnli_snli` and `chaosnli_mnli`) average one-versus-rest correlations.",
        "## Model identifiers and original panel means",
        "\n".join(rosters),
        "\n".join(["| Pool | Experiment | Panel identifier | Spearman choice minus proper, points | Pearson choice minus proper, points |",
                   "|---|---:|---|---:|---:|", *detail]),
        "Experiment 93 reused previously examined panels. The Humicroedit row uses Experiment 94's original "
        "edit-level splits. The [source-headline reanalysis](results.md) is separate. An advantage over another "
        "selector can occur even when a constant forecast has lower loss than the selected judge.",
        "## Reproduce",
        "Run `python3 audit_pools.py` in this directory. The script checks all 32 source means against Experiment "
        "101 before rounding and verifies roster membership for every panel. It checks the equal-weight means, "
        "medians and counts against the recorded subgroups. The original random-effects estimates use different weights.",
        "\n".join(links),
    ]
    return "\n\n".join(sections) + "\n"


if __name__ == "__main__":
    report = audit()
    (HERE / "POOL_AUDIT.md").write_text(report)
    print(report)
