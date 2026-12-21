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
This file never creates that note. Every real forecast also re-checks the registration hashes (require_frozen_registration).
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


def registration_problems():
    """Python twin of the launcher's check: every registered hash must match the files in this checkout. Returns a list of problems (empty = frozen)."""
    reg = load_registration(); bad = []
    if reg.get("prompt_template_sha256") != PL.prompt_template_hash():
        bad.append("prompt template hash")
    for key, path in (("pins_sha256", PINS), ("protocol_sha256", EXP / "PROTOCOL.md"), ("task_manifest_sha256", EXP / "manifest" / "task_manifest.jsonl.gz")):
        if reg.get(key) != PL.sha256_file(path):
            bad.append(key)
    for fn, h in reg.get("code_sha256", {}).items():
        if PL.sha256_file(HERE / fn) != h:
            bad.append(f"code {fn}")
    for fn in REGISTERED_CODE:
        if fn not in reg.get("code_sha256", {}):
            bad.append(f"code {fn} not registered")
    return bad


def require_frozen_registration(registration_commit):
    if not re.fullmatch(r"[0-9a-f]{40}", registration_commit or ""):
        raise GoRefused("--registration-commit must be the full 40-character commit hash of the frozen registration")
    bad = registration_problems()
    if bad:
        raise GoRefused("this checkout differs from the registration: " + ", ".join(bad))
    return load_registration()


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
    require_go(registration_commit=a.registration_commit); require_frozen_registration(a.registration_commit)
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
    if not a.judge.startswith("fake:"):
        require_go(registration_commit=a.registration_commit); require_frozen_registration(a.registration_commit)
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
    done = {json.loads(l)["id"] for l in fn.open()} if fn.exists() else set()
    t0 = time.time(); status = dict(judge=a.judge, revision=revision, host=hw, registration_commit=a.registration_commit, started=time.strftime("%Y-%m-%d %H:%M:%S"),
                                    prompt_template_sha256=PL.prompt_template_hash(), resumed_from=len(done), per_set={}, stopped=None)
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
    if a.mode == "real-pilot":      # the registered analysis: refuse anything but the registered inputs, judges and checkout
        require_frozen_registration(a.registration_commit)
        require_registered_input(a.inputs, "pilot_inputs_sha256"); require_registered_input(a.human, "pilot_human_counts_sha256")
        if names != [j["model_id"] for j in load_pins()["judges"]]:
            raise GoRefused("a real-pilot analysis needs all seven pinned judges in the pinned order")
    meta = dict(registration_commit=a.registration_commit, inputs_sha256=PL.sha256_file(a.inputs), human_counts_sha256=PL.sha256_file(a.human),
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
    p.add_argument("--registration-commit", default=""); p.set_defaults(f=cmd_analyze)
    a = ap.parse_args(argv)
    try:
        a.f(a)
    except GoRefused as e:
        print("REFUSED:", e, file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
