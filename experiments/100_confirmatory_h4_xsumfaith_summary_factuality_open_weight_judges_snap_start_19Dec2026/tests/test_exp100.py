"""Exp 100 unit tests (CPU, no data, no model, no network). Run: python3 -m pytest -q tests/ (from the experiment folder)."""
import importlib.util, json, re, sys
from pathlib import Path
import numpy as np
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


def test_real_analysis_refuses_unregistered_settings(monkeypatch):
    class A: pass
    a = A(); a.reps, a.splits, a.n = 20, 5, 30; a.registration_commit = "a" * 40; a.human = ""; a.inputs = ""; a.secondary_unanimous = False
    a.full_manifest = ""; a.forecasts = ""; a.forecast_sums = ""
    names = [j["model_id"] for j in RP.load_pins()["judges"]]
    with pytest.raises(RP.GoRefused):          # the real freeze check refuses (no such commit / unfrozen checkout), whatever the state of this checkout
        R._registered_analysis_guard(a, names)
    monkeypatch.setattr(RP, "verify_freeze", lambda c, probe=None: dict(registration_commit=c))     # even with the freeze check passed, unregistered settings are refused
    with pytest.raises(RP.GoRefused, match="registered analysis uses"):
        R._registered_analysis_guard(a, names)
    a.reps, a.splits, a.n = 1000, 50, 100
    with pytest.raises(RP.GoRefused, match="seven pinned judges"):
        R._registered_analysis_guard(a, names[:3])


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
    assert "t * 1494 / 364 * 1.10" in sh and "REG_CAP_SECONDS=7200" in sh and 'CAP_SECONDS="$REG_CAP_SECONDS"' in sh and "${CAP_SECONDS:-" not in sh
    assert 'used_seconds pilot' in sh and 'timeout -k 30 "$(( left - 60 ))"' in sh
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


# ---------------------------------------------------------------------------------------------------------- launcher (P1, P2, P4)
import ast, os, subprocess, shutil, hashlib, textwrap

LAUNCHER = EXP / "pilot" / "launch100.sh"


def _heredocs():
    """[(argv words of the python command line, body, lineno)] for every python heredoc of the launcher."""
    out, lines = [], LAUNCHER.read_text().splitlines()
    for i, l in enumerate(lines):
        m = re.search(r"""\$PY" (.*?)<<'PYEOF'""", l)
        if m:
            j = i + 1; body = []
            while lines[j].strip() != "PYEOF":
                body.append(lines[j]); j += 1
            out.append((m.group(1).split(), "\n".join(body), i + 1))
    return out


def test_launcher_is_valid_bash():
    if not shutil.which("bash"):
        pytest.skip("no bash")
    r = subprocess.run(["bash", "-n", str(LAUNCHER)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_launcher_isolated_python_heredocs_can_import_what_they_import():
    """P1: `python -I` drops the working directory from sys.path. Every python -I heredoc that imports anything outside the standard library must first put its
    folder on sys.path (sys.path.insert) - checked statically for all of them, and the two that import the repository modules are executed under `python -I`."""
    hd = _heredocs()
    assert len(hd) >= 5
    stdlib = set(sys.stdlib_module_names)
    for words, body, ln in hd:
        tree = ast.parse(body)
        inserted_at = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "insert"
                       and isinstance(n.func.value, ast.Attribute) and n.func.value.attr == "path"]
        for n in ast.walk(tree):
            mods = [a.name.split(".")[0] for a in n.names] if isinstance(n, ast.Import) else ([n.module.split(".")[0]] if isinstance(n, ast.ImportFrom) else [])
            for m in mods:
                if m not in stdlib:
                    assert "-I" in words and any(k < n.lineno for k in inserted_at), f"launcher line {ln}: import {m} without a preceding sys.path.insert"
    repo_ones = [(w, b, ln) for w, b, ln in hd if re.search(r"^\s*(import|from)\s+(run_exp100|exp100_)", b, re.M)]
    assert len(repo_ones) == 2
    for words, body, ln in repo_ones:
        assert "-I" in words
        cwd = EXP / "scripts" if "import run_exp100 as R" in body and "load_pilot_status" in body else EXP
        r = subprocess.run([sys.executable, "-I", "-", ""], input=body, capture_output=True, text=True, cwd=cwd, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        assert "ModuleNotFoundError" not in r.stderr and "No module named" not in r.stderr, (ln, r.stderr[-600:])
        if cwd == EXP / "scripts":
            assert "no pilot result given" in r.stdout          # the import worked and the gate then refused the empty pilot result, as it should
            assert r.returncode != 0


@pytest.mark.parametrize("name,val", [("CAP_SECONDS", "99999"), ("IDLE_MIB", "40000"), ("CUDA_POOL", "0"), ("WORK", "/tmp/elsewhere"), ("WORK98", "/tmp/elsewhere98"), ("REPO_URL", "https://example.org/x")])
def test_launcher_refuses_environment_overrides_of_registered_constants(name, val, tmp_path):
    if not shutil.which("bash"):
        pytest.skip("no bash")
    env = {"PATH": os.environ["PATH"], "STAGE": "pilot", "REG_COMMIT": "a" * 40, name: val}
    r = subprocess.run(["bash", str(LAUNCHER)], capture_output=True, text=True, env=env, cwd=tmp_path, timeout=60)
    assert r.returncode == 2 and name in r.stderr and "registered constant" in r.stderr


def test_launcher_dirty_check_command_catches_stray_files(tmp_path):
    """P4: the launcher's own `git status` expression (extracted from the script) flags edits, untracked modules and ignored files, and passes a clean tree."""
    if not shutil.which("git") or not shutil.which("bash"):
        pytest.skip("no git or bash")
    sh = LAUNCHER.read_text()
    line = next(l for l in sh.splitlines() if l.startswith("dirty=$("))
    repo = tmp_path / "r"; (repo / "experiments" / "x" / "pilot").mkdir(parents=True)
    g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True)
    g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (repo / "experiments" / "x" / "a.py").write_text("x = 1\n"); (repo / ".gitignore").write_text("*.so\n"); g("add", "-A"); g("commit", "-q", "-m", "c")
    def dirty():
        script = f'SRC="{repo}"; EXPDIR="experiments/x"\n{line}\necho "[$dirty]"'
        return subprocess.run(["bash", "-c", script], capture_output=True, text=True).stdout.strip()
    assert dirty() == "[]"
    (repo / "experiments" / "x" / "pilot" / "GO_100_RUN.txt").write_text("go"); (repo / "experiments" / "x" / "__pycache__").mkdir(); (repo / "experiments" / "x" / "__pycache__" / "m.pyc").write_text("x")
    assert dirty() == "[]"                                                  # the go note and __pycache__ are the allowed extras
    (repo / "experiments" / "x" / "json.py").write_text("print('shadow')\n")
    assert "json.py" in dirty()
    (repo / "experiments" / "x" / "json.py").unlink(); (repo / "experiments" / "x" / "lib.so").write_text("x")
    assert "lib.so" in dirty()                                              # ignored file
    (repo / "experiments" / "x" / "lib.so").unlink(); (repo / "experiments" / "x" / "a.py").write_text("x = 2\n")
    assert "a.py" in dirty()


# ---------------------------------------------------------------------------------------------------------- freeze anchor (F1)
def test_freeze_commit_named_reads_the_last_freeze_line():
    c = "b" * 40
    assert RP.freeze_commit_named(f"text\n\nFreeze commit: `{c}`\n") == c
    assert RP.freeze_commit_named("text\nFreeze commit: PENDING\n") is None
    assert RP.freeze_commit_named("") is None and RP.freeze_commit_named(None) is None
    assert RP.freeze_commit_named(f"Freeze commit: `{c}`\nFreeze commit: PENDING\n") is None        # the last line wins
    assert RP.freeze_commit_named(f"Freeze commit: `{c[:39]}`\n") is None                              # not 40 hex
    assert (EXP / "REGISTRATION.md").read_text().rstrip("\n").splitlines()[-1] in ("Freeze commit: PENDING",) or RP.freeze_commit_named((EXP / "REGISTRATION.md").read_text())


C40 = "c" * 40
JSON_B = b'{"a": 1}\n'


def _probe(**kw):
    base = dict(is_git=True, head=C40, json_at_commit=JSON_B, has_origin_main=True, md_at_origin_main=f"x\nFreeze commit: `{C40}`\n",
                commit_is_ancestor_of_origin_main=True, commit_is_ancestor_of_head=True)
    base.update(kw)
    return base


def test_check_freeze_anchor_cases():
    ok = lambda p, md="Freeze commit: PENDING\n", js=JSON_B: RP.check_freeze_anchor(C40, p, js, md)[0]
    assert ok(_probe()) == []
    assert ok(_probe(head="d" * 40)) == []                                                  # a descendant of the freeze commit (the follow-up commit) is fine
    assert any("HEAD" in x for x in ok(_probe(head="d" * 40, commit_is_ancestor_of_head=False)))
    assert any("byte-equal" in x for x in ok(_probe(), js=b'{"a": 2}\n'))                    # a regenerated JSON in the checkout
    assert any("byte-equal" in x for x in ok(_probe(json_at_commit=None)))
    assert any("names freeze commit" in x for x in ok(_probe(md_at_origin_main="Freeze commit: `" + "e" * 40 + "`\n")))
    assert any("does not name" in x for x in ok(_probe(md_at_origin_main="Freeze commit: PENDING\n")))
    assert any("ancestor of origin/main" in x for x in ok(_probe(commit_is_ancestor_of_origin_main=False)))
    assert any("no REGISTRATION.md" in x or "has no REGISTRATION.md" in x for x in ok(_probe(md_at_origin_main=None)))
    assert any("not a git checkout" in x for x in ok(dict(is_git=False)))
    # no origin/main (a bare clone of the commit): the checkout's own REGISTRATION.md must name the commit
    p = _probe(has_origin_main=False)
    assert ok(p, md=f"Freeze commit: `{C40}`\n") == []
    assert any("does not name" in x for x in ok(p, md="Freeze commit: PENDING\n"))


def test_verify_freeze_refuses_pending_registration_and_bad_hash(monkeypatch):
    with pytest.raises(RP.GoRefused):
        RP.verify_freeze("abc")
    # with the file hashes consistent but the registration still PENDING, nothing passes as frozen
    monkeypatch.setattr(RP, "registration_problems", lambda: [])
    pending = lambda c: dict(is_git=True, head=c, json_at_commit=RP.REGISTRATION.read_bytes(), has_origin_main=False, commit_is_ancestor_of_head=True)
    md = (EXP / "REGISTRATION.md").read_text()
    if RP.freeze_commit_named(md) is None:
        with pytest.raises(RP.GoRefused, match="freeze anchor"):
            RP.verify_freeze(C40, probe=pending)


def test_git_probe_on_a_temporary_repository(tmp_path):
    if not shutil.which("git"):
        pytest.skip("no git")
    repo = tmp_path / "r"; rel = "experiments/x"; (repo / rel).mkdir(parents=True)
    g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout.strip()
    g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (repo / rel / "REGISTRATION.json").write_bytes(JSON_B); (repo / rel / "REGISTRATION.md").write_text("Freeze commit: PENDING\n")
    g("add", "-A"); g("commit", "-q", "-m", "freeze"); f = g("rev-parse", "HEAD")
    (repo / rel / "REGISTRATION.md").write_text(f"Freeze commit: `{f}`\n"); g("commit", "-qam", "name it"); h = g("rev-parse", "HEAD")
    pr = RP.git_probe(f, repo=repo, rel=rel)
    assert pr["is_git"] and pr["head"] == h and pr["json_at_commit"] == JSON_B and pr["has_origin_main"] is False and pr["commit_is_ancestor_of_head"] is True
    g("update-ref", "refs/remotes/origin/main", h)
    pr = RP.git_probe(f, repo=repo, rel=rel)
    assert pr["has_origin_main"] and pr["commit_is_ancestor_of_origin_main"] is True and RP.freeze_commit_named(pr["md_at_origin_main"]) == f
    assert RP.check_freeze_anchor(f, pr, JSON_B, "")[0] == []
    assert RP.check_freeze_anchor(h, pr, JSON_B, "")[0] != []              # the follow-up commit is not the freeze commit named on main
    assert RP.git_probe(f, repo=tmp_path / "nogit", rel=rel)["is_git"] is False


# ---------------------------------------------------------------------------------------------------------- forecast directory (S8b), resume rule (P3), LOO reference (1i)
def _judge_files(d, names, commit, revision_override=None, stopped=None):
    pins = {j["model_id"]: j["revision"] for j in RP.load_pins()["judges"]}
    for j in names:
        fn = j.replace("/", "__").replace(":", "_")
        (d / f"{fn}.jsonl").write_text('{"id": "a"}\n')
        (d / f"forecast_status_{fn}.json").write_text(json.dumps(dict(judge=j, revision=revision_override or pins[j], registration_commit=commit, stopped=stopped)))


def _sums(d, path):
    path.write_text("".join(f"{hashlib.sha256((d / q.name).read_bytes()).hexdigest()}  {q.name}\n" for q in sorted(d.iterdir())))


def test_verify_forecast_dir(tmp_path):
    names = [j["model_id"] for j in RP.load_pins()["judges"]][:2]
    d = tmp_path / "out_primary"; d.mkdir(); sums = tmp_path / "OUT_SHA256SUMS_primary.txt"
    _judge_files(d, names, C40); _sums(d, sums)
    assert RP.verify_forecast_dir(d, names, C40, "primary")["n_files"] == 4
    (d / "extra.jsonl").write_text("{}\n")
    with pytest.raises(RP.GoRefused, match="not in the checksum"):
        RP.verify_forecast_dir(d, names, C40, "primary")
    (d / "extra.jsonl").unlink()
    with pytest.raises(RP.GoRefused, match="registration_commit"):
        RP.verify_forecast_dir(d, names, "d" * 40, "primary")
    (d / (names[0].replace("/", "__") + ".jsonl")).write_text('{"id": "tampered"}\n')
    with pytest.raises(RP.GoRefused, match="hash differs"):
        RP.verify_forecast_dir(d, names, C40, "primary")
    with pytest.raises(RP.GoRefused, match="no forecast checksum file"):
        RP.verify_forecast_dir(d, names, C40, "pilot")
    d2 = tmp_path / "o2"; d2.mkdir(); _judge_files(d2, names, C40, revision_override="0" * 40); _sums(d2, tmp_path / "s2.txt")
    with pytest.raises(RP.GoRefused, match="pinned one"):
        RP.verify_forecast_dir(d2, names, C40, "primary", sums_path=tmp_path / "s2.txt")
    d3 = tmp_path / "o3"; d3.mkdir(); _judge_files(d3, names, C40, stopped="token cap"); _sums(d3, tmp_path / "s3.txt")
    with pytest.raises(RP.GoRefused, match="stopped"):
        RP.verify_forecast_dir(d3, names, C40, "primary", sums_path=tmp_path / "s3.txt")


def test_recover_partial_tail(tmp_path):
    p = tmp_path / "f.jsonl"
    assert PL.recover_partial_tail(p) == 0                                   # no file
    p.write_bytes(b'{"a": 1}\n{"a": 2}\n'); assert PL.recover_partial_tail(p) == 0 and p.read_bytes() == b'{"a": 1}\n{"a": 2}\n'
    p.write_bytes(b'{"a": 1}\n{"a": 2}\n{"a": 3'); assert PL.recover_partial_tail(p) == 7 and p.read_bytes() == b'{"a": 1}\n{"a": 2}\n'
    p.write_bytes(b'{"a": 1}\nBROKEN\n{"a": 3}\n')
    with pytest.raises(ValueError):                                          # a corrupt line that is not the tail is never repaired silently
        PL.recover_partial_tail(p)
    p.write_bytes(b'{"a": 1'); assert PL.recover_partial_tail(p) == 7 and p.read_bytes() == b""


def test_loo_vote_reference():
    C = np.array([[0, 3], [3, 0], [1, 2], [2, 1], [1, 0]], float)           # the last summary has one vote only: left out
    r = PL.loo_vote_reference(C)
    assert r["n_summaries"] == 4 and r["tvd"] is None and np.isfinite(r["rps"]) and np.isfinite(r["ce"])
    unanimous = PL.loo_vote_reference(np.array([[0, 3], [3, 0]], float))
    assert unanimous["rps"] < 1e-6 and unanimous["ce"] < 1e-4                  # the other votes predict a unanimous vote perfectly (up to the floor)
    split = PL.loo_vote_reference(np.array([[1, 1]], float))
    assert split["rps"] > 0.9 and split["ce"] > 10                             # a 1-1 split predicts the held-out vote with a floored 0 (CE dominated by split votes)
    assert PL.loo_vote_reference(np.array([[1, 0]], float))["rps"] is None
    P = np.full((5, 2, 2), 0.5); g = np.array(list("aabbc"))
    panel = PL.metric_panel(P, C, g, draws=20)
    assert "human_leave_one_vote_out" in panel[1] and "split_base_rate_in_sample" in panel[1]
    assert "rps_skill_points_vs_split_base_rate_in_sample" in panel[0][0]
    assert not any("pilot_pool_base_rate" in k for k in panel[1])


# ---------------------------------------------------------------------------------------------------------- S2 descriptive secondaries, S3 dominated-analysis rule

def test_fit_logit_shift_recovers_a_known_shift():
    rng = np.random.default_rng(1)
    n = 4000
    z = rng.normal(-2.0, 1.0, (n, 3))
    true = np.array([0.0, 1.5, -1.0])
    y = (rng.random((n, 3)) < 1 / (1 + np.exp(-(z + true)))).astype(float)
    p = L.floor_probs(np.stack([1 - 1 / (1 + np.exp(-z)), 1 / (1 + np.exp(-z))], -1))[..., 1]
    d = np.array([R.fit_logit_shift(p[:, [j]], y[:, j])[0] for j in range(3)])
    assert np.allclose(d, true, atol=0.15)
    assert np.allclose(R.fit_logit_shift(p[:, :1], np.zeros(n)), -R.LOGIT_BOUND, atol=1e-6)     # no 'factual' vote: clipped to the bound
    P2 = np.stack([1 - p, p], -1)
    q = R.apply_logit_shift(P2, np.array([0.0, 0.0, 0.0]))
    assert np.allclose(q.sum(-1), 1) and q.min() >= L.EPS_FLOOR - 1e-12
    with pytest.raises(ValueError):
        R.apply_logit_shift(np.full((2, 2, 3), 1 / 3), np.zeros(2))


def test_heldout_discrimination_known_cases():
    xm = np.array([[0.1, 0.9], [0.2, 0.8], [0.8, 0.2], [0.9, 0.1]])
    h = np.array([[1.0, 0.0], [1.0, 0.0], [0.0, 1.0], [0.0, 1.0]])           # [no, yes] shares
    sp, auc = R.heldout_discrimination(xm, h)
    assert np.allclose(auc, [1.0, 0.0]) and sp[0] > 0.85 and sp[1] < -0.85
    sp2, auc2 = R.heldout_discrimination(xm, np.array([[0.0, 1.0]] * 4))      # no negatives: AUC undefined, Spearman undefined (constant)
    assert np.isnan(auc2).all() and np.isnan(sp2).all()


def _synth(b, d, seed, n_art=120, per=4):
    rng = np.random.default_rng(seed)
    n = n_art * per
    groups = np.repeat([f"a{i:03d}" for i in range(n_art)], per)
    z = rng.random(n) < 0.15
    yes = rng.binomial(3, np.where(z, 0.85, 0.02))
    C = np.stack([3 - yes, yes], 1).astype(float)
    s = np.asarray(b)[None, :] + np.asarray(d)[None, :] * z[:, None] + rng.normal(0, 1.0, (n, len(b)))
    p1 = 1 / (1 + np.exp(-s))
    return R.prepare_set(L.floor_probs(np.stack([1 - p1, p1], -1)), C, groups)


def test_secondaries_separate_calibration_from_discrimination():
    """Calibration-offset-only judges: the primary (raw RPS) effect is large and positive, the intercept-recalibrated effect is much smaller. The secondaries never enter decide()'s verdict."""
    ds = _synth([-5.0, -4.0, -3.0, -2.0, -1.0, 0.0], [1.5] * 6, 5)
    boot = R.run_selector_bootstrap({L.PRIMARY_SET: ds}, sets=(L.PRIMARY_SET,), reps=6, splits=4, n=60, seed=77, workers=1)
    summ = R.summarize(boot)[L.PRIMARY_SET]
    prim = summ["diff"]["rps|spearman"]["mean"]
    sec = summ["secondary"]
    assert set(sec) == set(R.SECONDARY_UNITS)
    assert prim > 1.0 and abs(sec["recal_rps"]["diff"]["spearman"]["mean"]) < prim / 2, (prim, sec["recal_rps"]["diff"])
    for name in sec:
        for k, v in sec[name]["mean_regret"].items():
            assert (np.isnan(v) or v >= -1e-9), (name, k, v)       # a regret is the gap to the best judge on the same test half: never negative
    assert np.isclose(sum(sec["recal_rps"]["pick_share"]["rps"]), 1.0, atol=1e-6)
    # the primary draws are unchanged by the secondaries: same seed, same primary numbers (separate random stream)
    again = R.summarize(R.run_selector_bootstrap({L.PRIMARY_SET: ds}, sets=(L.PRIMARY_SET,), reps=6, splits=4, n=60, seed=77, workers=1))[L.PRIMARY_SET]
    assert again["diff"]["rps|spearman"]["mean"] == prim


def test_final_verdict_dominated_analysis_rule():
    assert L.final_verdict("REFUTED", "DOMINATED") == ("INCONCLUSIVE", "REFUTED-but-dominated")
    assert L.final_verdict("REFUTED", "NON-DOMINANT") == ("REFUTED", None)
    assert L.final_verdict("REFUTED", None) == ("REFUTED", None)
    assert L.final_verdict("CONFIRMED", "DOMINATED") == ("CONFIRMED", None)       # never alters a CONFIRMED
    assert L.final_verdict("INCONCLUSIVE", "DOMINATED") == ("INCONCLUSIVE", None)


def _summ_for(m1, m2):
    d = {}
    for t in R.TARGETS:
        for c, m in zip(R.COMPARATORS, (m1, m2)):
            d[f"{t}|{c}"] = dict(mean=m, lo=m - 1, hi=m + 1, p_up=0.001, p_dn=0.5, p_two_sided=0.002, unit="x")
    return {L.PRIMARY_SET: dict(diff=d)}


def test_decide_applies_the_dominated_rule_only_to_refuted():
    ref = R.decide(_summ_for(-2.0, -2.0), True, True, full_gate_status="DOMINATED")
    assert ref["verdict"] == "INCONCLUSIVE" and ref["verdict_before_dominance_rule"] == "REFUTED" and ref["descriptive_label"] == "REFUTED-but-dominated"
    ref2 = R.decide(_summ_for(-2.0, -2.0), True, True, full_gate_status="NON-DOMINANT")
    assert ref2["verdict"] == "REFUTED" and ref2["descriptive_label"] is None
    conf = R.decide(_summ_for(2.5, 2.5), True, True, full_gate_status="DOMINATED")
    assert conf["verdict"] == "CONFIRMED" and conf["descriptive_label"] is None
    assert R.decide(_summ_for(2.5, 2.5), True, True)["verdict"] == "CONFIRMED"
