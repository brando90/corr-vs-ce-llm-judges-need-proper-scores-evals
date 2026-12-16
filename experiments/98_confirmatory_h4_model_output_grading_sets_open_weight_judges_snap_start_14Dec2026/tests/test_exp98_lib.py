"""Deterministic tests for the Exp 98 helper library (no model calls, no network). Run: pytest -q tests/"""
import gzip, json, sys
from pathlib import Path
import numpy as np
import pytest
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import exp98_lib as L


# ---------- split
def test_split_is_deterministic_disjoint_and_sized():
    groups = [f"g{i}" for i in range(519)]
    a1, b1 = L.pilot_split("helpsteer2", groups)
    a2, b2 = L.pilot_split("helpsteer2", list(reversed(groups)) + groups)  # order and duplicates do not matter
    assert (a1, b1) == (a2, b2) and a1.isdisjoint(b1) and len(a1) == 103 and len(b1) == 416


@pytest.mark.parametrize("n,pilot", [(519, 103), (100, 20), (80, 16)])
def test_planned_group_counts(n, pilot):
    a, b = L.pilot_split("x", [str(i) for i in range(n)])
    assert (len(a), len(b)) == (pilot, n - pilot)


def test_split_depends_on_set_name():
    g = [str(i) for i in range(100)]
    assert L.pilot_split("a", g)[0] != L.pilot_split("b", g)[0]


def test_committed_manifest_matches_plan_and_groups_are_disjoint():
    path = HERE.parent / "manifest/task_manifest.jsonl.gz"
    rows = [json.loads(l) for l in gzip.open(path, "rt")]
    assert len(rows) == 4452
    for s, (tasks, groups) in {"helpsteer2": (1038, 519), "summeval_consistency": (1600, 100), "mtbench_human": (1814, 80)}.items():
        r = [x for x in rows if x["set"] == s]
        assert len(r) == tasks and len({x["group_id"] for x in r}) == groups
        pilot = {x["group_id"] for x in r if x["split"] == "pilot"}
        analysis = {x["group_id"] for x in r if x["split"] == "analysis"}
        assert pilot.isdisjoint(analysis) and pilot | analysis == {x["group_id"] for x in r}
        assert (pilot, analysis) == L.pilot_split(s, [x["group_id"] for x in r])  # reproduces from the rule alone
        assert len({x["task_id"] for x in r}) == len(r)


# ---------- MT-Bench orientation
def test_mtb_task_id_is_symmetric_in_models():
    assert L.mtb_task_id(81, 1, "gpt-4", "alpaca-13b") == L.mtb_task_id(81, 1, "alpaca-13b", "gpt-4") == "mtbench/q81/t1/alpaca-13b__gpt-4"


def test_mtb_orientation_uses_sha256_even_odd():
    import hashlib
    tid = "mtbench/q81/t1/alpaca-13b__gpt-4"
    rev = hashlib.sha256(("exp98-order|" + tid).encode()).digest()[0] % 2 == 1
    left, right = L.mtb_left_right(tid, "gpt-4", "alpaca-13b")
    assert (left, right) == (("gpt-4", "alpaca-13b") if rev else ("alpaca-13b", "gpt-4"))


def test_mtb_both_orientations_occur_and_roughly_balanced():
    flips = [L.mtb_is_reversed(f"mtbench/q{q}/t{t}/a__b") for q in range(80) for t in (1, 2)]
    assert 0.35 < np.mean(flips) < 0.65


def test_mtb_vote_remap_is_invariant_to_how_the_vote_was_recorded():
    """The same human preference recorded as (model_a=x) or (model_a=y) must map to the same left/right label."""
    tid = L.mtb_task_id(5, 1, "gpt-4", "llama-13b")
    left, right = L.mtb_left_right(tid, "gpt-4", "llama-13b")
    for winner_model in ("gpt-4", "llama-13b"):
        expect = 0 if winner_model == left else 2
        v1 = L.mtb_remap_vote("model_a" if winner_model == "gpt-4" else "model_b", "gpt-4", "llama-13b", left, right)
        v2 = L.mtb_remap_vote("model_a" if winner_model == "llama-13b" else "model_b", "llama-13b", "gpt-4", left, right)
        assert v1 == v2 == expect
    assert L.mtb_remap_vote("tie", "gpt-4", "llama-13b", left, right) == 1


def test_mtb_reflection_invariance_of_metrics():
    """Reversing left/right (labels and forecast together) leaves RPS, CE and TVD unchanged."""
    rng = np.random.default_rng(0)
    q = rng.dirichlet(np.ones(3), 50); h = rng.dirichlet(np.ones(3), 50)
    for f in (L.rps, L.ce, L.tvd):
        assert np.allclose(f(q, h), f(q[:, ::-1], h[:, ::-1]))


# ---------- metrics
def test_one_hot_correct_forecast_has_zero_risk_after_flooring():
    for k in (3, 5):
        q = L.floor_probs(np.eye(k)); h = np.eye(k)
        assert np.all(L.rps(q, h) < 1e-5) and np.all(L.ce(q, h) < 1e-4) and np.all(L.tvd(q, h) < 1e-4)


def test_uniform_forecast_ce_is_log_k_and_correlations_undefined():
    for k in (3, 5):
        q = np.full((10, k), 1 / k); h = np.eye(k)[np.arange(10) % k]
        assert np.allclose(L.ce(L.floor_probs(q), h), np.log(k), atol=1e-4)
        assert L.rank_corr(q @ np.arange(k), h @ np.arange(k)) == -np.inf


def test_rps_hand_value_and_linearity_in_human_histogram():
    q = np.array([0.5, 0.5, 0.0]); h = np.array([0.0, 0.0, 1.0])
    # cut points: F=(0.5,1.0), G=(0,0): F^2-2FG+G = (0.25, 1.0); mean = 0.625
    assert np.isclose(L.rps(q, h), 0.625)
    h1, h2 = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    assert np.isclose(L.rps(q, 0.3 * h1 + 0.7 * h2), 0.3 * L.rps(q, h1) + 0.7 * L.rps(q, h2))


def test_tvd_range_and_nan_propagates():
    assert np.isclose(L.tvd(np.array([1.0, 0]), np.array([0, 1.0])), 1.0)
    assert np.isnan(L.rps(np.array([np.nan, 0.5, 0.5]), np.array([1.0, 0, 0])))


def test_pick_max_ties_and_all_undefined():
    rng = np.random.default_rng(1)
    picks = {L.pick_max([1.0, 1.0 + 1e-13, 0.0], rng)[0] for _ in range(60)}
    assert picks == {0, 1}
    j, undef = L.pick_max([-np.inf, -np.inf], rng)
    assert undef and j in (0, 1)


def test_copy_the_label_forecast_reproduces_label_exactly():
    """Label-in-prompt copying control: a forecast that outputs the (one-hot) label has zero RPS/CE/TVD up to the floor."""
    y = np.array([0, 4, 2, 3]); q = L.floor_probs(np.eye(5)[y]); h = np.eye(5)[y]
    assert np.allclose(L.rps(q, h), 0, atol=1e-5) and (q.argmax(1) == y).all()


# ---------- dominance gate
def _synthetic(n_groups=40, per=3, j=4, k=5, seed=0):
    rng = np.random.default_rng(seed)
    groups = np.repeat(np.arange(n_groups), per); N = len(groups)
    truth = rng.dirichlet(np.ones(k), N)
    C = np.array([rng.multinomial(4, t) for t in truth], float)
    P = np.stack([L.floor_probs(rng.dirichlet(np.ones(k), N)) for _ in range(j)], 1)
    return P, C, groups


def test_gate_flags_a_clearly_dominant_judge():
    rng = np.random.default_rng(3); n, k = 200, 5
    groups = np.arange(n)
    h = rng.dirichlet(np.ones(k) * 0.5, n); C = np.array([rng.multinomial(5, x) for x in h], float)
    good = L.floor_probs(h); bad = [L.floor_probs(rng.dirichlet(np.ones(k), n)) for _ in range(3)]
    r = L.dominance_gate(np.stack([good] + bad, 1), C, groups, draws=100)
    assert r["status"] == "DOMINATED" and r["top_judge_index"] == 0 and r["top_joint_share"] >= 0.9


def test_gate_is_non_dominant_when_correlation_and_rps_winners_differ():
    rng = np.random.default_rng(4); n, k = 300, 5
    groups = np.arange(n); v = np.arange(k)
    h = rng.dirichlet(np.ones(k), n); C = np.array([rng.multinomial(6, x) for x in h], float)
    hm = (h @ v)
    # judge 0: perfectly rank-correlated but miscalibrated (collapsed to extreme); judge 1: calibrated, noisy
    a = np.zeros((n, k)); a[np.arange(n), np.clip(np.round(hm).astype(int), 0, 4)] = 1; a = L.floor_probs(a)
    b = L.floor_probs(0.5 * h + 0.5 * rng.dirichlet(np.ones(k), n))
    r = L.dominance_gate(np.stack([a, b], 1), C, groups, draws=200)
    assert r["status"] == "NON-DOMINANT"


def test_gate_is_deterministic_and_uses_the_group_bootstrap():
    P, C, g = _synthetic()
    r1 = L.dominance_gate(P, C, g, draws=50); r2 = L.dominance_gate(P, C, g, draws=50)
    assert r1 == r2 and r1["draws"] == 50 and len(r1["joint_share"]) == 4


def test_gate_readiness_failure_when_every_correlation_is_undefined():
    n, k = 30, 5
    P = np.full((n, 3, k), 0.2); C = np.ones((n, k)); r = L.dominance_gate(P, C, np.arange(n), draws=20)
    assert r["status"] == "readiness_failure"


def test_input_gate_rejects_wrong_dimension_nan_unnormalized_and_bad_counts():
    P, C, g = _synthetic()
    with pytest.raises(ValueError):
        L.dominance_gate(P[:, :, :3], C, g, draws=5)           # K mismatch between forecasts and counts
    P2 = P.copy(); P2[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        L.dominance_gate(P2, C, g, draws=5)                    # NaN
    with pytest.raises(ValueError):
        L.dominance_gate(P * 1.1, C, g, draws=5)               # not normalized
    with pytest.raises(ValueError):
        L.dominance_gate(P, np.zeros_like(C), g, draws=5)      # no votes
    with pytest.raises(ValueError):
        L.dominance_gate(P, C, g[:-1], draws=5)                # group length


def test_gate_selection_is_invariant_to_task_id_shuffling():
    """Shuffling task order together with groups/forecasts/counts must not change the gate."""
    P, C, g = _synthetic(seed=7)
    perm = np.random.default_rng(1).permutation(len(g))
    a = L.dominance_gate(P, C, g, draws=60); b = L.dominance_gate(P[perm], C[perm], g[perm], draws=60)
    assert a["status"] == b["status"] and np.allclose(a["best_share"]["rps"], b["best_share"]["rps"], atol=0.2)


# ---------- Holm, p-values, verdict
def test_holm_matches_hand_example():
    assert np.allclose(L.holm([0.01, 0.04, 0.03, 0.005, 0.2, 0.001]), [0.04, 0.09, 0.09, 0.025, 0.2, 0.006])


def test_bootstrap_p_floor():
    up, dn = L.bootstrap_p(np.ones(1000))
    assert np.isclose(up, 1 / 1001) and np.isclose(dn, 1.0)
    assert L.two_sided_p(1 / 1001, 1.0) == pytest.approx(2 / 1001)


def _cells(means, lo=None, hi=None, p=None):
    keys = [(s, c) for s in L.SETS for c in ("pearson", "spearman")]
    return {k: dict(mean=means[i], lo=(lo or [m - 1 for m in means])[i], hi=(hi or [m + 1 for m in means])[i], p=(p or [0.001] * 6)[i]) for i, k in enumerate(sorted(keys))}


def test_verdict_confirmed_refuted_inconclusive_fixtures():
    assert L.verdict(_cells([3] * 6, lo=[2] * 6, hi=[4] * 6)) == "CONFIRMED"
    assert L.verdict(_cells([3, 3, 3, 3, 3, -3], p=[0.001] * 5 + [0.001])) == "REFUTED"            # one Holm-significant negative
    assert L.verdict(_cells([0.2] * 6, lo=[-0.5] * 6, hi=[0.5] * 6, p=[0.5] * 6)) == "REFUTED"      # all upper bounds below +1 for both comparators
    assert L.verdict(_cells([3, 3, 3, 3, 3, 3], p=[0.001] * 5 + [0.2])) == "INCONCLUSIVE"           # one comparator not significant
    assert L.verdict(_cells([3] * 6), readiness_ok=False) == "INCONCLUSIVE"
    assert L.verdict(_cells([3] * 6), pilot_ok=False) == "INCONCLUSIVE"


def test_verdict_refuted_wins_over_confirmed_when_both_hold():
    # five positive significant + one negative significant: not CONFIRMED, REFUTED applies first
    assert L.verdict(_cells([3, 3, 3, 3, 3, -2])) == "REFUTED"


def test_verdict_absence_clause_needs_all_three_sets_for_one_comparator():
    keys = sorted([(s, c) for s in L.SETS for c in ("pearson", "spearman")])
    cells = {k: dict(mean=2.0, lo=1.0, hi=3.0, p=0.5) for k in keys}
    for k in keys:
        if k[1] == "pearson" and k[0] != "mtbench_human":
            cells[k] = dict(mean=0.1, lo=-0.5, hi=0.5, p=0.5)
    assert L.verdict(cells) == "INCONCLUSIVE"  # only two of three sets below the margin for Pearson
    cells[("mtbench_human", "pearson")] = dict(mean=0.1, lo=-0.5, hi=0.5, p=0.5)
    assert L.verdict(cells) == "REFUTED"
