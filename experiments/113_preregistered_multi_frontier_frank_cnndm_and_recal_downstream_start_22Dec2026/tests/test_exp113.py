"""Unit tests for Exp 113A (manifest strata, batch disjointness, logit-shift, bootstrap) and 113B."""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

EXP113_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP113_DIR / "scripts"))
import build_manifest_exp113 as BM
import elicit_frontier_exp113 as EL
import run_exp113 as R113
import run_exp113_hs2_recal_downstream as R113B


def test_manifest_and_zero_article_batch_collisions(tmp_path):
    out = tmp_path / "m.json"
    p = BM.build_manifest(out_path=out)
    assert p["n_articles"] == 198
    assert p["n_tasks"] == 594
    assert p["no_texts_or_labels_in_git"] is True
    for t in p["tasks"]:
        assert "article" not in t and "summary" not in t and "counts" not in t
    batches = EL.make_disjoint_batches(p["tasks"], batch_size=18)
    assert sum(len(b) for b in batches) == 594
    for b in batches:
        arts = [x["article_hash"] for x in b]
        assert len(arts) == len(set(arts))


def test_binary_and_ordinal_logit_shift_recovery():
    rng = np.random.default_rng(113)
    # Binary logit-shift recovers prevalence
    p_raw = np.clip(rng.uniform(0.1, 0.9, size=(3, 200)), 1e-4, 1 - 1e-4)
    y = (rng.random(200) < 0.75).astype(np.float64)
    delta = R113.fit_logit_shift(p_raw, y)
    P_raw = np.stack([1.0 - p_raw, p_raw], axis=-1)
    P_rc = R113.apply_logit_shift(P_raw, delta)
    assert np.allclose(P_rc[:, :, 1].mean(axis=1), y.mean(), atol=1e-3)

    # Ordinal logit-shift recovers mean grade
    P5 = R113B.floor_renorm(rng.dirichlet([1.0] * 5, size=(3, 150)))
    y5 = rng.integers(0, 5, size=150)
    d5 = R113B.fit_ordinal_logit_shift(P5, y5)
    P5_rc = R113B.apply_ordinal_logit_shift(P5, d5)
    assert np.allclose((P5_rc @ R113B.VALUES).mean(axis=1), y5.mean(), atol=1e-2)


def test_synthetic_exp113a_pipeline():
    rng = np.random.default_rng(1130)
    G, m, J = 40, 3, 4
    N = G * m
    groups = np.repeat(np.arange(G), m)
    P = R113.floor_renorm(rng.dirichlet([1.0, 1.0], size=(J, N)))
    C = rng.multinomial(3, [0.45, 0.55], size=N).astype(np.float64)
    res = R113.run_bootstrap(P, C, groups, [25, 100], reps=8, splits=5, seed=7, workers=1, run_recal_downstream=True)
    assert res["headline_verdict_n100"] in {"CONFIRMED", "REFUTED", "INCONCLUSIVE"}
    assert "vs_spearman_nrps_sp" in res["secondary_recal_n100"]
    assert "top1_article_acc" in res["secondary_downstream_n100"]
