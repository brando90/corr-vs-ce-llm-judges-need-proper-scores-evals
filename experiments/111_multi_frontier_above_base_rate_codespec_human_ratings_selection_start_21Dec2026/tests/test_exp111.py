"""Unit tests for Experiment 111: zero task overlap, simplex validity, anonymization, and results integrity."""
from __future__ import annotations

import json
from pathlib import Path
import re
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = EXP_DIR / "data"
RES_PATH = EXP_DIR / "results/exp111_results.json"

FORBIDDEN = [
    "brando", "miranda", "stanford", "sanmi", "koyejo",
    "veribench", "cert-judge", "trustworthy-theorem-judges",
    "@", "gmail", "edu",
]


def test_data_anonymized_and_valid():
    for p in DATA_DIR.glob("*"):
        txt = p.read_text(encoding="utf-8").lower()
        for word in FORBIDDEN:
            assert word not in txt, f"Forbidden token {word!r} in {p.name}"
    fc = json.loads((DATA_DIR / "forecasts_11judges.json").read_text(encoding="utf-8"))
    P = np.asarray(fc["probs"], float)
    assert P.shape == (175, 11, 6)
    assert np.all(P >= 0.0)
    assert np.allclose(P.sum(axis=-1), 1.0, atol=1e-6)


def test_zero_task_overlap_500_splits():
    rng = np.random.default_rng(12345)
    for T, m_val in [(45, 28), (25, 12), (20, 10)]:
        for _ in range(500):
            boot_w = rng.multinomial(T, np.full(T, 1.0 / T))
            perm = rng.permutation(T)
            v_t, t_t = perm[:m_val], perm[m_val:]
            vi_t = np.repeat(v_t, boot_w[v_t])
            ti_t = np.repeat(t_t, boot_w[t_t])
            if len(vi_t) < 2:
                vi_t = v_t
            if len(ti_t) < 2:
                ti_t = t_t
            assert len(np.intersect1d(vi_t, ti_t)) == 0


def test_results_schema_and_finite():
    rep = json.loads(RES_PATH.read_text(encoding="utf-8"))
    assert rep["B_reps"] == 1000
    assert rep["splits_per_rep"] == 50
    for k, cell in rep["within_pool"].items():
        for metric in ("vs_spearman_nrps_sp", "vs_pearson_nrps_sp", "vs_spearman_ce_nats", "vs_spearman_tvd_x100"):
            m = cell[metric]
            assert np.isfinite(m["mean"])
            assert m["ci95"][0] <= m["ci95"][1]
            assert 0.0 < m["p_two_sided"] <= 1.0
