"""Deterministic checks for Experiment 81 (PROTOCOL.md Section 7, item 2). Run from the repository root:
    python -m pytest -q experiments/81_*/tests/test_exp81.py
Real-data tests skip with a printed reason if scripts/verify_pins.py has not built ../_build/.
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
import lib81 as L  # noqa: E402

HAVE_DATA = (L.BUILD / "e28prep" / "labels.json").exists() and (L.BUILD / "e23inputs" / "summeval_relevance.npz").exists()
needs_data = pytest.mark.skipif(not HAVE_DATA, reason="run scripts/verify_pins.py first (builds _build/e28prep and _build/e23inputs)")


def synth(J_kind, N=150, K=3, R=60, seed=0, group_size=1):
    """Synthetic set in the loader's format. Judge 0 forecasts the true law; the others are uninformative or identical copies."""
    rng = np.random.default_rng(seed)
    p = rng.dirichlet(np.full(K, 0.4), size=N)
    counts = np.stack([rng.multinomial(R, pi) for pi in p])
    if J_kind == "identical":
        Q = np.stack([p] * 4, axis=1)
    else:
        Q = np.stack([p, p[rng.permutation(N)], np.full((N, K), 1.0 / K), p[::-1]], axis=1)
    Q = L.floor_probs(Q)
    gid = np.arange(N) // group_size
    return dict(K=K, ids=[str(i) for i in range(N)], gid=gid, group_names=[str(g) for g in np.unique(gid)], counts=counts, Q=Q,
                invalid=np.zeros(Q.shape[:2], bool), judges=[f"j{k}" for k in range(Q.shape[1])], pools={"R1": list(range(Q.shape[1]))},
                rule="brier", index=0)


@pytest.mark.parametrize("kind", ["2way", "3way"])
def test_zero_regret_when_all_pool_judges_identical(kind):
    d = synth("identical")
    for draw in range(3):
        r = L.run_draw(d, d["pools"]["R1"], kind, 20, np.random.default_rng(draw))
        regrets = [v for k, v in r.items() if k.endswith(":regret") and "uncal" not in k]
        assert regrets and all(abs(v) < 1e-12 for v in regrets)


@pytest.mark.parametrize("kind,n", [("2way", 60), ("3way", 40)])
def test_synthetic_oracle_recovery(kind, n):
    """With one judge equal to the true law, the calibrated test oracle is that judge and raw proper-score selection finds it."""
    d = synth("mixed", seed=1)
    hits_C, hits_oracle = 0, 0
    for draw in range(12):
        r = L.run_draw(d, d["pools"]["R1"], kind, n, np.random.default_rng(100 + draw))
        key = "path_C" if kind == "2way" else "path_C|nocal"
        hits_C += r[f"{key}:pick"] == "j0"
        hits_oracle += (r["oracle"] if kind == "2way" else r["oracle|nocal"]) == "j0"
    assert hits_oracle == 12
    assert hits_C >= 11


def test_group_folds_have_no_group_leakage():
    rng = np.random.default_rng(0)
    gid = np.repeat(np.arange(7), 16)
    L_items = rng.choice(len(gid), 40, replace=False)
    folds, nf = L.group_folds(gid[L_items], np.random.default_rng(1))
    assert nf == 3
    for g in np.unique(gid[L_items]):
        assert len(set(folds[gid[L_items] == g])) == 1
    assert set(folds) == {0, 1, 2}
    f2, nf2 = L.group_folds(np.array([3, 3, 5, 5, 5]), np.random.default_rng(2))
    assert nf2 == 2 and len(set(f2[:2])) == 1 and len(set(f2[2:])) == 1 and f2[0] != f2[2]
    f1, nf1 = L.group_folds(np.array([4, 4, 4]), np.random.default_rng(3))
    assert nf1 == 1


def test_path_B_fallback_with_one_group():
    d = synth("mixed", N=48, group_size=16)  # 3 groups: R1 split puts 1 group in the pool
    r = L.run_draw(d, d["pools"]["R1"], "2way", 10, np.random.default_rng(0))
    assert r["path_B_fallback"] == 1 and r["groups_per_part"] == "1/2"


def test_three_way_split_sizes_and_small_part_rule():
    assert L.split_sizes_3way(150) == (45, 52, 53)
    assert L.split_sizes_3way(15) == (5, 5, 5)
    d = synth("mixed", N=12 * 4, group_size=4)  # 12 groups -> 4/4/4 -> skipped
    r = L.run_draw(d, d["pools"]["R1"], "3way", 10, np.random.default_rng(0))
    assert r["skipped"] and r["groups_per_part"] == (4, 4, 4)


def test_undefined_correlation_is_minus_infinity_and_ties_go_to_first_judge():
    assert L.pearson_or_neg_inf(np.ones(5), np.arange(5)) == -np.inf
    assert L.pearson_or_neg_inf(np.arange(5), np.ones(5)) == -np.inf
    assert L.spearman_or_neg_inf(np.ones(5), np.arange(5)) == -np.inf
    assert int(np.argmax(np.array([-np.inf, -np.inf]))) == 0
    assert np.isnan(L.corr_or_nan(np.ones(4), np.arange(4)))


def test_single_ratings_follow_each_items_histogram():
    counts = np.array([[1, 0, 3], [0, 5, 0], [2, 2, 0]])
    rng = np.random.default_rng(0)
    draws = np.stack([L.single_ratings(rng, counts) for _ in range(40000)])
    freq = np.stack([np.bincount(draws[:, i], minlength=3) / len(draws) for i in range(3)])
    assert np.abs(freq - counts / counts.sum(1, keepdims=True)).max() < 0.01
    assert (draws[:, 1] == 1).all()


def test_metric_panel_definitions_exact():
    q = np.array([[0.5, 0.5, 0.0], [0.2, 0.3, 0.5]])
    h = np.array([[1.0, 0.0, 0.0], [0.0, 0.5, 0.5]])
    m = L.panel(q, h, 3)
    assert m["tvd"] == pytest.approx((0.5 * (0.5 + 0.5 + 0) + 0.5 * (0.2 + 0.2 + 0.0)) / 2)
    assert m["ind_accuracy"] == pytest.approx((0.5 * 1.0 + 0.5 * 0.0 + 0.5) / 2)  # item 1: tie split over labels 0 and 1
    assert m["top1_agreement"] == pytest.approx((0.5 + 0.5 * 1.0) / 2)  # item 2: human tie {1, 2}, forecast mode 2 -> 0.5
    brier1 = (0.25 + 0.25) - 2 * 0.5 + 1
    brier2 = (0.04 + 0.09 + 0.25) - 2 * (0.15 + 0.25) + 1
    assert m["brier"] == pytest.approx((brier1 + brier2) / 2)


def test_holm_matches_hand_computation():
    adj = L.holm([0.01, 0.04, 0.03, 0.2])
    assert np.allclose(adj, [0.04, 0.09, 0.09, 0.2])


def test_secondary_interval_missing_below_1000_outer_draws():
    s = L.secondary(np.arange(10.0), np.arange(999.0))
    assert np.isnan(s["sa_lo"]) and np.isnan(s["sb_lo"]) and s["n_outer"] == 999
    rng = np.random.default_rng(0)
    s = L.secondary(rng.normal(0, 1, 200), rng.normal(0, 2, 4000))
    assert s["sa_lo"] < s["sb_lo"] < s["sb_hi"] < s["sa_hi"]


def test_family_sizes_total_142():
    sizes = {f: len(sets) * len(grid) for f, (_, _, _, sets, grid) in L.FAMILIES.items()}
    assert sizes == {"F1": 28, "F2": 28, "F3": 21, "F4": 28, "F5": 16, "F6": 21} and sum(sizes.values()) == 142


def test_decision_precedence():
    def row(f, s, n, b, d=-0.01):
        return dict(family=f, set=s, n_grid=n, beats=b, mean_diff_regret=d)
    cells = {}
    for s in L.SETS:
        for n in L.GRID:
            cells.update({("R2", s, n, "path_C"): 0.1, ("R2", s, n, "path_A"): 0.2, ("R2", s, n, "path_B"): 0.3})
        for n in L.R3_GRID:
            cells.update({("R3", s, n, "path_C|nocal"): 0.3, ("R3", s, n, "path_A|nocal"): 0.2})
    fam = [row("F1", s, n, 1) for s in L.SETS for n in L.GRID] + [row("F4", s, n, 1) for s in L.SETS for n in L.GRID]
    fam += [row("F3", s, n, 0) for s in L.SETS for n in L.R3_GRID] + [row("F6", s, n, 0) for s in L.SETS for n in (20, 40, 60)]
    fam += [row("F5", s, n, 0) for s in L.SETS[3:] for n in L.GRID]
    assert L.decide(fam, cells)["verdict"] == "success for Mechanism M1"
    fam2 = [dict(r, beats=0) if r["family"] == "F1" else r for r in fam]
    assert L.decide(fam2, cells)["verdict"].startswith("failure")
    fam3 = [dict(r, beats=-1) if (r["family"] == "F1" and r["set"] == "dices350") else r for r in fam]
    assert L.decide(fam3, cells)["verdict"] == "mixed / inconclusive"


@needs_data
def test_real_pools_retain_the_fully_invalid_judge_in_R1():
    D = L.load()
    for s in L.NLI_DICES:
        d = D[s]
        j = d["judges"].index("llama3.2-1b|verbalized")
        assert j in d["pools"]["R1"] and len(d["pools"]["R1"]) == 17
        assert d["invalid"][:, j].all() and np.allclose(d["Q"][:, j], d["Q"][0, j])
        assert j not in d["pools"]["R2"] and d["judges"].index("qwen2.5-0.5b|verbalized") not in d["pools"]["R2"]
        assert len(d["pools"]["R2"]) == 15 and len(d["pools"]["R2n"]) == 11
        assert len(d["ids"]) == 150 and d["counts"].shape[0] == 150
    for s in L.SUMMEVAL:
        assert len(D[s]["ids"]) == 240 and len(D[s]["group_names"]) == 15 and D[s]["pools"]["R1"] == D[s]["pools"]["R2"]
    d = D["dices350"]
    r = L.run_draw(d, d["pools"]["R1"], "2way", 10, np.random.default_rng(L.seed_draw(0, 3, 0, 0)))
    assert all(np.isfinite(r[f"{p}:regret"]) for p in L.PATHS_2WAY)


def _hashes(root: Path):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file()}


@needs_data
def test_outputs_byte_identical_across_runs_and_worker_counts(tmp_path):
    script = EXP / "scripts" / "run_exp81.py"
    outs = []
    for tag, w in (("a", 1), ("b", 1), ("c", 3)):
        o = tmp_path / tag
        subprocess.run([sys.executable, str(script), "--workers", str(w), "--out", str(o), "--draws", "2", "--outer", "2",
                        "--sets", "dices350", "summeval_relevance"], check=True, capture_output=True, env={"CUDA_VISIBLE_DEVICES": "", "PATH": "/usr/bin:/bin"})
        outs.append(_hashes(o))
    assert outs[0] and outs[0] == outs[1] == outs[2]
