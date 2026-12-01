#!/usr/bin/env python3
"""Experiment 79 (12-01-2026), stage 1: per-item human floors on every dataset of Experiments 26, 28 and 29/25.

For each item (vote counts c_i, m_i >= 2 votes): the unbiased U-statistic Bayes floors for nRPS and Brier (primary floors,
PROTOCOL.md 4.1 items 2-3), the Miller-Madow entropy diagnostic for CE (asymptotic, not unbiased), the leave-one-vote-out
(LOVO) Laplace-0.5 scores for nRPS, CE, Brier, ind_accuracy, top1_agreement (secondary, upward-biased floor), and the
human-human split-half TVD reference (200 permutations, SeedSequence([20261201, 79, 998, panel_id])).
Datasets: UNT homework (Exp 26, 160 answers, 2 graders), the five Exp 28 subsamples, and the Exp 29 test sets chaos3, alpha2,
dices3, hs2 (the Exp 25 HelpSteer2 test set is the same 1,038 responses; checked in run_lora_curves.py).
Split-half seeds: the panel id of PROTOCOL.md 5 (Exp 28 sets use their d = 1 panel id, shared datasets the first panel).
Writes data/derived/floors_<dataset>.npz and results/lovo_vs_exp29_manifest.txt (cross-check of LOVO nRPS).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
import lib79  # noqa: E402

PREP = HERE / "data" / "prepared"
DERIVED = HERE / "data" / "derived"
E29 = next(HERE.parent.glob("29_*"))


def datasets():
    out = {}
    lab = {json.loads(l)["id"]: json.loads(l)["ratings"] for l in (PREP / "unt" / "labels.jsonl").read_text().splitlines()}
    man = [json.loads(l) for l in (PREP / "unt" / "manifest.jsonl").read_text().splitlines()]
    counts = np.array([np.bincount(lab[r["id"]], minlength=6) for r in man], float)
    out["unt"] = dict(counts=counts, groups=[str(r["assignment"]) for r in man], panel_id=10, K=6, ordinal=True,
                      ids=[r["id"] for r in man])
    labels = json.loads((PREP / "exp28" / "labels.json").read_text())
    for pid, ds in enumerate(("chaosnli_snli", "chaosnli_mnli", "chaosnli_alphanli", "dices350", "dices990")):
        ids = [i for i in labels if i.startswith(ds + "/")]
        out[ds] = dict(counts=np.array([labels[i]["counts"] for i in ids], float), groups=[labels[i]["group"] for i in ids],
                       panel_id=pid, K=len(labels[ids[0]]["counts"]), ordinal=ds.startswith("dices"), ids=ids)
    b = json.loads((PREP / "exp29_bundle.json").read_text())
    for suite, pid in (("chaos3", 11), ("alpha2", 16), ("dices3", 17), ("hs2", 13)):
        S = b["suites"][suite]
        t = S["splits"]["test_ids"]
        out[suite] = dict(counts=np.array([S["items"][i]["counts"] for i in t], float), groups=[S["items"][i]["group_key"] for i in t],
                          panel_id=pid, K=S["K"], ordinal=suite in ("dices3", "hs2"), ids=[str(i) for i in t])
    return out


def main():
    DERIVED.mkdir(parents=True, exist_ok=True)
    man = json.loads((E29 / "results" / "data_manifest.json").read_text())["suites"]
    lines = []
    for name, d in datasets().items():
        c = d["counts"]
        bay = lib79.bayes_floors(c)
        lv = lib79.lovo_floors(c)
        sh = lib79.split_half_tvd(lib79.counts_to_votes(c), d["K"], np.random.SeedSequence([20261201, 79, 998, d["panel_id"]]))
        np.savez_compressed(DERIVED / f"floors_{name}.npz", counts=c, groups=np.array(d["groups"]), ids=np.array(d["ids"]),
                            K=d["K"], panel_id=d["panel_id"], ordinal=d["ordinal"], split_half_tvd=sh,
                            **bay, **{f"lovo_{k}": v for k, v in lv.items()})
        m = c.sum(1)
        print(f"{name}: {len(c)} items, votes/item min {int(m.min())} median {np.median(m):g} max {int(m.max())}; "
              f"nRPS Bayes {bay['nrps_bayes'].mean():.5f} LOVO {lv['nrps'].mean():.5f}; Brier Bayes {bay['brier_bayes'].mean():.5f} "
              f"LOVO {lv['brier'].mean():.5f}; CE LOVO {lv['ce'].mean():.5f} Miller-Madow {bay['ce_miller_madow'].mean():.5f}; "
              f"split-half TVD {sh.mean():.5f}")
        if name in man:
            ref = man[name]["test_set"]["lovo"] if "test_set" in man[name] else man[name]["lovo_test"]
            lines.append(f"{name}: LOVO nRPS Exp 79 {lv['nrps'].mean():.15f} vs Exp 29 manifest {ref['rps']:.15f} "
                         f"(|diff| {abs(lv['nrps'].mean() - ref['rps']):.1e}); LOVO CE {lv['ce'].mean():.15f} vs {ref['ce_nats']:.15f} "
                         f"(|diff| {abs(lv['ce'].mean() - ref['ce_nats']):.1e}); LOVO ind_accuracy {lv['ind_acc'].mean():.15f} vs "
                         f"map_accuracy {ref['map_accuracy']:.15f} (|diff| {abs(lv['ind_acc'].mean() - ref['map_accuracy']):.1e})")
    (HERE / "results" / "lovo_vs_exp29_manifest.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
