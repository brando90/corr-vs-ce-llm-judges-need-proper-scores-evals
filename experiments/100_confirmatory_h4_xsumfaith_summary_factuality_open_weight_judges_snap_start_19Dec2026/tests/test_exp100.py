"""Exp 100 unit tests (CPU, no data, no model, no network). Run: python3 -m pytest -q tests/ (from the experiment folder)."""
import importlib.util, json, re, sys
from pathlib import Path
import pytest

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
import exp100_lib as L
import exp100_pilot_lib as PL
import run_exp100 as R
import run_exp100_pilot as RP


def test_pilot_split_is_20_percent_of_articles_and_deterministic():
    gs = [f"g{i}" for i in range(500)]
    pil, ana = L.pilot_split("xsumfaith", gs)
    assert len(pil) == 100 and len(ana) == 400 and not (pil & ana)
    assert L.pilot_split("xsumfaith", list(reversed(gs))) == (pil, ana)


def test_one_set_and_binary_labels():
    assert L.SETS == ("xsumfaith",) and L.PRIMARY_SET == "xsumfaith"
    assert PL.SET_LABELS["xsumfaith"] == ["1", "2"] and PL.SET_K == {"xsumfaith": 2}


def test_prompt_wording_and_template_hash():
    item = dict(id="t", set="xsumfaith", group_id="g", split="pilot", K=2, labels=["1", "2"], fields=dict(document="ARTICLE TEXT", summary="SUMMARY TEXT"))
    msg = PL.render_user_message(item)
    assert "<article>\nARTICLE TEXT\n</article>" in msg and "<summary>\nSUMMARY TEXT\n</summary>" in msg
    assert "1 = the summary is not factual" in msg and "2 = the summary is factual" in msg and msg.endswith("nothing else.")
    assert "BERTS2S" not in msg and PL.prompt_template_hash() == PL.prompt_template_hash()
    with pytest.raises(ValueError):
        PL.render_user_message(dict(item, set="other"))


def test_judge_input_is_clean_and_forbidden_keys_raise():
    item = dict(id="t", set="xsumfaith", group_id="g", split="pilot", K=2, labels=["1", "2"], fields=dict(document="d", summary="s"))
    PL.assert_judge_input_clean(item)
    for bad in ("counts", "votes", "is_factual", "worker_id", "system", "winner"):
        with pytest.raises(ValueError):
            PL.assert_judge_input_clean(dict(item, **{bad: 1}))


def test_build_items_checks_text_hashes_and_counts_order(tmp_path):
    rows = []
    for k, (doc, summ, counts) in enumerate((("d1", "s1", [2, 1]), ("d2", "s2", [0, 3]))):
        rows.append(dict(task_id=f"xsf/{k}", set="xsumfaith", group_id=f"b{k}", split="pilot", document=doc, summary=summ, counts=counts, system="X",
                         document_sha256=PL.sha256_text(doc), summary_sha256=PL.sha256_text(summ)))
    p = tmp_path / "full.jsonl.gz"; PL.write_jsonl_gz(p, rows)
    inputs, human, rep = PL.build_items(p, split="pilot")
    assert human == {"xsf/0": [2, 1], "xsf/1": [0, 3]} and rep["n_items"] == 2 and all("system" not in i["fields"] and "system" not in i for i in inputs)
    for i in inputs:
        PL.assert_judge_input_clean(i)
    rows[1]["summary"] = "tampered"; PL.write_jsonl_gz(p, rows)
    with pytest.raises(ValueError):
        PL.build_items(p, split="pilot")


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
    res = PL.run_dry(tmp_path / "dry", scenario="mixed", tasks_per_set=(180,), gate_draws=100, ci_draws=100)
    assert res["label_copy_control"]["passes"] and res["decision"]["status"] in ("PILOT_PASSED_non_dominant_pooled", "INCONCLUSIVE_dominant_pool")
    assert "pooled" in res and set(res["sets"]) == set(L.SETS)
    out = R.selftest(tmp_path / "st", scenario="mixed", reps=4, splits=3, n=30, tasks_per_set=(480,))
    d = out["decision"]
    assert d["verdict"] in ("CONFIRMED", "REFUTED", "INCONCLUSIVE") and len(d["holm_adjusted_p"]) == 2 and set(d["holm_adjusted_p"]) == {"xsumfaith|spearman", "xsumfaith|pearson"}
    assert set(d["secondary_holm_families"]) == {"ce", "tvd"} and all(len(v["holm_adjusted_p"]) == 2 for v in d["secondary_holm_families"].values())
    assert set(out["selector_summary"]) == {"xsumfaith"}
    ps = out["selector_summary"]["xsumfaith"]["pick_share"]
    assert all(abs(sum(v) - 1) < 1e-9 for v in ps.values()) and len(ps["rps"]) == 7
    assert "all_judges_at_or_below_base_rate" in out["sets"]["xsumfaith"]["position_and_base_rate"]


def test_dominated_pool_stops_the_pilot(tmp_path):
    res = PL.run_dry(tmp_path / "dom", scenario="dominated", tasks_per_set=(360,), gate_draws=200, ci_draws=50)
    assert res["decision"]["status"] == "INCONCLUSIVE_dominant_pool" and res["decision"]["stop"] is True


def _cells(m1, m2, h1=3.0, h2=3.0, p1=0.001, p2=0.001):
    return {("xsumfaith", "spearman"): dict(mean=m1, lo=m1 - 1, hi=h1, p=p1), ("xsumfaith", "pearson"): dict(mean=m2, lo=m2 - 1, hi=h2, p=p2)}


def test_verdict_two_cell_family():
    assert L.verdict(_cells(2.5, 2.5)) == "CONFIRMED"
    assert L.verdict(_cells(2.5, 2.5, p1=0.04, p2=0.04)) == "INCONCLUSIVE"      # Holm: 0.08 > 0.05
    assert L.verdict(_cells(2.5, -2.0)) == "REFUTED"                             # negative and Holm-significant, applied first
    assert L.verdict(_cells(0.2, 0.3, h1=0.8, h2=2.0, p1=0.4, p2=0.4)) == "REFUTED"   # one comparator's upper bound below the +1 margin
    assert L.verdict(_cells(2.5, 2.5), readiness_ok=False) == "INCONCLUSIVE" and L.verdict(_cells(2.5, 2.5), pilot_ok=False) == "INCONCLUSIVE"
    assert L.verdict({("xsumfaith", "spearman"): dict(mean=3, lo=2, hi=4, p=0.001)}) == "INCONCLUSIVE"   # wrong family size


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
                 dict(decision=dict(status="PILOT_PASSED_non_dominant_on_all_sets"), mode="real-pilot"),
                 dict(decision=dict(status="PILOT_PASSED_non_dominant_pooled"), mode="real-pilot", judges=["x"])):
        p.write_text(json.dumps(body))
        ok, note = R.load_pilot_status(p)
        assert not ok
    assert R.load_pilot_status("")[0] is False


def test_real_analysis_refuses_unregistered_settings():
    class A: pass
    a = A(); a.reps, a.splits, a.n = 20, 5, 30; a.registration_commit = "a" * 40; a.human = ""; a.inputs = ""; a.secondary_unanimous = False
    with pytest.raises(RP.GoRefused):
        R._registered_analysis_guard(a, [j["model_id"] for j in RP.load_pins()["judges"]])


def test_launcher_matches_manifest_and_registration_writer():
    """Launcher item counts, input hashes, projection factor and cap agree with the committed manifest summary and with write_registration_json.py."""
    summ = json.loads((EXP / "manifest" / "manifest_summary.json").read_text())
    sh = (EXP / "pilot" / "launch100.sh").read_text()
    wr = (EXP / "scripts" / "write_registration_json.py").read_text()
    pil = re.search(r"pilot\)\s+NEED=(\d+);.*?EXPECT=([0-9a-f]{64})", sh)
    pri = re.search(r"primary\)\s+NEED=(\d+);.*?EXPECT=([0-9a-f]{64})", sh)
    assert int(pil.group(1)) == summ["per_set_split"]["xsumfaith"]["pilot"] == 364
    assert int(pri.group(1)) == summ["per_set_split"]["xsumfaith"]["analysis"] == 1494
    assert f'pilot_inputs_sha256="{pil.group(2)}"' in wr and f'analysis_inputs_sha256="{pri.group(2)}"' in wr
    assert "t * 1494 / 364 * 1.10" in sh and 'CAP_SECONDS="${CAP_SECONDS:-7200}"' in sh
    assert summ["articles_per_split"] == {"pilot": 99, "analysis": 396}
    assert summ["full_manifest_sha256"] in wr


def test_no_exp99_arena_leftovers_in_registered_files():
    bad = ("arena", "exp99", "both_bad", "thirds", "20261398", "20261399", "20261400", "left/tie", "6,000")
    for f in list((EXP / "scripts").glob("*.py")) + [EXP / "pilot" / "launch100.sh"]:
        txt = f.read_text()
        assert not [b for b in bad if b in txt], (f.name, [b for b in bad if b in txt])


def test_seeds_and_constants_are_the_registered_ones():
    assert (L.GATE_SEED, R.PRIMARY_SEED, R.N_LABELED, R.REPS, R.SPLITS_PER_REP) == (20261410, 20261411, 100, 1000, 50)
    assert (L.EPS_FLOOR, L.MARGIN_POINTS, L.GATE_DRAWS, L.GATE_THRESHOLD, PL.TOKEN_CAP, PL.MASS_GATE) == (1e-6, 1.0, 2000, 0.9, 16384, 0.5)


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
    assert reg["launcher_sha256"] == PL.sha256_file(EXP / "pilot" / "launch100.sh"), "launcher changed after registration"
    assert reg["tests_sha256"] == PL.sha256_file(EXP / "tests" / "test_exp100.py"), "tests changed after registration"
    assert reg["exp98_protocol_sha256"] == PL.sha256_file(next((EXP.parent).glob("98_*/PROTOCOL.md")))
    assert set(RP.REGISTERED_CODE) <= set(reg["code_sha256"]) and RP.registration_problems() == []
    assert reg["primary_seed"] == R.PRIMARY_SEED and reg["pilot_gate_seed"] == L.GATE_SEED and reg["n_labeled"] == R.N_LABELED
    assert reg["judges"] == [f"{j['model_id']}@{j['revision']}" for j in pins["judges"]]
    # the pins are Exp 98's, byte for byte (so Exp 99's too)
    exp98 = sorted((EXP.parent).glob("98_*"))[0]
    assert PL.sha256_file(exp98 / "pilot" / "model_pins.json") == reg["pins_sha256"]
