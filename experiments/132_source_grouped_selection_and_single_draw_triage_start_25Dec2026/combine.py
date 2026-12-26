"""Apply one Holm family across the four prespecified comparisons of Experiment 132."""
import json
from math import isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent


def holm(pvalues):
    if not pvalues or any(not isfinite(p) or not 0 <= p <= 1 for p in pvalues):
        raise ValueError("Missing or invalid p-value")
    result = [0.] * len(pvalues)
    running = 0.
    for position, i in enumerate(sorted(range(len(pvalues)), key=pvalues.__getitem__)):
        running = max(running, (len(pvalues) - position) * pvalues[i])
        result[i] = min(1., running)
    return result


def combine(a, b):
    if (a["draws"], a["splits_per_draw"], a["budget"], b["validation_draws"],
        b["votes_per_draw"], b["bootstrap_replicates"], b["all"]["invalid_draws"]) != (
            1000, 50, 100, 2000, 100, 10000, 0):
        raise ValueError("Incomplete primary design")
    rows = []
    for arm in ("A", "B"):
        for name in ("spearman", "pearson"):
            if arm == "A":
                entry = a["primary"]["contrasts"][name]
                gain, ci, pval = entry["mean"], entry["ci95"], entry["p_raw"]
                order = name + " minus proper"
            else:
                entry = b["all"][name]["primary_proper_minus_switch"]
                gain, ci, pval = entry["gain_sp"], entry["ci95_sp"], entry["p_unadjusted"]
                order = "proper minus switch using " + name
            if not all(map(isfinite, [gain, *ci])) or len(ci) != 2 or ci[0] > ci[1]:
                raise ValueError("Invalid estimate")
            rows.append(dict(arm=arm, order=order, points=gain, pointwise_95=ci, p=pval))
    for row, adj in zip(rows, holm([r["p"] for r in rows])):
        row.update(p_holm=adj, supports_positive_gain=bool(adj < .05 and row["points"] > 0))
    return rows


if __name__ == "__main__":
    rows = combine(*(json.loads((HERE / f"results_{arm}.json").read_text()) for arm in "ab"))
    text = json.dumps(rows, indent=2, allow_nan=False)
    (HERE / "primary.json").write_text(text + "\n")
    print(text)
