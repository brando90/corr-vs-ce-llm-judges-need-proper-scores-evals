#!/usr/bin/env python3
"""Experiment 79 (12-01-2026), stage 2b: per-item held-out scores of the frozen LoRA judges (panels 11-18 of PROTOCOL.md 5).

No training: the selected-checkpoint predictions of Experiments 24, 25 and 29 are re-scored. Methods per panel:
  ce                 CE-trained LoRA, raw (Exp 29 'ce_raw');
  matched_proper     RPS-trained LoRA, raw ('rps_raw'; the only other proper-loss arm that was trained; it is the matched
                     score on DICES and HelpSteer2 and, since RPS = Brier / 2 at K = 2, on alphaNLI; on ChaosNLI (K = 3,
                     unordered) no Brier-trained LoRA exists; Exp 25 trained no RPS arm, so hs2_llama and the hs2_qwen_ext
                     budgets 4,096 and 8,192 have none);
  pearson            Pearson-trained LoRA, raw ('pearson_raw');
  pearson_logit_cal  Experiment 29's (K+2) logit calibrator (fit_and_apply_cv, use_logits=True, lambda chosen by 4-fold CV
                     RPS on the cal pool) applied to the Pearson LoRA, fitted on the cal pool (b_total / 4 items; with the
                     train and validation pools this method uses 1.00 x b_total ratings, PROTOCOL.md 2);
  uniform            1/K.
Union rule for hs2_qwen_ext (PROTOCOL.md 4.2): budgets 16..2,048 from Exp 24/29 (10 draws), 4,096 and 8,192 from the Exp 25
Qwen3-4B archive (20 draws); Exp 25 draws at 512, 1,024, 2,048 are scored only for a cross-source consistency check.
Before that, the held-out test prompts of the two sources are compared and the run stops on any difference.

Usage: python3 scripts/run_lora_curves.py [--procs 9]. Writes data/derived/lora_items_<panel>.npz,
results/hs2_test_identity_check.txt, results/lora_reproduction_check.csv.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
import lib79  # noqa: E402

EXP = HERE.parent
E24, E25, E29 = [next(EXP.glob(f"{n}_*")) for n in (24, 25, 29)]
PREP = HERE / "data" / "prepared"
DERIVED = HERE / "data" / "derived"
METHODS = ("ce", "matched_proper", "pearson", "pearson_logit_cal", "uniform")
ARM = {"ce": "ce", "matched_proper": "rps", "pearson": "pearson"}
PANELS = {  # name: (panel_id, suite, primary metric, model, list of blocks)
    "chaos3_qwen": (11, "chaos3", "brier", "Qwen3-4B-Instruct-2507"),
    "chaos3_llama": (12, "chaos3", "brier", "Llama-3.1-8B-Instruct"),
    "hs2_qwen": (13, "hs2", "nrps", "Qwen3-4B-Instruct-2507"),
    "hs2_qwen_ext": (14, "hs2", "nrps", "Qwen3-4B-Instruct-2507"),
    "hs2_llama": (15, "hs2", "nrps", "Llama-3.1-8B-Instruct (unsloth)"),
    "alpha2_qwen": (16, "alpha2", "brier", "Qwen3-4B-Instruct-2507"),
    "dices3_qwen": (17, "dices3", "nrps", "Qwen3-4B-Instruct-2507"),
    "dices3_llama": (18, "dices3", "nrps", "Llama-3.1-8B-Instruct"),
}
B8 = [16, 32, 64, 128, 256, 512, 1024, 2048]
B4 = [16, 64, 256, 1024]


def load_c29():
    spec = importlib.util.spec_from_file_location("c29", E29 / "scripts" / "calibrate_and_score_exp29.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def blocks_for(panel):
    """Each block: dict(name, budgets, depth, n_draws, source) where source tells how to find predictions and draws."""
    if panel == "chaos3_qwen":
        return [dict(name="d1", budgets=B8, depth=1, src="e29", npz="chaos3_qwen_predictions.npz"),
                dict(name="d5", budgets=[80, 320, 1280], depth=5, src="e29", npz="chaos3_qwen_predictions.npz")]
    if panel == "chaos3_llama":
        return [dict(name="d1", budgets=B8, depth=1, src="e29", npz="chaos3_llama_predictions.npz")]
    if panel in ("alpha2_qwen", "dices3_qwen", "dices3_llama"):
        return [dict(name="d1", budgets=B4, depth=1, src="e29", npz=f"{panel}_predictions.npz")]
    if panel == "hs2_qwen":
        return [dict(name="e24", budgets=B8, depth=1, src="e24")]
    if panel == "hs2_qwen_ext":
        return [dict(name="e24", budgets=B8, depth=1, src="e24"),
                dict(name="e25", budgets=[4096, 8192], depth=1, src="e25q"),
                dict(name="e25_consistency", budgets=[512, 1024, 2048], depth=1, src="e25q")]
    if panel == "hs2_llama":
        return [dict(name="e25", budgets=B8, depth=1, src="e25l")]
    raise KeyError(panel)


def hs2_test_identity(b29, b25):
    t29 = [b29["suites"]["hs2"]["items"][i] for i in b29["suites"]["hs2"]["splits"]["test_ids"]]
    lines = []
    ok = True
    for study in ("qwen3_4b", "llama31_8b"):
        t25 = [b25["items"][i] for i in b25["studies"][study]["splits"]["test_ids"]]
        same_n = len(t29) == len(t25)
        same_prompt = same_n and all(a["prompt"] == b["prompt"] for a, b in zip(t29, t25))
        same_pair = same_n and all(a["prompt"] == b["prompt"] and a["response"] == b["response"] for a, b in zip(t29, t25))
        same_votes = same_n and all(a["votes"] == b["votes"] for a, b in zip(t29, t25))
        ok &= same_prompt and same_pair and same_votes
        lines.append(f"Exp 24/29 hs2 test set ({len(t29)} responses, {len({a['prompt'] for a in t29})} prompts) versus Exp 25 "
                     f"{study} test set ({len(t25)} responses): same order and prompts {same_prompt}, same (prompt, response) "
                     f"pairs {same_pair}, same human votes {same_votes}")
    lines.append("VERDICT: " + ("identical held-out test prompts, responses and votes; union curve may be built" if ok else
                                "MISMATCH: stop, do not build hs2_qwen_ext"))
    return ok, lines


def run(panel):
    c = load_c29()
    pid, suite_name, primary, model = PANELS[panel]
    b29 = json.loads((PREP / "exp29_bundle.json").read_text())
    S29 = b29["suites"][suite_name]
    gt = c.load_suite_gt(S29)
    K = gt["K"]
    h = gt["h_test"]
    grid = np.arange(K, dtype=float)
    hm = h @ grid
    test_ids29 = gt["test_ids"]
    gkeys = [S29["items"][i]["group_key"] for i in test_ids29]
    b25 = json.loads((PREP / "exp25_bundle.json").read_text()) if suite_name == "hs2" else None
    out = {}
    repro = []
    for blk in blocks_for(panel):
        if blk["src"] == "e29":
            npz = np.load(E29 / "results" / blk["npz"])
            extra = None
            draws = S29["draws"]
            sname = suite_name
        elif blk["src"] == "e24":
            npz = np.load(E29 / "results" / "hs2_qwen_extra_predictions.npz")       # rps arm
            extra = np.load(E24 / "results" / "predictions.npz")                     # ce and pearson arms
            draws = S29["draws"]
            sname = "hs2"
        else:
            study = "qwen3_4b" if blk["src"] == "e25q" else "llama31_8b"
            npz = np.load(E25 / "results" / f"{study}_predictions.npz")
            extra = None
            draws = b25["studies"][study]["draws"]
            sname = "hs2"
        nb, nd = len(blk["budgets"]), len(draws)
        items = np.full((nb, nd, len(METHODS), gt["n_test"], len(lib79.METRICS)), np.nan)
        cors = np.full((nb, nd, len(METHODS), 2), np.nan)
        avail = np.zeros((nb, len(METHODS)), bool)
        for bi, B in enumerate(blk["budgets"]):
            d = blk["depth"]
            for di in range(nd):
                ds = draws[di]
                qs = {"uniform": np.full((gt["n_test"], K), 1.0 / K)}
                for meth, arm in ARM.items():
                    key = f"draw{di}_d{d}_B{B}_{arm}_test"
                    src = npz if key in npz.files else (extra if extra is not None and key in extra.files else None)
                    if src is not None:
                        qs[meth] = src[key].astype(np.float64)
                if "pearson" in qs:
                    key = f"draw{di}_d{d}_B{B}_pearson"
                    src = npz if f"{key}_cal" in npz.files else extra
                    q_cal = src[f"{key}_cal"].astype(np.float64)
                    n_ca = (B // 4) // d
                    p_ca = c._emp_targets(sname, ds, ds["cal_order"][:n_ca], d, K)
                    qs["pearson_logit_cal"], _ = c.fit_and_apply_cv(q_cal, p_ca, qs["pearson"], True)
                for mi, meth in enumerate(METHODS):
                    if meth not in qs:
                        continue
                    avail[bi, mi] = True
                    q = qs[meth]
                    items[bi, di, mi] = lib79.score_all(q, h)
                    es = lib79.floor_probs(q) @ grid
                    if np.ptp(es) > 1e-12:
                        cors[bi, di, mi, 0] = np.corrcoef(es, hm)[0, 1]
                        cors[bi, di, mi, 1] = np.corrcoef(rankdata(es), rankdata(hm))[0, 1]
                    if meth in ("ce", "pearson", "pearson_logit_cal"):     # Exp 29 / Exp 25 scorer, unfloored, for reproduction
                        repro.append((blk["name"], B, di, meth, float(c.rps_per_item(q, h).mean())))
        out[blk["name"]] = dict(budgets=np.array(blk["budgets"]), items=items, cors=cors, avail=avail, n_draws=nd)
    DERIVED.mkdir(parents=True, exist_ok=True)
    flat = {"groups": np.array(gkeys), "counts": np.stack([np.asarray(S29["items"][i]["counts"], float) for i in test_ids29]),
            "methods": np.array(METHODS), "metrics": np.array(lib79.METRICS), "blocks": np.array(list(out))}
    for name, v in out.items():
        for k2, arr in v.items():
            flat[f"{name}__{k2}"] = np.asarray(arr)
    np.savez_compressed(DERIVED / f"lora_items_{panel}.npz", **flat)
    return panel, repro


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=9)
    a = ap.parse_args()
    b29 = json.loads((PREP / "exp29_bundle.json").read_text())
    b25 = json.loads((PREP / "exp25_bundle.json").read_text())
    ok, lines = hs2_test_identity(b29, b25)
    (HERE / "results" / "hs2_test_identity_check.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if not ok:
        sys.exit("hs2 test prompts differ between Exp 24/29 and Exp 25: stopping as PROTOCOL.md 4.2 requires")
    with Pool(a.procs) as pool:
        res = pool.map(run, list(PANELS), chunksize=1)
    # reproduction against Exp 29 scores.csv (and Exp 25 scores.csv for raw arms)
    ref29 = {(r["study"], int(r["depth"]), int(r["b_total"]), r["method"]): float(r["rps"]) for r in csv.DictReader(open(E29 / "results" / "scores.csv"))}
    ref25 = {(r["study"], int(r["b_total"]), r["method"]): float(r["rps"]) for r in csv.DictReader(open(E25 / "results" / "scores.csv"))}
    rows, worst = [], {}
    for panel, repro in res:
        agg = {}
        for blk, B, di, meth, v in repro:
            agg.setdefault((blk, B, meth), []).append(v)
        for (blk, B, meth), vals in sorted(agg.items()):
            mine = float(np.mean(vals))
            m29 = {"ce": "ce_raw", "pearson": "pearson_raw", "pearson_logit_cal": "pearson_logit_cal"}[meth]
            if blk in ("d1", "d5", "e24") and panel != "hs2_qwen_ext":
                study = "hs2_qwen" if blk == "e24" else panel
                key = (study, 5 if blk == "d5" else 1, B, m29)
                ref, src = ref29.get(key), "Exp 29 scores.csv"
            elif blk.startswith("e25") and meth in ("ce", "pearson"):
                key = ("qwen3_4b" if panel == "hs2_qwen_ext" else "llama31_8b", B, m29)
                ref, src = ref25.get(key), "Exp 25 scores.csv"
            else:
                continue
            if ref is None:
                continue
            rows.append([panel, blk, B, meth, f"{mine:.10f}", f"{ref:.10f}", f"{abs(mine - ref):.2e}", src])
            worst[src] = max(worst.get(src, 0.0), abs(mine - ref))
    with open(HERE / "results" / "lora_reproduction_check.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["panel", "block", "b_total", "method", "rps_exp79_unfloored", "rps_reference", "abs_diff", "reference"])
        w.writerows(rows)
    for src, v in worst.items():
        print(f"LoRA reproduction vs {src}: {sum(r[7] == src for r in rows)} cells, largest |diff| {v:.2e}")


if __name__ == "__main__":
    main()
