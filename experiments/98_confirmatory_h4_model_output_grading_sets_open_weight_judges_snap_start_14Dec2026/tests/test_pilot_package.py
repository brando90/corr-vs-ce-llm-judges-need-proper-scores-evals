"""Deterministic tests for the Exp 98 PILOT package (no model, no network, no GPU, no torch). Run: pytest -q tests/

Covers: label-token extraction, the fake-judge dry run end to end, the metric code (ranked probability score (RPS), cross-entropy (CE), total variation
distance (TVD), Spearman, Pearson) against hand values and an independent recomputation, the elicitation and dominance gates, the output schema, the go
guard, the cost estimator and the pins file. Draw counts are reduced where a test is about wiring, not about the frozen 2,000 draws.
"""
import gzip, hashlib, json, math, re, sys
from pathlib import Path
import numpy as np
import pytest
HERE = Path(__file__).resolve().parent
EXP98 = HERE.parent
sys.path.insert(0, str(EXP98 / "scripts"))
import exp98_lib as L
import exp98_pilot_lib as PL
import run_exp98_pilot as RUN

FAST = dict(gate_draws=150, ci_draws=150)


# ------------------------------------------------------------------------------------------------ label-token extraction
def lp_from(p):
    return np.log(np.asarray(p, float))


def test_extract_direct_plus_lone_space_path_hand_values():
    V = 12
    p1 = np.full(V, 1e-9); p1[0], p1[1], p1[5] = 0.2, 0.1, 0.4          # tokens 0 and 1 are the two label digits, 5 is the lone-space token
    p2 = np.full(V, 1e-9); p2[0], p2[1] = 0.1, 0.9                      # distribution after appending the lone space
    r = PL.extract_label_probs([[0], [1]], [5], lp_from(p1), lambda w: lp_from(p2))
    pr = np.array([0.2 + 0.4 * 0.1, 0.1 + 0.4 * 0.9]); mass = pr.sum()
    assert r["ws_id"] == 5 and abs(r["cand_mass"] - mass) < 1e-6
    assert np.allclose(r["p_raw"], pr / mass, atol=1e-6) and abs(sum(r["p_raw"]) - 1) < 1e-12
    assert abs(r["mass_via_space"] - 0.4 * 1.0) < 1e-6 and abs(r["mass_direct"] - 0.3) < 1e-6


def test_extract_deduplicates_token_ids_and_handles_no_whitespace_token():
    p = np.full(8, 1e-9); p[0], p[1] = 0.3, 0.2
    a = PL.extract_label_probs([[0, 0], [1]], [], lp_from(p), None)
    b = PL.extract_label_probs([[0], [1]], [], lp_from(p), None)
    assert a["p_raw"] == b["p_raw"] and a["ws_id"] is None
    assert np.allclose(a["p_raw"], [0.6, 0.4], atol=1e-6)


@pytest.mark.parametrize("cands,ws,msg", [([[0], []], [], "no candidate"), ([[0], [0]], [], "shared")])
def test_extract_rejects_bad_candidate_sets(cands, ws, msg):
    with pytest.raises(ValueError, match=msg):
        PL.extract_label_probs(cands, ws, lp_from(np.full(4, 0.25)), None)


def test_extract_rejects_zero_mass():
    lp = np.full(6, -np.inf); lp[3] = 0.0                                # all mass on a non-label token
    with pytest.raises(ValueError, match="mass"):
        PL.extract_label_probs([[0], [1]], [], lp, None)


def test_hf_backend_module_imports_without_torch_and_scans_a_toy_vocab():
    import exp98_hf_judge as HF
    vocab = ["a", "0", "1", " ", "▁", "2", " 1", "\n", "12"]
    class Tok:
        def __len__(self): return len(vocab)
        def decode(self, ids): return vocab[ids[0]].replace("▁", " ")
        def convert_ids_to_tokens(self, i): return vocab[i]
    v = HF.HFBackend.scan_vocab(Tok())
    assert v["dig"] == {"0": [1], "1": [2, 6], "2": [5]}            # ' 1' strips to '1'; '12' is not a single digit
    assert sorted(v["ws"]) == [3, 4]                                  # lone space and the SentencePiece space marker; newline excluded


# ------------------------------------------------------------------------------------------------ fake judge and forecasting loop
def test_fake_judge_copies_label_in_prompt_and_masses_are_as_set():
    inputs, human = PL.make_stub((6, 6, 6), seed=1)
    b = PL.FakeBackend("copy", sharpness=50.0, noise=0.0, mass=0.95, space_share=0.3)
    recs, st = PL.forecast_items(b, inputs, batch=5)
    assert st == dict(stopped=None, n_done=18)
    for r, it in zip(recs, inputs):
        sig = int(re.search(r"STUB_SIGNAL=(\d+)", json.dumps(it["fields"])).group(1))
        assert int(np.argmax(r["p_raw"])) == sig and abs(sum(r["p_raw"]) - 1) < 1e-9
        assert r["mass_via_space"] > 0 and r["cand_mass"] > 0.6


def test_forecast_never_truncates_it_stops_above_the_token_cap():
    inputs, _ = PL.make_stub((4, 4, 4))
    b = PL.FakeBackend("cap"); b.max_tokens = 5
    recs, st = PL.forecast_items(b, inputs, batch=4)
    assert recs == [] and st["stopped"] == "token_cap" and st["n_done"] == 0 and st["max_tokens_seen"] > 5


def test_forecast_deadline_resume_and_incremental_sink():
    inputs, _ = PL.make_stub((6, 6, 6))
    ticks = iter(range(0, 1000, 10))
    sunk = []
    recs, st = PL.forecast_items(PL.FakeBackend("d"), inputs, batch=4, deadline_s=25, clock=lambda: next(ticks), sink=lambda r: sunk.extend(r))
    assert st["stopped"] == "deadline" and 0 < st["n_done"] < len(inputs) and len(sunk) == st["n_done"]
    recs2, st2 = PL.forecast_items(PL.FakeBackend("d"), inputs, batch=4, existing_ids={r["id"] for r in sunk})
    assert st2["stopped"] is None and len(sunk) + len(recs2) == len(inputs) and not ({r["id"] for r in sunk} & {r["id"] for r in recs2})


def test_judge_inputs_with_human_side_keys_are_rejected():
    inputs, human = PL.make_stub((3, 3, 3))
    bad = dict(inputs[0], counts=human[inputs[0]["id"]])
    with pytest.raises(ValueError, match="human-side"):
        PL.assert_judge_input_clean(bad)
    bad2 = dict(inputs[-1], left_model="gpt-4")
    with pytest.raises(ValueError, match="identities"):
        PL.assert_judge_input_clean(bad2)
    with pytest.raises(ValueError):
        PL.forecast_items(PL.FakeBackend("x"), [bad], batch=1)


def test_rendered_prompts_carry_no_human_data_and_orient_mtbench_left_as_assistant_a():
    inputs, _ = PL.make_stub((2, 2, 2))
    for it in inputs:
        txt = PL.render_user_message(it)
        assert "counts" not in txt and "votes" not in txt
    mt = next(i for i in inputs if i["set"] == "mtbench_human")
    txt = PL.render_user_message(mt)
    assert txt.index("stub left answer") < txt.index("stub right answer")
    assert txt.index("<conversation_with_assistant_A>") < txt.index("stub left answer") < txt.index("<conversation_with_assistant_B>")
    assert "answer with a single digit (1, 2 or 3)" in txt.lower()


# ------------------------------------------------------------------------------------------------ metric code
def test_metrics_hand_values_k3():
    q = np.array([0.5, 0.3, 0.2]); h = np.array([0.0, 1.0, 0.0])
    assert abs(L.rps(q, h) - 0.145) < 1e-12                        # ((0.5-0)^2 + (0.8-1)^2) / 2
    assert abs(L.ce(q, h) + math.log(0.3)) < 1e-12                 # -ln 0.3
    assert abs(L.tvd(q, h) - 0.7) < 1e-12                          # 0.5 * (0.5 + 0.7 + 0.2)


def test_correlations_monotone_nonlinear_spearman_one_pearson_below_one():
    hm = np.arange(1.0, 7.0); xm = hm ** 3
    s, p = PL.correlations(xm, hm)
    assert abs(s - 1.0) < 1e-12 and 0.9 < p < 1.0
    assert PL.correlations(np.ones(6), hm) == (-np.inf, -np.inf)    # undefined correlation: minus infinity, as in the frozen runner


def test_independent_recomputation_agrees_on_random_forecasts():
    rng = np.random.default_rng(3)
    for K in (3, 5):
        P = L.floor_probs(rng.dirichlet(np.ones(K), size=(40, 4)))
        C = rng.multinomial(4, rng.dirichlet(np.ones(K)), size=40).astype(float) + 0.0
        C[C.sum(1) == 0, 0] = 1
        assert PL.independent_metric_check(P, C) < 1e-9


def test_one_hot_forecast_scores_near_zero_and_uniform_scores_log_k():
    K = 5
    C = np.zeros((6, K)); C[np.arange(6), [0, 1, 2, 3, 4, 2]] = 1
    P = L.floor_probs(np.eye(K)[[0, 1, 2, 3, 4, 2]])[:, None, :]
    pm = PL.per_item_metrics(P, C)
    assert pm["rps"].max() < 1e-4 and pm["ce"].max() < 1e-4 and pm["tvd"].max() < 1e-5
    U = np.full((6, 1, K), 1.0 / K)
    assert np.allclose(PL.per_item_metrics(U, C)["ce"], math.log(K))


def test_metric_panel_order_intervals_and_references():
    inputs, human = PL.make_stub((20, 20, 20), seed=4)
    items = [i for i in inputs if i["set"] == "helpsteer2"]
    recs = [PL.forecast_items(b, items, batch=10)[0] for b in PL.fake_backends("mixed")]
    P = L.floor_probs(np.stack([np.stack([recs[j][k]["p_raw"] for j in range(7)]) for k in range(len(items))]))
    C = np.array([human[i["id"]] for i in items], float); g = np.array([i["group_id"] for i in items])
    rows, ref = PL.metric_panel(P, C, g, draws=200)
    assert len(rows) == 7 and list(rows[0])[:5] == list(PL.METRIC_ORDER)
    for r in rows:
        assert set(r["ci95"]) == set(PL.METRIC_ORDER)
        for k in PL.METRIC_ORDER:
            if r["ci95"][k] is not None:
                assert r["ci95"][k][0] <= r["ci95"][k][1]
    assert set(ref) == {"uniform", "pilot_pool_base_rate_in_sample"} and ref["uniform"]["ce"] == pytest.approx(math.log(5))
    assert PL.metric_panel(P, C, g, draws=200)[0][0]["ci95"] == rows[0]["ci95"]  # seeded: identical twice


# ------------------------------------------------------------------------------------------------ gates and decisions
def _run(scenario, n, seed=7, **kw):
    inputs, human = PL.make_stub((n, n, n), seed=seed)
    backs = PL.fake_backends(scenario)
    recs = {b.name: PL.forecast_items(b, inputs, batch=16)[0] for b in backs}
    return inputs, human, recs, [b.name for b in backs]


def test_low_candidate_mass_stops_before_any_human_count_is_read():
    inputs, _, recs, names = _run("low_mass", 8)
    class Sealed(dict):
        def __getitem__(self, k): raise AssertionError("human counts were read before the elicitation gate passed")
        def get(self, *a): raise AssertionError("human counts were read")
    res = PL.analyze_pilot(inputs, Sealed(), recs, names, mode="test", **FAST)
    assert res["decision"]["status"] == "INCONCLUSIVE_readiness_failure" and res["decision"]["stop"] and res["sets"] == {}
    assert not res["elicitation_gate"]["passes"] and not res["elicitation_gate"]["cells"]["fake-judge-1|helpsteer2"]["passes"]
    PL.validate_results_schema(res)


def test_missing_forecasts_fail_the_elicitation_gate():
    inputs, human, recs, names = _run("mixed", 6)
    recs[names[2]] = recs[names[2]][:-1]
    res = PL.analyze_pilot(inputs, human, recs, names, mode="test", **FAST)
    assert res["decision"]["status"] == "INCONCLUSIVE_readiness_failure"


def test_dominated_pool_stops_as_inconclusive_dominant_pool_never_refuted():
    inputs, human, recs, names = _run("dominated", 40)
    res = PL.analyze_pilot(inputs, human, recs, names, mode="test", **FAST)
    assert res["decision"]["status"] == "INCONCLUSIVE_dominant_pool" and res["decision"]["stop"]
    assert any(d["dominance_gate"]["status"] == "DOMINATED" for d in res["sets"].values())
    assert "REFUTED" not in json.dumps(res["decision"])
    PL.validate_results_schema(res)


def test_non_dominant_pool_passes_the_pilot_gate_on_all_three_sets():
    inputs, human, recs, names = _run("mixed", 60)
    res = PL.analyze_pilot(inputs, human, recs, names, mode="test", **FAST)
    assert {s: d["dominance_gate"]["status"] for s, d in res["sets"].items()} == {s: "NON-DOMINANT" for s in L.SETS}
    assert res["decision"]["status"] == "PILOT_PASSED_non_dominant_on_all_three_sets" and not res["decision"]["stop"]
    PL.validate_results_schema(res)


def test_gate_uses_the_frozen_constants():
    assert (L.GATE_DRAWS, L.GATE_SEED, L.GATE_THRESHOLD) == (2000, 20261298, 0.90)
    inputs, human, recs, names = _run("mixed", 8)
    res = PL.analyze_pilot(inputs, human, recs, names, mode="test", gate_draws=L.GATE_DRAWS, ci_draws=50)
    assert res["gate"] == dict(draws=2000, seed=20261298, threshold=0.9, rule=res["gate"]["rule"])


def test_pilot_analysis_refuses_non_pilot_items():
    inputs, human, recs, names = _run("mixed", 4)
    inputs[0] = dict(inputs[0], split="analysis")
    with pytest.raises(ValueError, match="pilot-split"):
        PL.analyze_pilot(inputs, human, recs, names, mode="test", **FAST)


# ------------------------------------------------------------------------------------------------ schema
def test_schema_rejects_wrong_metric_order_and_unknown_decision():
    inputs, human, recs, names = _run("mixed", 8)
    res = PL.analyze_pilot(inputs, human, recs, names, mode="test", **FAST)
    PL.validate_results_schema(res)
    bad = json.loads(json.dumps(res)); bad["metric_order"] = ["spearman", "pearson", "rps", "ce", "tvd"]
    with pytest.raises(AssertionError, match="order"):
        PL.validate_results_schema(bad)
    bad = json.loads(json.dumps(res)); row = bad["sets"]["helpsteer2"]["judges"][names[0]]
    bad["sets"]["helpsteer2"]["judges"][names[0]] = {k: row[k] for k in ("spearman", "pearson", "rps", "ce", "tvd", "ci95")}
    with pytest.raises(AssertionError, match="column order"):
        PL.validate_results_schema(bad)
    bad = json.loads(json.dumps(res)); bad["decision"]["status"] = "CONFIRMED"
    with pytest.raises(AssertionError):
        PL.validate_results_schema(bad)


def test_table_lists_rps_ce_tvd_before_spearman_pearson():
    inputs, human, recs, names = _run("mixed", 8)
    md = PL.results_table_md(PL.analyze_pilot(inputs, human, recs, names, mode="test", **FAST))
    header = next(l for l in md.splitlines() if l.startswith("| Judge"))
    pos = [header.index(k) for k in ("RPS", "CE", "TVD", "Spearman", "Pearson")]
    assert pos == sorted(pos) and "lower is better" in md.lower() and "higher is better" in md.lower()


# ------------------------------------------------------------------------------------------------ dry run through the command line
def test_dry_run_cli_end_to_end_is_deterministic_and_writes_the_schema(tmp_path, capsys):
    outs = []
    for k in range(2):
        out = tmp_path / f"dry{k}"
        RUN.main(["dry-run", "--out", str(out), "--gate-draws", "120", "--ci-draws", "120"])
        res = json.loads((out / "pilot_results.json").read_text())
        PL.validate_results_schema(res)
        outs.append(hashlib.sha256((out / "pilot_results.json").read_bytes()).hexdigest())
        assert res["mode"] == "dry-run-synthetic-stub" and res["stub_note"].startswith("SYNTHETIC STUB")
        assert res["label_copy_control"]["passes"] and res["tasks_per_set"] == [7, 7, 6]
        assert sum(d["n_tasks"] for d in res["sets"].values()) == 20
        assert all(d["independent_metric_check_max_abs_error"] < 1e-9 for d in res["sets"].values())
        assert (out / "PILOT_TABLE.md").exists() and len(list((out / "forecasts").glob("*.jsonl.gz"))) == 7
    assert outs[0] == outs[1]
    assert "DRY-RUN OK" in capsys.readouterr().out


def test_dry_run_modules_do_not_import_torch_or_transformers():
    import subprocess
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import run_exp98_pilot, exp98_pilot_lib, exp98_hf_judge, estimate_pilot_cost; "
            "bad = [m for m in ('torch', 'transformers') if m in sys.modules]; assert not bad, bad; print('ok')")
    r = subprocess.run([sys.executable, "-I", "-c", code, str(EXP98 / "scripts")], capture_output=True, text=True, cwd=str(HERE))
    assert r.returncode == 0 and "ok" in r.stdout, r.stderr


# ------------------------------------------------------------------------------------------------ go guard
def test_real_forecast_is_refused_without_the_go_note(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(RUN, "GO_NOTE", tmp_path / "GO_98_RUN.txt")
    inputs, _ = PL.make_stub((3, 3, 3)); fn = tmp_path / "in.jsonl.gz"; PL.write_jsonl_gz(fn, inputs)
    with pytest.raises(SystemExit) as e:
        RUN.main(["forecast", "--inputs", str(fn), "--out", str(tmp_path / "o"), "--judge", "Qwen/Qwen2.5-1.5B-Instruct", "--registration-commit", "abc"])
    assert e.value.code == 3 and "go 98 run" in capsys.readouterr().err
    (tmp_path / "GO_98_RUN.txt").write_text("hello\n")
    with pytest.raises(SystemExit) as e:
        RUN.main(["forecast", "--inputs", str(fn), "--out", str(tmp_path / "o"), "--judge", "Qwen/Qwen2.5-1.5B-Instruct", "--registration-commit", "abc"])
    assert e.value.code == 3


def test_go_note_alone_is_not_enough_pins_and_registration_commit_are_required(tmp_path, monkeypatch):
    monkeypatch.setattr(RUN, "GO_NOTE", tmp_path / "GO_98_RUN.txt")
    (tmp_path / "GO_98_RUN.txt").write_text("go 98 run\n")                    # a test fixture only; the real note is never created by this package
    inputs, _ = PL.make_stub((3, 3, 3)); fn = tmp_path / "in.jsonl.gz"; PL.write_jsonl_gz(fn, inputs)
    with pytest.raises(SystemExit, match="registration-commit"):
        RUN.main(["forecast", "--inputs", str(fn), "--out", str(tmp_path / "o"), "--judge", "Qwen/Qwen2.5-1.5B-Instruct"])
    with pytest.raises(SystemExit, match="no pinned revision"):
        RUN.main(["forecast", "--inputs", str(fn), "--out", str(tmp_path / "o"), "--judge", "not/a-pilot-judge", "--registration-commit", "abc"])


def test_the_package_never_ships_a_go_note():
    assert not RUN.GO_NOTE.exists(), "pilot/GO_98_RUN.txt must only ever be created from Brando's own words 'go 98 run'"


def test_forecast_refuses_non_pilot_inputs_and_fake_judge_needs_no_go(tmp_path):
    inputs, _ = PL.make_stub((3, 3, 3))
    fn = tmp_path / "in.jsonl.gz"; PL.write_jsonl_gz(fn, [dict(inputs[0], split="analysis")] + inputs[1:])
    with pytest.raises(SystemExit, match="pilot-split"):
        RUN.main(["forecast", "--inputs", str(fn), "--out", str(tmp_path / "o"), "--judge", "fake:a"])
    PL.write_jsonl_gz(fn, inputs)
    with pytest.raises(SystemExit) as e:
        RUN.main(["forecast", "--inputs", str(fn), "--out", str(tmp_path / "o"), "--judge", "fake:a"])
    assert e.value.code == 0 and (tmp_path / "o" / "fake_a.jsonl").exists()
    assert len((tmp_path / "o" / "fake_a.jsonl").read_text().splitlines()) == 9


def test_limit_slice_writes_to_a_separate_preflight_folder(tmp_path):
    inputs, _ = PL.make_stub((6, 6, 6)); fn = tmp_path / "in.jsonl.gz"; PL.write_jsonl_gz(fn, inputs)
    with pytest.raises(SystemExit):
        RUN.main(["forecast", "--inputs", str(fn), "--out", str(tmp_path / "o"), "--judge", "fake:a", "--limit", "6"])
    assert len((tmp_path / "o" / "preflight" / "fake_a.jsonl").read_text().splitlines()) == 6 and not (tmp_path / "o" / "fake_a.jsonl").exists()


def test_raw_text_cannot_be_written_inside_the_repository():
    assert RUN.in_git_worktree(EXP98 / "pilot" / "items") and not RUN.in_git_worktree("/var/tmp/somewhere_else")


# ------------------------------------------------------------------------------------------------ item building against a tiny synthetic raw release
def _tiny_raw(root):
    import pandas as pd
    (root / "hs2").mkdir(parents=True); (root / "sum").mkdir(); (root / "mtb").mkdir()
    with gzip.open(root / "hs2/validation.jsonl.gz", "wt") as fh:
        fh.write(json.dumps(dict(prompt="p1", response="r1", helpfulness="3")) + "\n")
    (root / "sum/model_annotations.aligned.jsonl").write_text(json.dumps(dict(id="dm-test-abc", model_id="M1", decoded="a summary")) + "\n")
    pd.DataFrame(dict(id=["abc"], article=["the article"], highlights=["h"])).to_parquet(root / "sum/cnndm_3.0.0_test.parquet")
    conv_a = [dict(role="user", content="q"), dict(role="assistant", content="answer a")]
    conv_b = [dict(role="user", content="q"), dict(role="assistant", content="answer b")]
    pd.DataFrame(dict(question_id=[81], model_a=["alpaca-13b"], model_b=["gpt-3.5-turbo"], winner=["model_b"], judge=["j"], conversation_a=[conv_a], conversation_b=[conv_b], turn=[1])).to_parquet(root / "mtb/human.parquet")
    h = PL.sha256_text
    tid_mt = L.mtb_task_id(81, 1, "alpaca-13b", "gpt-3.5-turbo"); left, right = L.mtb_left_right(tid_mt, "alpaca-13b", "gpt-3.5-turbo")
    conv = {"alpaca-13b": [["user", "q"], ["assistant", "answer a"]], "gpt-3.5-turbo": [["user", "q"], ["assistant", "answer b"]]}
    ch = lambda c: h(json.dumps(c, ensure_ascii=False))
    return [
        dict(set="helpsteer2", task_id="helpsteer2/" + h("p1\x00r1")[:24], group_id=h("p1"), counts=[0, 0, 1, 2, 0], n_votes=3, prompt_sha256=h("p1"), response_sha256=h("r1"), split="pilot"),
        dict(set="summeval_consistency", task_id="summeval/dm-test-abc::M1", group_id="dm-test-abc", counts=[0, 0, 0, 1, 2], n_votes=3, system_id="M1", article_sha256=h("the article"), summary_sha256=h("a summary"), split="pilot"),
        dict(set="mtbench_human", task_id=tid_mt, group_id="81", counts=[0, 1, 0], n_votes=1, turn=1, left_model=left, right_model=right, left_output_conv_sha256=ch(conv[left]), right_output_conv_sha256=ch(conv[right]), split="pilot"),
    ]


def test_build_items_joins_text_checks_every_hash_and_separates_human_counts(tmp_path):
    pytest.importorskip("pandas"); pytest.importorskip("pyarrow")
    rows = _tiny_raw(tmp_path / "raw")
    man = tmp_path / "full.jsonl.gz"; PL.write_jsonl_gz(man, rows)
    inputs, human, rep = PL.build_items(tmp_path / "raw", man, "pilot")
    assert rep["n_items"] == 3 and rep["hash_mismatches"] == 0
    assert human[rows[1]["task_id"]] == [0, 0, 0, 1, 2]
    for it in inputs:
        PL.assert_judge_input_clean(it)
        assert "counts" not in json.dumps(it)
    mt = next(i for i in inputs if i["set"] == "mtbench_human")
    assert mt["fields"]["conv_left"][1][1] == ("answer a" if rows[2]["left_model"] == "alpaca-13b" else "answer b")
    rows[0]["response_sha256"] = "0" * 64                                      # a changed or wrong text is a readiness failure
    PL.write_jsonl_gz(man, rows)
    with pytest.raises(ValueError, match="hash mismatches"):
        PL.build_items(tmp_path / "raw", man, "pilot")
    rows[0]["response_sha256"] = PL.sha256_text("r1"); rows[1]["counts"] = None
    PL.write_jsonl_gz(man, rows)
    with pytest.raises(ValueError, match="full manifest"):
        PL.build_items(tmp_path / "raw", man, "pilot")


# ------------------------------------------------------------------------------------------------ cost estimator, pins, token stats, frozen hashes
def test_cost_estimator_is_ordered_and_flags_the_secondary_token_cap(tmp_path, monkeypatch):
    import estimate_pilot_cost as E
    est = {k: E.estimate(i) for i, k in enumerate(("o", "c", "p"))}
    assert 0 < est["o"]["gpu_hours_warm_cache"] < est["c"]["gpu_hours_warm_cache"] < est["p"]["gpu_hours_warm_cache"] < 48
    assert all(e["gpu_hours_if_every_judge_downloaded_cold"] > e["gpu_hours_warm_cache"] for e in est.values())
    assert est["c"]["wall_hours_two_gpus_warm"] < est["c"]["wall_hours_one_gpu_warm"]
    sec = E.secondary_plan()
    assert sec["pilot"]["min_calls"] == 7 + 11 + 12 == 30 and sec["pilot"]["total_tokens"] < 2_000_000
    assert sec["full_4452"]["min_calls"] == 150 <= 200 and sec["full_4452"]["total_tokens"] > 2_000_000   # protocol inconsistency, see PILOT_COST_ESTIMATE.md
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path / "e.md"), str(tmp_path / "e.json")])
    E.main()
    assert "ESTIMATE" in (tmp_path / "e.md").read_text() and json.loads((tmp_path / "e.json").read_text())["label"].startswith("ESTIMATE")


def test_committed_cost_estimate_matches_the_script(tmp_path, monkeypatch):
    import estimate_pilot_cost as E
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path / "e.md"), str(tmp_path / "e.json")])
    E.main()
    assert (tmp_path / "e.md").read_text() == (EXP98 / "pilot/PILOT_COST_ESTIMATE.md").read_text()
    assert (tmp_path / "e.json").read_text() == (EXP98 / "pilot/pilot_cost_estimate.json").read_text()


def test_pins_file_matches_the_protocol_pool_and_is_not_frozen_yet():
    pins = json.loads((EXP98 / "pilot/model_pins.json").read_text())
    ids = [j["model_id"] for j in pins["judges"]]
    protocol = (EXP98 / "PROTOCOL.md").read_text()
    sec5 = protocol[protocol.index("## 5. Judge pool"):protocol.index("## 6.")]
    assert set(ids) == set(re.findall(r"`((?:meta-llama|google|Qwen|microsoft|mistralai)/[A-Za-z0-9.\-]+)`", sec5)) and len(ids) == 7
    src = next(EXP98.parent.glob("94_*/scripts/run_exp94.py")).read_text()
    assert all(f'"{i}"' in src for i in ids)                                   # equals the Exp 94 JUDGES list
    assert pins["frozen"] is False and all(re.fullmatch(r"[0-9a-f]{40}", j["revision"]) for j in pins["judges"])


def test_token_stats_cover_all_tasks_and_the_16k_cap():
    ts = json.loads((EXP98 / "pilot/token_stats.json").read_text())
    assert sum(v["n_tasks"] for v in ts["sets"].values()) == 4452 and ts["longest_prompt_tokens_any_task_any_counted_tokenizer"] < ts["context_cap_tokens"] == 16384
    assert {k: ts["sets"][f"pilot/{k}"]["n_tasks"] for k in L.SETS} == {"helpsteer2": 206, "summeval_consistency": 320, "mtbench_human": 354}


def test_frozen_runner_and_lib_hashes_are_unchanged():
    rec = json.loads((EXP98 / "manifest/data_manifest.json").read_text())["frozen_code"]
    root = EXP98.parent.parent
    for k in ("run_exp94_py", "run_judges_py", "exp98_lib_py"):
        assert hashlib.sha256((root / rec[k]["path"]).read_bytes()).hexdigest() == rec[k]["sha256"], k
    assert hashlib.sha256((EXP98 / "manifest/task_manifest.jsonl.gz").read_bytes()).hexdigest() == json.loads((EXP98 / "manifest/data_manifest.json").read_text())["task_manifest"]["sha256"]


# ------------------------------------------------------------------------------------------------ launch file and the committed dry-run output
def test_launch_script_refuses_every_gpu_step_without_the_go_note():
    import shutil, subprocess
    if shutil.which("bash") is None:
        pytest.skip("no bash")
    sh = EXP98 / "pilot" / "LAUNCH_COMMANDS_PILOT.sh"
    assert subprocess.run(["bash", "-n", str(sh)]).returncode == 0
    env = dict(__import__("os").environ, REPO=str(EXP98.parent.parent))
    for step in ("snap_health", "preflight", "baseline", "forecast_all", "analyze"):
        r = subprocess.run(["bash", str(sh), step], capture_output=True, text=True, env=env)
        assert r.returncode == 3 and "go 98 run" in r.stdout, (step, r.stdout, r.stderr)
    assert subprocess.run(["bash", str(sh), "nonsense"], capture_output=True, env=env).returncode == 2


def test_committed_dry_run_output_is_synthetic_schema_valid_and_labelled():
    d = EXP98 / "pilot" / "dry_run_output"
    res = json.loads((d / "pilot_results.json").read_text())
    PL.validate_results_schema(res)
    assert res["mode"] == "dry-run-synthetic-stub" and res["stub_note"].startswith("SYNTHETIC STUB")
    assert res["label_copy_control"]["passes"] and res["gate"]["draws"] == 2000
    assert "Exp 98 pilot results (dry-run-synthetic-stub)" in (d / "PILOT_TABLE.md").read_text()


def test_checklist_and_launch_file_state_the_go_rule_and_gate_meaning():
    chk = (EXP98 / "pilot" / "GO_98_RUN_CHECKLIST.md").read_text()
    for needle in ("go 98 run", "nvidia-smi", "CUDA_VISIBLE_DEVICES", "16,384", "INCONCLUSIVE", "1,800 of the 2,000", "NOT RUN"):
        assert needle in chk, needle
