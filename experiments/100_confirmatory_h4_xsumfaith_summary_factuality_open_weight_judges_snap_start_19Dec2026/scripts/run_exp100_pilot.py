#!/usr/bin/env python3
"""Exp 100 pilot runner (ranked probability score (RPS), cross-entropy (CE), total variation distance (TVD) first; Spearman, Pearson second).

Subcommands (all CPU except `forecast` with a real model and `preflight`):
  dry-run      whole pipeline on a 20-task synthetic stub with fake judges (no data, no model, no network). Safe anywhere.
  build-items  join the pinned raw releases to the frozen manifest, hash-check every text, write judge inputs (no human labels) and human counts separately.
  preflight    GPU host, after the go and a frozen registration commit: tokenizer-only checks per judge (label tokens, exact prompt lengths against the 16,384-token cap). No weights.
  forecast     one judge over the pilot inputs. A real model needs the go note, a pinned revision and a registration commit; a 'fake:' judge needs none.
  analyze      elicitation gate, metric panel, frozen dominance gate, decision, tables.
  status       prints whether the go note exists.

A real model run starts only on Brando's own go ('sure do them, make progress, go!', Dec 19 13:23): the note pilot/GO_100_RUN.txt must quote it and name the registration commit.
This file never creates that note. Every real forecast also re-checks the registration hashes and anchors them to git (verify_freeze: HEAD, the Freeze commit line, origin/main).
"""
from __future__ import annotations
import argparse, gzip, json, os, platform, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(HERE))
import exp100_lib as L
import exp100_pilot_lib as PL

GO_NOTE = EXP / "pilot" / "GO_100_RUN.txt"
PINS = EXP / "pilot" / "model_pins.json"
PILOT_DEADLINE_HOURS = 2.0   # the experiment's whole GPU cap (PROTOCOL section 5); the launcher passes the remaining cap explicitly
BATCH = {s: 4 for s in L.SETS}  # starting value (articles are long); OOM halving lowers it. Batch size does not change the forecasts beyond float noise.


class GoRefused(RuntimeError):
    pass


def require_go(path=None, registration_commit=None):
    p = Path(path or GO_NOTE)   # looked up at call time so a test can point GO_NOTE elsewhere
    if not p.exists():
        raise GoRefused(f"no go note at {p}: a real model run starts only on Brando's own go ('sure do them, make progress, go!', Dec 19 13:23)")
    t = p.read_text()
    if not re.search(r"sure do them, make progress, go!", t, re.I):
        raise GoRefused(f"{p} does not quote Brando's go ('sure do them, make progress, go!')")
    if registration_commit is not None:
        if not re.fullmatch(r"[0-9a-f]{40}", registration_commit or ""):
            raise GoRefused("a real run needs the full 40-character registration commit hash")
        if registration_commit not in t:
            raise GoRefused(f"{p} does not name the registration commit {registration_commit}")
    return t


REGISTRATION = EXP / "REGISTRATION.json"
REGISTERED_CODE = ("exp100_lib.py", "exp100_pilot_lib.py", "exp100_hf_judge.py", "run_exp100_pilot.py", "run_exp100.py", "build_manifest100.py", "preflight_tokens100.py")


def load_registration():
    return json.loads(REGISTRATION.read_text())


# Files whose sha256 sit in REGISTRATION.json besides the prompt, pins, protocol, manifest and the registered scripts (F2): key -> path relative to the experiment folder.
EXTRA_HASHED = dict(manifest_summary_sha256="manifest/manifest_summary.json", token_stats_sha256="pilot/token_stats.json",
                    write_registration_json_sha256="scripts/write_registration_json.py", launcher_sha256="pilot/launch100.sh", tests_sha256="tests/test_exp100.py",
                    power_planning_py_sha256="stage1_sample_size_plan/power_planning.py", power_planning_json_sha256="stage1_sample_size_plan/power_planning.json")


def registration_problems():
    """Python twin of the launcher's check: every registered hash must match the files in this checkout. Returns a list of problems (empty = every file equals the
    REGISTRATION.json of this checkout). NOTE: this alone is self-referential (an edited checkout with a regenerated JSON passes); verify_freeze anchors it to git."""
    reg = load_registration(); bad = []
    if reg.get("prompt_template_sha256") != PL.prompt_template_hash():
        bad.append("prompt template hash")
    for key, path in (("pins_sha256", PINS), ("protocol_sha256", EXP / "PROTOCOL.md"), ("task_manifest_sha256", EXP / "manifest" / "task_manifest.jsonl.gz")):
        if reg.get(key) != PL.sha256_file(path):
            bad.append(key)
    for key, rel in EXTRA_HASHED.items():
        if key not in reg:
            bad.append(f"{key} not registered")
        elif PL.sha256_file(EXP / rel) != reg[key]:
            bad.append(key)
    for fn, h in reg.get("code_sha256", {}).items():
        if PL.sha256_file(HERE / fn) != h:
            bad.append(f"code {fn}")
    for fn in REGISTERED_CODE:
        if fn not in reg.get("code_sha256", {}):
            bad.append(f"code {fn} not registered")
    return bad


# ---------------------------------------------------------------- anchoring the freeze check to git (F1)
FREEZE_LINE = re.compile(r"^Freeze commit:\s*`?([0-9a-f]{40})`?\s*$")


def freeze_commit_named(md_text):
    """The 40-hex commit named by the LAST line of a REGISTRATION.md text that starts with 'Freeze commit:', or None (PENDING, absent or malformed)."""
    lines = [l.strip() for l in (md_text or "").splitlines() if l.startswith("Freeze commit:")]
    m = FREEZE_LINE.match(lines[-1]) if lines else None
    return m.group(1) if m else None


def git_probe(registration_commit, repo=None, rel=None):
    """Facts about the git checkout, gathered with plain `git` calls (no network). Tests inject a function with the same signature and result keys instead."""
    root = Path(repo) if repo else repo_root()
    if root is None:
        return dict(is_git=False)
    rel = rel or EXP.resolve().relative_to(Path(root).resolve()).as_posix()

    def run(*args):
        try:
            r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=60)
            return r.returncode, r.stdout
        except (OSError, subprocess.SubprocessError):
            return 127, b""
    rc, out = run("rev-parse", "HEAD")
    if rc != 0:
        return dict(is_git=False)
    res = dict(is_git=True, head=out.decode().strip())
    rc, out = run("show", f"{registration_commit}:{rel}/REGISTRATION.json")
    res["json_at_commit"] = out if rc == 0 else None
    res["has_origin_main"] = run("rev-parse", "--verify", "-q", "origin/main")[0] == 0
    if res["has_origin_main"]:
        rc, out = run("show", f"origin/main:{rel}/REGISTRATION.md")
        res["md_at_origin_main"] = out.decode() if rc == 0 else None
        rc, _ = run("merge-base", "--is-ancestor", registration_commit, "origin/main")
        res["commit_is_ancestor_of_origin_main"] = (rc == 0) if rc in (0, 1) else None
    rc, _ = run("merge-base", "--is-ancestor", registration_commit, "HEAD")
    res["commit_is_ancestor_of_head"] = (rc == 0) if rc in (0, 1) else None
    return res


def check_freeze_anchor(registration_commit, probe_result, local_json_bytes, local_md_text):
    """Pure check (no git, no I/O). Returns (problems, anchor_record). The registration is anchored to git when ALL of these hold:
    (1) the commit named by the `Freeze commit:` line of REGISTRATION.md (origin/main's copy when origin/main exists, else this checkout's copy) is the commit given;
    (2) the REGISTRATION.json in this checkout is byte-equal to `git show <commit>:REGISTRATION.json`;
    (3) HEAD is that commit, or that commit is an ancestor of HEAD;
    (4) when origin/main exists, the commit is an ancestor of origin/main.
    Together with registration_problems() (every registered file equals the JSON) this stops an edited checkout with a regenerated JSON from passing as registered."""
    p, bad = probe_result, []
    anchor = dict(registration_commit=registration_commit, head=p.get("head"))
    if not p.get("is_git"):
        return ["not a git checkout: the freeze cannot be anchored (give a clone of the repository)"], anchor
    has_origin = bool(p.get("has_origin_main"))
    anchor["origin_main_checked"] = has_origin
    if has_origin:
        if p.get("md_at_origin_main") is None:
            bad.append("origin/main has no REGISTRATION.md for this experiment")
        named = freeze_commit_named(p.get("md_at_origin_main"))
        anchor["freeze_commit_named_by"] = "origin/main:REGISTRATION.md"
    else:
        named = freeze_commit_named(local_md_text)
        anchor["freeze_commit_named_by"] = "checkout REGISTRATION.md (no origin/main available)"
    anchor["freeze_commit_named"] = named
    if named is None:
        bad.append("REGISTRATION.md does not name a 40-character freeze commit (last line still PENDING?)")
    elif named != registration_commit:
        bad.append(f"REGISTRATION.md names freeze commit {named}, not {registration_commit}")
    anchor["json_byte_equal_at_commit"] = (p.get("json_at_commit") is not None and p["json_at_commit"] == local_json_bytes)
    if not anchor["json_byte_equal_at_commit"]:
        bad.append("REGISTRATION.json in this checkout is not byte-equal to the one at the registration commit")
    anchor["head_equals_commit"] = (p.get("head") == registration_commit)
    if not anchor["head_equals_commit"] and not p.get("commit_is_ancestor_of_head"):
        bad.append("HEAD is not the registration commit and the commit is not an ancestor of HEAD")
    if has_origin:
        anchor["commit_ancestor_of_origin_main"] = p.get("commit_is_ancestor_of_origin_main")
        if not p.get("commit_is_ancestor_of_origin_main"):
            bad.append("the registration commit is not an ancestor of origin/main (freeze means pushed to main)")
    return bad, anchor


def verify_freeze(registration_commit, probe=None):
    """Raises GoRefused unless the checkout is the registered one (file hashes AND the git anchor). Returns the anchor record, which callers write into their results."""
    if not re.fullmatch(r"[0-9a-f]{40}", registration_commit or ""):
        raise GoRefused("--registration-commit must be the full 40-character commit hash of the frozen registration")
    bad = registration_problems()
    if bad:
        raise GoRefused("this checkout differs from the registration: " + ", ".join(bad))
    md = EXP / "REGISTRATION.md"
    problems, anchor = check_freeze_anchor(registration_commit, (probe or git_probe)(registration_commit), REGISTRATION.read_bytes(),
                                           md.read_text() if md.exists() else "")
    if problems:
        raise GoRefused("freeze anchor: " + "; ".join(problems))
    return anchor


def require_frozen_registration(registration_commit, probe=None):
    verify_freeze(registration_commit, probe)
    return load_registration()


def head_record():
    """Best-effort git HEAD for results of non-registered (exploratory, selftest) runs; never raises."""
    try:
        p = git_probe("0" * 40)
        return dict(head=p.get("head"), is_git=bool(p.get("is_git")))
    except Exception:
        return dict(head=None, is_git=False)


def verify_forecast_dir(directory, judge_names, registration_commit, stage, sums_path=None):
    """Real analyses read forecasts only from a directory that equals the launcher's OUT_SHA256SUMS_<stage>.txt (every *.jsonl and forecast_status_*.json listed, hashes
    equal, nothing extra) and whose per-judge status files carry the pinned revision, the registration commit and no stop reason (S8b). Raises GoRefused."""
    d = Path(directory)
    sums = Path(sums_path) if sums_path else d.parent / f"OUT_SHA256SUMS_{stage}.txt"
    if not sums.is_file():
        raise GoRefused(f"no forecast checksum file at {sums} (the launcher writes OUT_SHA256SUMS_{stage}.txt next to the forecast directory; pass --forecast-sums)")
    listed = {}
    for line in sums.read_text().splitlines():
        if line.strip():
            h, _, fn = line.partition("  ")
            listed[fn.strip().lstrip("*")] = h.strip()
    actual = {q.name for q in d.iterdir() if q.is_file() and (q.suffix == ".jsonl" or (q.name.startswith("forecast_status_") and q.suffix == ".json"))}
    bad = [f"listed but missing: {f}" for f in sorted(set(listed) - actual)] + [f"not in the checksum file: {f}" for f in sorted(actual - set(listed))]
    bad += [f"hash differs: {f}" for f in sorted(actual & set(listed)) if PL.sha256_file(d / f) != listed[f]]
    pins = {j["model_id"]: j["revision"] for j in load_pins()["judges"]}
    for j in judge_names:
        st = d / ("forecast_status_" + j.replace("/", "__").replace(":", "_") + ".json")
        if not st.is_file():
            bad.append(f"no status file for {j}"); continue
        s = json.loads(st.read_text())
        if s.get("judge") != j or s.get("revision") != pins.get(j):
            bad.append(f"{j}: status judge/revision is not the pinned one")
        if s.get("registration_commit") != registration_commit:
            bad.append(f"{j}: status registration_commit is {s.get('registration_commit')}, not {registration_commit}")
        if s.get("stopped"):
            bad.append(f"{j}: forecast stopped ({s['stopped']})")
    if bad:
        raise GoRefused("forecast directory does not verify: " + "; ".join(bad))
    return dict(sums_file=str(sums), n_files=len(actual))


def require_registered_full_manifest(path):
    reg = load_registration(); h = PL.sha256_file(path)
    if reg["full_manifest_sha256"] != h:
        raise GoRefused(f"{path} (sha256 {h}) is not the registered full manifest ({reg['full_manifest_sha256']})")
    return h


def require_registered_input(path, key):
    """key in REGISTRATION.json 'items': the input or human-count file must be byte-identical to the registered one."""
    reg = load_registration(); h = PL.sha256_file(path)
    if reg["items"][key] != h:
        raise GoRefused(f"{path} (sha256 {h}) is not the registered {key} ({reg['items'][key]})")
    return h


def repo_root():
    for a in [HERE, *HERE.parents]:
        if (a / ".git").exists():
            return a
    return None


def in_git_worktree(path):
    """True if path lies inside the repository that holds this code (raw text must stay outside it)."""
    root = repo_root()
    return root is not None and Path(path).resolve().is_relative_to(root)


def load_pins(path=PINS):
    return json.loads(Path(path).read_text())


def cmd_status(a):
    print(json.dumps(dict(go_note=str(GO_NOTE), exists=GO_NOTE.exists(), pins=str(PINS), pins_frozen=load_pins().get("frozen")), indent=1))


def cmd_dry_run(a):
    tps = tuple(int(x) for x in a.tasks_per_set.split(","))
    t0 = time.time()
    res = PL.run_dry(a.out, scenario=a.scenario, tasks_per_set=tps, seed=a.seed, gate_draws=a.gate_draws, ci_draws=a.ci_draws)
    print(json.dumps(dict(mode=res["mode"], scenario=a.scenario, decision=res["decision"]["status"], elicitation_gate=res["elicitation_gate"]["passes"],
                          label_copy_control=res["label_copy_control"], gates={s: d["dominance_gate"]["status"] for s, d in res.get("sets", {}).items()},
                          metric_check_max_abs_error={s: d.get("independent_metric_check_max_abs_error") for s, d in res.get("sets", {}).items()},
                          seconds=round(time.time() - t0, 1), out=str(a.out)), indent=1))
    print("DRY-RUN OK: schema validated, metric code agrees with the independent recomputation, label-copy control passed")


def cmd_build_items(a):
    if in_git_worktree(a.out):
        sys.exit(f"refusing to write raw text inside a git work tree: {a.out}")
    require_registered_full_manifest(a.full_manifest)
    inputs, human, rep = PL.build_items(a.full_manifest, split="pilot")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    PL.write_jsonl_gz(out / "items_inputs_pilot.jsonl.gz", inputs)
    PL.write_jsonl_gz(out / "human_counts_pilot.jsonl.gz", [dict(id=k, counts=v) for k, v in sorted(human.items())])
    rep["inputs_sha256"] = PL.sha256_file(out / "items_inputs_pilot.jsonl.gz")
    rep["prompt_template_sha256"] = PL.prompt_template_hash()
    (out / "items_report.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps(rep, indent=1))


def _by_set(inputs):
    return {s: sorted([i for i in inputs if i["set"] == s], key=lambda i: i["id"]) for s in L.SETS}


def cmd_preflight(a):
    require_go(registration_commit=a.registration_commit); verify_freeze(a.registration_commit)
    import exp100_hf_judge as HF
    inputs = PL.read_jsonl_gz(a.inputs)
    pins = load_pins()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    reports = []
    for j in pins["judges"]:
        reports.append(HF.tokenizer_preflight(j["model_id"], j["revision"], _by_set(inputs)))
        print(j["model_id"], "passes" if reports[-1]["passes"] else "FAILS", flush=True)
    (out / "preflight_tokenizers.json").write_text(json.dumps(reports, indent=1) + "\n")
    sys.exit(0 if all(r["passes"] for r in reports) else 2)


def cmd_forecast(a):
    anchor = None
    if not a.judge.startswith("fake:"):
        require_go(registration_commit=a.registration_commit); anchor = verify_freeze(a.registration_commit)
        require_registered_input(a.inputs, "pilot_inputs_sha256")
    inputs = PL.read_jsonl_gz(a.inputs)
    if any(i["split"] != "pilot" for i in inputs):
        sys.exit("the pilot package scores pilot-split inputs only")
    for i in inputs:
        PL.assert_judge_input_clean(i)
    out = Path(a.out)
    if a.limit:
        keep = []
        for s in L.SETS:
            keep += sorted([i for i in inputs if i["set"] == s], key=lambda i: i["id"])[: max(1, a.limit // len(L.SETS))]
        inputs = keep
        out = out / "preflight"          # a limited slice never mixes with the real forecasts
    out.mkdir(parents=True, exist_ok=True)
    if a.judge.startswith("fake:"):
        backend = PL.FakeBackend(a.judge.split(":", 1)[1])
        revision, hw = "fake", "cpu"
    else:
        pins = {j["model_id"]: j for j in load_pins()["judges"]}
        if a.judge not in pins or not pins[a.judge].get("revision"):
            sys.exit(f"no pinned revision for {a.judge}")
        import exp100_hf_judge as HF
        backend = HF.HFBackend(a.judge, pins[a.judge]["revision"], device_map=a.device_map)
        revision = pins[a.judge]["revision"]
        hw = f"{platform.node()} {a.device_map}"
    fn = out / (a.judge.replace("/", "__").replace(":", "_") + ".jsonl")
    dropped = PL.recover_partial_tail(fn)    # registered resume rule: drop (and log) a truncated trailing line left by a hard kill
    if dropped:
        print(f"RESUME: dropped {dropped} bytes of a truncated trailing line from {fn}", flush=True)
    done = {json.loads(l)["id"] for l in fn.open()} if fn.exists() else set()
    t0 = time.time(); status = dict(judge=a.judge, revision=revision, host=hw, registration_commit=a.registration_commit, started=time.strftime("%Y-%m-%d %H:%M:%S"),
                                    prompt_template_sha256=PL.prompt_template_hash(), resumed_from=len(done), dropped_partial_tail_bytes=dropped, per_set={}, stopped=None,
                                    git_head=(anchor or head_record())["head"], freeze_anchor=anchor, inputs_sha256=PL.sha256_file(a.inputs), lib_versions=PL.lib_versions(),
                                    python=platform.python_version())
    sink_fh = fn.open("a")
    def sink(recs):
        for r in recs:
            sink_fh.write(json.dumps(r) + "\n")
        sink_fh.flush()
    deadline = a.deadline_hours * 3600
    batches = {s: a.batch or BATCH[s] for s in L.SETS}
    for s in L.SETS:
        items = [i for i in inputs if i["set"] == s]
        remaining = deadline - (time.time() - t0)
        _, st = PL.forecast_items(backend, items, batch=batches[s], deadline_s=remaining, existing_ids=done,
                                  log=lambda m: print(m, flush=True), sink=sink)
        status["per_set"][s] = st
        if st["stopped"]:
            status["stopped"] = f"{st['stopped']} on {s}"; break
    sink_fh.close()
    status["elapsed_s"] = round(time.time() - t0, 1)
    try:
        import torch
        status["peak_gpu_mem_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    except Exception:
        pass
    (out / f"forecast_status_{a.judge.replace('/', '__').replace(':', '_')}.json").write_text(json.dumps(status, indent=1) + "\n")
    print(json.dumps(status, indent=1))
    sys.exit(0 if not status["stopped"] else 4)


def load_forecasts(directory, judge_names):
    recs = {}
    for j in judge_names:
        fn = Path(directory) / (j.replace("/", "__").replace(":", "_") + ".jsonl")
        recs[j] = [json.loads(l) for l in fn.open()] if fn.exists() else []
    return recs


def cmd_analyze(a):
    inputs = PL.read_jsonl_gz(a.inputs)
    human = {r["id"]: r["counts"] for r in PL.read_jsonl_gz(a.human)}
    names = a.judges.split(",") if a.judges else [j["model_id"] for j in load_pins()["judges"]]
    recs = load_forecasts(a.forecasts, names)
    anchor = None
    if a.mode == "real-pilot":      # the registered analysis: refuse anything but the registered inputs, judges, checkout (anchored to git) and verified forecasts
        anchor = verify_freeze(a.registration_commit)
        require_registered_input(a.inputs, "pilot_inputs_sha256"); require_registered_input(a.human, "pilot_human_counts_sha256")
        if names != [j["model_id"] for j in load_pins()["judges"]]:
            raise GoRefused("a real-pilot analysis needs all seven pinned judges in the pinned order")
        verify_forecast_dir(a.forecasts, names, a.registration_commit, "pilot", a.forecast_sums or None)
    meta = dict(registration_commit=a.registration_commit, git_head=(anchor or head_record())["head"], freeze_anchor=anchor, argv=sys.argv[1:],
                utc_time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), inputs_sha256=PL.sha256_file(a.inputs), human_counts_sha256=PL.sha256_file(a.human),
                code_sha256={f: PL.sha256_file(HERE / f) for f in ("exp100_lib.py", "exp100_pilot_lib.py", "run_exp100_pilot.py")},
                frozen_manifest_sha256=PL.sha256_file(EXP / "manifest" / "task_manifest.jsonl.gz"), python=platform.python_version())
    res = PL.analyze_pilot(inputs, human, recs, names, mode=a.mode, extra_meta=meta)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    PL.validate_results_schema(res)
    (out / "pilot_results.json").write_text(json.dumps(res, indent=2) + "\n")
    (out / "PILOT_TABLE.md").write_text(PL.results_table_md(res))
    print(json.dumps(res["decision"], indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("status"); p.set_defaults(f=cmd_status)
    p = sp.add_parser("dry-run"); p.add_argument("--out", required=True); p.add_argument("--scenario", default="mixed", choices=sorted(PL.SCENARIOS))
    p.add_argument("--tasks-per-set", default="20"); p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--gate-draws", type=int, default=L.GATE_DRAWS); p.add_argument("--ci-draws", type=int, default=PL.CI_DRAWS); p.set_defaults(f=cmd_dry_run)
    p = sp.add_parser("build-items"); p.add_argument("--full-manifest", required=True); p.add_argument("--out", required=True); p.set_defaults(f=cmd_build_items)
    p = sp.add_parser("preflight"); p.add_argument("--inputs", required=True); p.add_argument("--out", required=True); p.add_argument("--registration-commit", default=""); p.set_defaults(f=cmd_preflight)
    p = sp.add_parser("forecast"); p.add_argument("--inputs", required=True); p.add_argument("--out", required=True); p.add_argument("--judge", required=True)
    p.add_argument("--registration-commit", default=""); p.add_argument("--device-map", default="cuda:0"); p.add_argument("--limit", type=int, default=0)
    p.add_argument("--deadline-hours", type=float, default=PILOT_DEADLINE_HOURS)
    p.add_argument("--batch", type=int, default=0); p.set_defaults(f=cmd_forecast)
    p = sp.add_parser("analyze"); p.add_argument("--inputs", required=True); p.add_argument("--human", required=True); p.add_argument("--forecasts", required=True)
    p.add_argument("--out", required=True); p.add_argument("--judges", default=""); p.add_argument("--mode", default="real-pilot", choices=("real-pilot", "exploratory"))
    p.add_argument("--registration-commit", default=""); p.add_argument("--forecast-sums", default=""); p.set_defaults(f=cmd_analyze)
    a = ap.parse_args(argv)
    try:
        a.f(a)
    except GoRefused as e:
        print("REFUSED:", e, file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
