"""Experiment 63, part 1: how many judge outputs are invalid (replaced by the uniform forecast under Experiment 28's frozen rule), per judge and set.

Data: the frozen bundle of Experiments 44, 46, 57 (loaded with 44's loader and 57's frozen helpers). No model calls.
Run:  python experiments/63_*/scripts/invalid_outputs.py      Writes ../results/invalid_outputs.csv and ../results/invalid_outputs.md (identical on every run).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXPS = HERE.parents[1]
sys.path.insert(0, str(next(EXPS.glob("44_*/src"))))
import lib44 as L  # noqa: E402
sys.path.insert(0, str(next(EXPS.glob("57_*/scripts"))))
import frozen as Z  # noqa: E402

OUT = HERE.parent / "results"
LABEL = {"chaosnli_snli": "ChaosNLI SNLI", "chaosnli_mnli": "ChaosNLI MNLI-m", "chaosnli_alphanli": "alphaNLI", "dices350": "DICES-350", "dices990": "DICES-990"}
NICE = {"gpt-6-astra": "GPT-6 Astra", "claude-opus-5-5": "Claude Opus 5.5", "kimi-k3": "Kimi K3", "glm-5.3": "GLM 5.3", "deepseek-v4.1-flash": "DeepSeek V4.1 Flash"}


def main():
    bundle, sha = L.load_bundle()
    rows = []
    for name in Z.DATASETS:
        d = bundle[name]
        P, _ = L.forecast_array(d)  # the forecast array the analyses use: uniform for an invalid output (then floored)
        valid = np.asarray(d["judge_valid"], bool)
        n, K = len(P), int(d["K"])
        for j, judge in enumerate(Z.JUDGES):
            inv = int((~valid[:, j]).sum())
            row = dict(dataset=name, judge=judge, items=n, invalid=inv, invalid_share=inv / n)
            if name.startswith("dices"):  # label index 2 is "unsafe"
                row["mean_forecast_unsafe_with_placeholders"] = float(P[:, j, 2].mean())
                row["mean_forecast_unsafe_valid_only"] = float(P[valid[:, j], j, 2].mean()) if valid[:, j].any() else float("nan")
            rows.append(row)
    OUT.mkdir(exist_ok=True)
    fields = ["dataset", "judge", "items", "invalid", "invalid_share", "mean_forecast_unsafe_with_placeholders", "mean_forecast_unsafe_valid_only"]
    with open(OUT / "invalid_outputs.csv", "w") as f:
        f.write(",".join(fields) + "\n")
        for r in rows:
            f.write(",".join("" if r.get(k) is None else (f"{r[k]:.6f}" if isinstance(r.get(k), float) else str(r[k])) for k in fields) + "\n")
    mx = max(rows, key=lambda r: r["invalid_share"])
    md = ["# Experiment 63, part 1: invalid judge outputs per judge and set", "",
          f"Data: the frozen bundle (sha256 {sha[:16]}...); {len(rows)} judge-by-set cells. An invalid output is a response that could not be parsed; Experiment 28's frozen rule replaces it by the uniform forecast. Counts are items, shares are of the set's items (lower is better; 0 means every response was parsed).", "",
          "| Set (items) | " + " | ".join(NICE[j] for j in Z.JUDGES) + " |", "|---|" + "---|" * len(Z.JUDGES)]
    for name in Z.DATASETS:
        rs = [r for r in rows if r["dataset"] == name]
        md.append(f"| {LABEL[name]} ({rs[0]['items']}) | " + " | ".join(f"{r['invalid']} ({100 * r['invalid_share']:.1f}%)" for r in rs) + " |")
    md += ["", f"Largest share in any cell: {100 * mx['invalid_share']:.1f}% ({NICE[mx['judge']]} on {LABEL[mx['dataset']]}).", "",
           "DICES-350 mean forecast probability of \"unsafe\" (percent; the human rate is 32.7%):", "",
           "| Judge | With the placeholders (the number the paper reports) | Over valid outputs only |", "|---|---|---|"]
    for r in [r for r in rows if r["dataset"] == "dices350"]:
        md.append(f"| {NICE[r['judge']]} | {100 * r['mean_forecast_unsafe_with_placeholders']:.1f} | {100 * r['mean_forecast_unsafe_valid_only']:.1f} |")
    (OUT / "invalid_outputs.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
