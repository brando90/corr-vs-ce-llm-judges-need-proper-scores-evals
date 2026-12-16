"""Deterministic tests for the Exp 98 PRIMARY runner scripts/run_exp98.py (no model, no network, no GPU). Run: pytest -q tests/

Covers: selector bootstrap determinism, serial versus multiprocessing equality, group-disjoint halves, the n = 100 readiness stop, regret identities for the
three targets (raw RPS in skill points, CE in nats, TVD in 100 x units), one-hot and uniform judges, the three-bin verdict on fixtures, the six-test Holm family,
the pilot gate, the go-note guard and the registration freeze (prompt hash and pins). Reduced replicate counts: the tests are about wiring, not the frozen 1,000 x 50.
"""
import json, sys
from pathlib import Path
import numpy as np
import pytest
HERE = Path(__file__).resolve().parent
EXP98 = HERE.parent
sys.path.insert(0, str(EXP98 / "scripts"))
import exp98_lib as L
import exp98_pilot_lib as PL
import run_exp98 as R


def stub_data(scenario="mixed", tasks=(480, 480, 480), group_size=4, seed=11):
    inputs, human = R.make_stub_analysis(tasks, group_size=group_size, seed=seed)
    bs = PL.fake_backends(scenario)
    recs = {b.name: PL.forecast_items(b, inputs, batch=32)[0] for b in bs}
    names = [b.name for b in bs]
    data, _ = R.assemble(inputs, human, recs, names)
    return inputs, human, recs, names, data


@pytest.fixture(scope="module")
def stub():
    return stub_data()


def test_constants_match_protocol():
    assert (R.N_LABELED, R.SPLITS_PER_REP, R.REPS, R.PRIMARY_SEED) == (100, 50, 1000, 20261299)
    assert R.SELECTORS == ("rps", "spearman", "pearson") and R.COMPARATORS == ("spearman", "pearson")
    assert tuple(PL.METRIC_ORDER) == ("rps", "ce", "tvd", "spearman", "pearson")


def test_bootstrap_is_deterministic(stub):
    data = stub[4]
    a = R.run_selector_bootstrap(data, reps=3, splits=4, n=50)
    b = R.run_selector_bootstrap(data, reps=3, splits=4, n=50)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_serial_equals_multiprocessing(stub):
    data = stub[4]
    a = R.run_selector_bootstrap(data, reps=4, splits=3, n=50, workers=1)
    b = R.run_selector_bootstrap(data, reps=4, splits=3, n=50, workers=2)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_different_seed_changes_result(stub):
    data = stub[4]
    a = R.run_selector_bootstrap(data, reps=3, splits=4, n=50, seed=1)
    b = R.run_selector_bootstrap(data, reps=3, splits=4, n=50, seed=2)
    assert json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True)


def test_full_n_is_enforced_and_group_disjoint(stub):
    data = stub[4]
    out = R.run_selector_bootstrap(data, reps=3, splits=4, n=100)    # internal asserts check group-disjoint halves
    for s, reps in out.items():
        assert all(r["n_used_min"] == 100 == r["n_used_max"] for r in reps)
    with pytest.raises(R.ReadinessFailure):
        R.run_selector_bootstrap(data, reps=2, splits=2, n=10_000)   # a pool half cannot provide 10,000 distinct tasks: stop, never relabel a smaller n


def test_readiness_failure_gives_inconclusive(stub):
    inputs, human, recs, names, _ = stub
    res = R.analyze_primary(inputs, human, recs, names, True, "x", reps=2, splits=2, n=10_000, ci_draws=50)
    assert res["decision"]["verdict"] == "INCONCLUSIVE" and "readiness failure" in res["decision"]["reason"]


def test_failed_elicitation_gate_scores_nothing(stub):
    inputs, human, recs, names, _ = stub
    bad = dict(recs); bad[names[0]] = [dict(r, cand_mass=0.1) for r in recs[names[0]]]
    res = R.analyze_primary(inputs, human, bad, names, True, "x", reps=2, splits=2, ci_draws=50)
    assert res["decision"]["verdict"] == "INCONCLUSIVE" and "selector_summary" not in res


def test_pilot_not_passed_forces_inconclusive(stub):
    inputs, human, recs, names, _ = stub
    res = R.analyze_primary(inputs, human, recs, names, False, "pilot dominated", reps=3, splits=3, ci_draws=50)
    assert res["decision"]["verdict"] == "INCONCLUSIVE" and "selector_summary" in res


def test_analysis_only_inputs(stub):
    inputs, human, recs, names, _ = stub
    pilot_like = [dict(i, split="pilot") for i in inputs]
    with pytest.raises(ValueError):
        R.analyze_primary(pilot_like, human, recs, names, True, "x", reps=2, splits=2)


def test_regret_nonnegative_and_diff_is_corr_minus_rps(stub):
    data = stub[4]
    out = R.run_selector_bootstrap(data, reps=4, splits=5, n=50)
    for reps in out.values():
        for r in reps:
            for t in R.TARGETS:
                assert all(v >= -1e-12 for v in r[f"regret_{t}"].values())   # the oracle is the minimum, so regret >= 0
                for c in R.COMPARATORS:
                    assert abs(r[f"diff_{t}"][c] - (r[f"regret_{t}"][c] - r[f"regret_{t}"]["rps"])) < 1e-9


def make_oracle_data():
    """Seven judges per set: judge 0 reproduces the (unanimous) human histogram, the other six are uniform."""
    rng = np.random.default_rng(5)
    out = {}
    for s in L.SETS:
        K = PL.SET_K[s]; N = 400; ng = 100
        groups = np.repeat(np.arange(ng), N // ng).astype(str)
        C = np.eye(K)[rng.integers(0, K, N)] * 5.0       # unanimous votes: the exact judge is perfect on every task and every vote
        H = C / C.sum(1, keepdims=True)
        P = np.full((N, 7, K), 1.0 / K)
        P[:, 0] = H
        out[s] = R.prepare_set(L.floor_probs(P), C, groups)
    return out


def test_exact_judge_has_zero_rps_regret_for_rps_selector():
    out = R.run_selector_bootstrap(make_oracle_data(), reps=3, splits=4, n=100)
    for reps in out.values():
        for r in reps:
            assert r["regret_rps"]["rps"] < 1e-3 and r["regret_ce"]["rps"] < 1e-3 and r["regret_tvd"]["rps"] < 1e-3   # the best judge by every target is judge 0, picked by RPS


def test_uniform_pool_is_undefined_for_correlations_and_ties():
    data = {}
    rng = np.random.default_rng(1)
    for s in L.SETS:
        K = PL.SET_K[s]; N = 800
        C = rng.multinomial(4, np.ones(K) / K, size=N).astype(float) + 1
        data[s] = R.prepare_set(L.floor_probs(np.full((N, 7, K), 1.0 / K)), C, np.repeat(np.arange(200), 4).astype(str))
    out = R.run_selector_bootstrap(data, reps=2, splits=3, n=100)
    r = out["helpsteer2"][0]
    assert r["undefined"]["spearman"] == 1.0 and r["undefined"]["pearson"] == 1.0 and r["ties"]["rps"] == 1.0


# ------------------------------------------------------------------------------------------------ verdict and Holm on fixtures
def fake_summary(means, his, ps):
    summ = {}
    for s in L.SETS:
        summ[s] = dict(diff={f"rps|{c}": dict(mean=means[(s, c)], lo=means[(s, c)] - 1, hi=his[(s, c)], p_up=ps[(s, c)] / 2, p_dn=1.0, p_two_sided=ps[(s, c)], unit="x") for c in R.COMPARATORS})
    return summ


def fixture(mean, hi, p, neg=None):
    keys = [(s, c) for s in L.SETS for c in R.COMPARATORS]
    means = {k: mean for k in keys}; his = {k: hi for k in keys}; ps = {k: p for k in keys}
    if neg:
        means[neg] = -3.0; ps[neg] = 0.001; his[neg] = -1.0
    return fake_summary(means, his, ps)


def test_verdict_three_bins():
    assert R.decide(fixture(3.0, 5.0, 0.001), True, True)["verdict"] == "CONFIRMED"
    assert R.decide(fixture(0.2, 0.8, 0.4), True, True)["verdict"] == "REFUTED"        # every upper bound below +1 point for both comparators
    assert R.decide(fixture(2.0, 4.0, 0.2), True, True)["verdict"] == "INCONCLUSIVE"   # positive but not Holm-significant
    assert R.decide(fixture(3.0, 5.0, 0.001, neg=("helpsteer2", "pearson")), True, True)["verdict"] == "REFUTED"
    assert R.decide(fixture(3.0, 5.0, 0.001), False, True)["verdict"] == "INCONCLUSIVE"
    assert R.decide(fixture(3.0, 5.0, 0.001), True, False)["verdict"] == "INCONCLUSIVE"


def test_holm_family_is_six_tests():
    d = R.decide(fixture(3.0, 5.0, 0.01), True, True)
    assert len(d["holm_adjusted_p"]) == 6
    assert min(d["holm_adjusted_p"].values()) == pytest.approx(0.01 * 6) and max(d["holm_adjusted_p"].values()) == pytest.approx(0.01 * 6)   # equal p: Holm = 6 x p


def test_summary_p_uses_plus_one_floor(stub):
    boot = R.run_selector_bootstrap(stub[4], reps=5, splits=2, n=50)
    summ = R.summarize(boot)
    for o in summ.values():
        for d in o["diff"].values():
            assert d["p_two_sided"] >= 2 / 6 - 1e-12   # with 5 replicates the +1 floor gives at least 1/6 per tail
            assert d["lo"] <= d["hi"]


# ------------------------------------------------------------------------------------------------ pilot gate, go guard, registration
def test_pilot_gate_reads_status(tmp_path):
    f = tmp_path / "p.json"
    f.write_text(json.dumps(dict(mode="real-pilot", decision=dict(status="PILOT_PASSED_non_dominant_on_all_three_sets"))))
    assert R.load_pilot_status(f)[0] is True
    f.write_text(json.dumps(dict(mode="real-pilot", decision=dict(status="INCONCLUSIVE_dominant_pool"))))
    assert R.load_pilot_status(f)[0] is False
    f.write_text(json.dumps(dict(mode="dry-run-synthetic-stub", decision=dict(status="PILOT_PASSED_non_dominant_on_all_three_sets"))))
    assert R.load_pilot_status(f)[0] is False
    assert R.load_pilot_status("")[0] is False


def test_real_forecast_refused_without_go_note(tmp_path, monkeypatch):
    inputs, _ = R.make_stub_analysis((6, 6, 6))
    f = tmp_path / "in.jsonl.gz"; PL.write_jsonl_gz(f, inputs)
    monkeypatch.setattr(R.RP, "GO_NOTE", tmp_path / "missing.txt")
    with pytest.raises(SystemExit) as e:      # main() turns GoRefused into exit code 3
        R.main(["forecast", "--inputs", str(f), "--out", str(tmp_path / "o"), "--judge", "Qwen/Qwen2.5-1.5B-Instruct", "--registration-commit", "x"])
    assert e.value.code == 3
    assert not (tmp_path / "o" / "Qwen__Qwen2.5-1.5B-Instruct.jsonl").exists()


def test_forecast_refuses_pilot_split_inputs(tmp_path):
    inputs, _ = PL.make_stub((6, 6, 6))
    f = tmp_path / "in.jsonl.gz"; PL.write_jsonl_gz(f, inputs)
    with pytest.raises(SystemExit):
        R.main(["forecast", "--inputs", str(f), "--out", str(tmp_path / "o"), "--judge", "fake:a"])


def test_fake_forecast_and_selftest_end_to_end(tmp_path):
    res = R.selftest(tmp_path / "st", reps=3, splits=3, workers=1, tasks_per_set=(480, 480, 480))
    assert res["mode"] == "selftest-synthetic-stub" and res["decision"]["verdict"] in ("CONFIRMED", "REFUTED", "INCONCLUSIVE")
    tbl = (tmp_path / "st" / "PRIMARY_TABLE.md").read_text()
    assert tbl.index("RPS") < tbl.index("Spearman")
    for s in L.SETS:
        row = list(res["sets"][s]["judges"].values())[0]
        assert list(row)[:5] == list(PL.METRIC_ORDER)


def test_registration_is_frozen():
    pins = json.loads((EXP98 / "pilot" / "model_pins.json").read_text())
    assert pins["frozen"] is True and all(len(j["revision"]) == 40 for j in pins["judges"]) and len(pins["judges"]) == 7
    assert "NOT FROZEN" not in PL.PROMPT_VERSION
    reg = json.loads((EXP98 / "REGISTRATION.json").read_text())
    assert reg["prompt_template_sha256"] == PL.prompt_template_hash(), "prompt wording changed after registration"
    assert reg["prompt_version"] == PL.PROMPT_VERSION
    assert reg["pins_sha256"] == PL.sha256_file(EXP98 / "pilot" / "model_pins.json"), "pins changed after registration"
    assert reg["primary_seed"] == R.PRIMARY_SEED and reg["n_labeled"] == R.N_LABELED
