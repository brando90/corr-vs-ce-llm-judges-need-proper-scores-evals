"""Exp 99 unit tests (CPU, no data, no model, no network). Run: python3 -m pytest -q tests/ (from the experiment folder)."""
import importlib.util, json, sys
from pathlib import Path
import pytest

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
import exp99_lib as L
import exp99_pilot_lib as PL
import run_exp99 as R
import run_exp99_pilot as RP


def test_mtb_instr_is_exp98_text_byte_for_byte():
    p = next((EXP.parent).glob("98_*/scripts/exp98_pilot_lib.py"))
    spec = importlib.util.spec_from_file_location("exp98_pilot_lib_ro", p)
    src = p.read_text()
    start = src.index("MTB_INSTR = ("); end = src.index("\n\n\n", start)
    ns = {}
    exec(src[start:end], ns)
    assert ns["MTB_INSTR"] == PL.MTB_INSTR


def test_vote_remap_all_cases():
    assert L.arena_remap_vote("tie", "m1", "m2", "m1", "m2") == 1
    assert L.arena_remap_vote("both_bad", "m1", "m2", "m1", "m2") == 1
    assert L.arena_remap_vote("model_a", "m1", "m2", "m1", "m2") == 0 and L.arena_remap_vote("model_a", "m1", "m2", "m2", "m1") == 2
    assert L.arena_remap_vote("model_b", "m1", "m2", "m1", "m2") == 2 and L.arena_remap_vote("model_b", "m1", "m2", "m2", "m1") == 0
    with pytest.raises(ValueError):
        L.arena_remap_vote("model_a", "m1", "m2", "x", "y")
    with pytest.raises(KeyError):
        L.arena_remap_vote("nonsense", "m1", "m2", "m1", "m2")


def test_orientation_is_deterministic_symmetric_and_roughly_balanced():
    flips = 0
    for i in range(2000):
        tid = L.arena_task_id(f"row-{i}")
        l1, r1 = L.arena_left_right(tid, "alpha", "beta")
        l2, r2 = L.arena_left_right(tid, "beta", "alpha")       # input order must not matter
        assert (l1, r1) == (l2, r2) and {l1, r1} == {"alpha", "beta"}
        flips += l1 == "beta"
    assert 900 < flips < 1100


def test_normalization_and_group_id():
    assert L.normalize_prompt("  Hello   World\n") == "hello world"
    assert L.group_id_of("Hello  World") == L.group_id_of("hello world ")
    assert L.group_id_of("a") != L.group_id_of("b")


def test_sample_and_strata_exactly_balanced_and_deterministic():
    ids = [f"g{i}" for i in range(10000)]
    a = L.assign_sample_and_strata(ids); b = L.assign_sample_and_strata(reversed(ids))
    assert a == b and len(a) == L.N_GROUPS_TOTAL
    counts = [sum(v == k for v in a.values()) for k in range(3)]
    assert counts == [2000, 2000, 2000]
    assert len(L.assign_sample_and_strata(ids[:50])) == 50      # fewer groups than the target: all are kept


def test_pilot_split_is_20_percent_per_stratum():
    gs = [f"g{i}" for i in range(2000)]
    pil, ana = L.pilot_split("arena_s1", gs)
    assert len(pil) == 400 and len(ana) == 1600 and not (pil & ana)


def test_labels_and_k():
    assert PL.SET_LABELS["arena_s2"] == ["1", "2", "3"] and all(k == 3 for k in PL.SET_K.values()) and set(PL.SET_K) == set(L.SETS)


def test_render_has_no_model_names_and_forbidden_keys_raise():
    item = dict(id="t", set="arena_s1", group_id="g", split="pilot", K=3, labels=["1", "2", "3"],
                fields=dict(conv_left=[["user", "q"], ["assistant", "a"]], conv_right=[["user", "q"], ["assistant", "b"]]))
    msg = PL.render_user_message(item)
    assert "Assistant A" in msg and "<conversation_with_assistant_B>" in msg and msg.endswith("nothing else.")
    PL.assert_judge_input_clean(item)
    for bad in ("counts", "winner", "left_model", "model_a"):
        with pytest.raises(ValueError):
            PL.assert_judge_input_clean(dict(item, **{bad: 1}))


def test_go_note_requires_brandos_words(tmp_path):
    p = tmp_path / "GO.txt"
    with pytest.raises(RP.GoRefused):
        RP.require_go(p)
    p.write_text("nothing relevant")
    with pytest.raises(RP.GoRefused):
        RP.require_go(p)
    p.write_text('Brando, Dec 19 13:23: "sure do them, make progress, go!"')
    assert RP.require_go(p)


def test_pilot_dry_run_and_primary_selftest(tmp_path):
    res = PL.run_dry(tmp_path / "dry", scenario="mixed", tasks_per_set=(60, 60, 60), gate_draws=100, ci_draws=100)
    assert res["label_copy_control"]["passes"] and res["decision"]["status"] in ("PILOT_PASSED_non_dominant_pooled", "INCONCLUSIVE_dominant_pool")
    assert "pooled" in res and set(res["sets"]) == set(L.SETS)
    out = R.selftest(tmp_path / "st", scenario="mixed", reps=4, splits=3, n=30, tasks_per_set=(240, 240, 240))
    d = out["decision"]
    assert d["verdict"] in ("CONFIRMED", "REFUTED", "INCONCLUSIVE") and len(d["holm_adjusted_p"]) == 2 and set(d["holm_adjusted_p"]) == {"arena|spearman", "arena|pearson"}
    assert set(d["secondary_holm_families"]) == {"ce", "tvd"} and all(len(v["holm_adjusted_p"]) == 2 for v in d["secondary_holm_families"].values())
    assert set(out["selector_summary"]) == {"arena"} and set(out["descriptive_thirds_selector_summary"]) == set(L.SETS)
    ps = out["selector_summary"]["arena"]["pick_share"]
    assert all(abs(sum(v) - 1) < 1e-9 for v in ps.values()) and len(ps["rps"]) == 7
    assert "all_judges_at_or_below_base_rate" in out["sets"]["arena"]["position_and_base_rate"]


def test_dominated_pool_stops_the_pilot(tmp_path):
    res = PL.run_dry(tmp_path / "dom", scenario="dominated", tasks_per_set=(120, 120, 120), gate_draws=200, ci_draws=50)
    assert res["decision"]["status"] == "INCONCLUSIVE_dominant_pool" and res["decision"]["stop"] is True


def _cells(m1, m2, h1=3.0, h2=3.0, p1=0.001, p2=0.001):
    return {("arena", "spearman"): dict(mean=m1, lo=m1 - 1, hi=h1, p=p1), ("arena", "pearson"): dict(mean=m2, lo=m2 - 1, hi=h2, p=p2)}


def test_verdict_two_cell_family():
    assert L.verdict(_cells(2.5, 2.5)) == "CONFIRMED"
    assert L.verdict(_cells(2.5, 2.5, p1=0.04, p2=0.04)) == "INCONCLUSIVE"      # Holm: 0.08 > 0.05
    assert L.verdict(_cells(2.5, -2.0)) == "REFUTED"                             # negative and Holm-significant, applied first
    assert L.verdict(_cells(0.2, 0.3, h1=0.8, h2=2.0, p1=0.4, p2=0.4)) == "REFUTED"   # one comparator's upper bound below the +1 margin
    assert L.verdict(_cells(2.5, 2.5), readiness_ok=False) == "INCONCLUSIVE" and L.verdict(_cells(2.5, 2.5), pilot_ok=False) == "INCONCLUSIVE"
    assert L.verdict({("arena", "spearman"): dict(mean=3, lo=2, hi=4, p=0.001)}) == "INCONCLUSIVE"   # wrong family size


def test_go_note_must_name_registration_commit(tmp_path):
    p = tmp_path / "GO.txt"; c = "a" * 40
    p.write_text('"sure do them, make progress, go!"')
    with pytest.raises(RP.GoRefused):
        RP.require_go(p, registration_commit=c)
    p.write_text(f'"sure do them, make progress, go!" registration commit {c}')
    assert RP.require_go(p, registration_commit=c)
    with pytest.raises(RP.GoRefused):
        RP.require_go(p, registration_commit="abc")


def test_pilot_status_binding_refuses_stubs_and_exploratory(tmp_path):
    p = tmp_path / "pilot_results.json"
    for body in (dict(decision=dict(status="PILOT_PASSED_non_dominant_pooled"), mode="dry-run-synthetic-stub"),
                 dict(decision=dict(status="PILOT_PASSED_non_dominant_on_all_three_sets"), mode="real-pilot"),
                 dict(decision=dict(status="PILOT_PASSED_non_dominant_pooled"), mode="real-pilot", judges=["x"])):
        p.write_text(json.dumps(body))
        ok, note = R.load_pilot_status(p)
        assert not ok
    assert R.load_pilot_status("")[0] is False


def test_real_analysis_refuses_unregistered_settings():
    class A: pass
    a = A(); a.reps, a.splits, a.n = 20, 5, 30; a.registration_commit = "a" * 40; a.human = ""; a.inputs = ""; a.secondary_no_both_bad = False
    with pytest.raises(RP.GoRefused):
        R._registered_analysis_guard(a, [j["model_id"] for j in RP.load_pins()["judges"]])


def test_registration_is_frozen():
    """Fails if the prompt wording, pins, protocol, manifest or any registered script changes after REGISTRATION.json was written."""
    reg = json.loads((EXP / "REGISTRATION.json").read_text())
    pins = json.loads((EXP / "pilot" / "model_pins.json").read_text())
    assert pins["frozen"] is True and len(pins["judges"]) == 7 and all(len(j["revision"]) == 40 for j in pins["judges"])
    assert "NOT FROZEN" not in PL.PROMPT_VERSION
    assert reg["prompt_version"] == PL.PROMPT_VERSION and reg["prompt_template_sha256"] == PL.prompt_template_hash(), "prompt wording changed after registration"
    assert reg["pins_sha256"] == PL.sha256_file(EXP / "pilot" / "model_pins.json"), "pins changed after registration"
    assert reg["protocol_sha256"] == PL.sha256_file(EXP / "PROTOCOL.md"), "protocol changed after registration"
    assert reg["task_manifest_sha256"] == PL.sha256_file(EXP / "manifest" / "task_manifest.jsonl.gz"), "manifest changed after registration"
    for f, h in reg["code_sha256"].items():
        assert PL.sha256_file(EXP / "scripts" / f) == h, f"{f} changed after registration"
    assert reg["launcher_sha256"] == PL.sha256_file(EXP / "pilot" / "launch99.sh"), "launcher changed after registration"
    assert reg["tests_sha256"] == PL.sha256_file(EXP / "tests" / "test_exp99.py"), "tests changed after registration"
    assert reg["exp98_protocol_sha256"] == PL.sha256_file(next((EXP.parent).glob("98_*/PROTOCOL.md")))
    assert set(RP.REGISTERED_CODE) <= set(reg["code_sha256"]) and RP.registration_problems() == []
    assert reg["primary_seed"] == R.PRIMARY_SEED and reg["pilot_gate_seed"] == L.GATE_SEED and reg["n_labeled"] == R.N_LABELED
    assert reg["judges"] == [f"{j['model_id']}@{j['revision']}" for j in pins["judges"]]
    # the pins are Exp 98's, byte for byte
    exp98 = sorted((EXP.parent).glob("98_*"))[0]
    assert PL.sha256_file(exp98 / "pilot" / "model_pins.json") == reg["pins_sha256"]
