#!/usr/bin/env python3
"""Experiment 80 parity diagnostic: fresh A100 runs vs archived Experiment 24/29 predictions (same bundle, draws, seeds).

Cells compared (PROTOCOL.md Section 4): qwen3_4b on chaos3 (val-nRPS-selected `_rpssel` arrays, which use Experiment 29's
selection rule), alpha2, dices3, hs2 (Experiment 24 archive, CE and Pearson); llama31_8b on chaos3 (`_rpssel`) and dices3.
llama31_8b on alpha2 has no archive; llama31_8b on hs2 is not comparable (Experiment 25 used its own pools, draws and seeds,
read from experiments/25_*/scripts/prepare_exp25_bundle.py and train_exp25_lora.py lines 948-951).
Writes results/parity_vs_archives.csv and .json. This is a diagnostic; no cell reuses archived arrays.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parent.parent
REPO = EXP.parent.parent
sys.path.insert(0, str(REPO / "src" / "judge_scores"))
from judge_scores import core  # noqa: E402

E29 = next((REPO / "experiments").glob("29_four_objectives_lora_*")) / "results"
E24 = next((REPO / "experiments").glob("24_trained_open_weight_judge_*")) / "results"
BUNDLE = Path("/lfs/skampere1/0/brando9/exp80_cache/exp29_bundle.json")
CELLS = [
    ("qwen3_4b", "chaos3", E29 / "chaos3_qwen_predictions.npz", E29 / "chaos3_qwen_provenance.json", "_rpssel"),
    ("qwen3_4b", "alpha2", E29 / "alpha2_qwen_predictions.npz", E29 / "alpha2_qwen_provenance.json", ""),
    ("qwen3_4b", "dices3", E29 / "dices3_qwen_predictions.npz", E29 / "dices3_qwen_provenance.json", ""),
    ("qwen3_4b", "hs2", E24 / "predictions.npz", E24 / "training_provenance.json", ""),
    ("llama31_8b", "chaos3", E29 / "chaos3_llama_predictions.npz", E29 / "chaos3_llama_provenance.json", "_rpssel"),
    ("llama31_8b", "dices3", E29 / "dices3_llama_predictions.npz", E29 / "dices3_llama_provenance.json", ""),
]


def main() -> None:
    bundle = json.loads(BUNDLE.read_text(encoding="utf-8"))
    rows = []
    for model, suite, arch_npz, arch_prov, suf in CELLS:
        new_npz = EXP / "results" / "predictions" / f"{model}__{suite}.npz"
        if not new_npz.exists():
            rows.append({"model_key": model, "suite": suite, "status": "fresh run missing"})
            continue
        s = bundle["suites"][suite]
        tid = [int(i) for i in s["splits"]["test_ids"]]
        cnt = np.stack([np.asarray(s["items"][i]["counts"], float) for i in tid])
        h = cnt / cnt.sum(1, keepdims=True)
        rule = "brier" if suite in ("chaos3", "alpha2") else "nrps"
        zn, za = np.load(new_npz), np.load(arch_npz)
        prov = json.loads(arch_prov.read_text(encoding="utf-8"))
        sel = {(r["draw_id"], r["b_total"], r["objective"]): (r["selected_lr"], r["selected_step"]) for r in prov["runs"] if r.get("depth", 1) == 1}
        new_prov = json.loads((EXP / "results" / "predictions" / f"{model}__{suite}_provenance.json").read_text(encoding="utf-8"))
        nsel = {}
        for r in new_prov["runs"]:
            nsel[(r["draw_id"], r["b_total"], r["objective"])] = (r.get("rpssel_lr", r["selected_lr"]), r.get("rpssel_step", r["selected_step"]))
        base_diff = float(np.nanmax(np.abs(zn["base_probs"][tid].astype(float) - za["base_probs"][tid].astype(float))))
        for d in range(5):
            for b in (16, 64, 256, 1024):
                for obj in ("ce", "pearson"):
                    kn, ka = f"draw{d}_d1_B{b}_{obj}{suf}_test", f"draw{d}_d1_B{b}_{obj}_test"
                    if kn not in zn.files or ka not in za.files:
                        continue
                    qn, qa = zn[kn].astype(float), za[ka].astype(float)
                    qn, qa = qn / qn.sum(1, keepdims=True), qa / qa.sum(1, keepdims=True)
                    sn = core.scores_vs_distribution(core.floor_probs(qn), h, rule).mean()
                    sa = core.scores_vs_distribution(core.floor_probs(qa), h, rule).mean()
                    rows.append({"model_key": model, "suite": suite, "draw_id": d, "b_total": b, "objective": obj, "status": "ok",
                                 "archive": str(arch_npz.relative_to(REPO)), "max_abs_prob_diff": float(np.abs(qn - qa).max()),
                                 "mean_abs_prob_diff": float(np.abs(qn - qa).mean()), f"test_{rule}_fresh": float(sn),
                                 f"test_{rule}_archive": float(sa), "test_score_diff_fresh_minus_archive": float(sn - sa),
                                 "same_selected_lr_step": nsel.get((d, b, obj)) == sel.get((d, b, obj)),
                                 "base_probs_max_abs_diff_test": base_diff})
    with (EXP / "results" / "parity_vs_archives.csv").open("w", newline="") as f:
        keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("model_key", "suite", "draw_id", "b_total", "objective", "status"), k))
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    summ = {}
    for model, suite, *_ in CELLS:
        rr = [r for r in rows if r["model_key"] == model and r["suite"] == suite and r["status"] == "ok"]
        if rr:
            summ[f"{model}__{suite}"] = {
                "n_compared": len(rr), "base_probs_max_abs_diff_test": rr[0]["base_probs_max_abs_diff_test"],
                "median_max_abs_prob_diff": float(np.median([r["max_abs_prob_diff"] for r in rr])),
                "max_abs_test_score_diff": float(max(abs(r["test_score_diff_fresh_minus_archive"]) for r in rr)),
                "mean_test_score_diff_fresh_minus_archive": float(np.mean([r["test_score_diff_fresh_minus_archive"] for r in rr])),
                "share_same_selected_lr_step": float(np.mean([r["same_selected_lr_step"] for r in rr])),
            }
    summ["not_comparable"] = {"llama31_8b__alpha2": "no archive in the clone", "llama31_8b__hs2": "Experiment 25 used its own pools, draws and seeds"}
    (EXP / "results" / "parity_vs_archives.json").write_text(json.dumps(summ, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summ, indent=2))


if __name__ == "__main__":
    main()
