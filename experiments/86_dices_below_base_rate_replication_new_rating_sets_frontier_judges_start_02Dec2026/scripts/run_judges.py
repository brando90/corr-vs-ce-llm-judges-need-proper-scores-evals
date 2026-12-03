#!/usr/bin/env python3
"""Experiment 86: verbalized forecasts from the five Experiment 28 gateway judges on requests.jsonl (label-free).
Exp 28 elicitation: system+user prompt, temperature 0, max_tokens 2048, parser = {"probabilities":[...]} with K entries summing
to 1 within 0.01 (invalid -> uniform, counted). Resumable by id; every call logged in api/spend_ledger.jsonl at configured list
rates; hard stop at budget_usd. Key read from E86_API_KEY_FILE (default ~/keys/stanford_stair_bm_gateway_key.txt), never printed.
Usage: python run_judges.py --config ../api/api_panel.json [--judges a b] [--limit-per-set N] [--workers 4] [--dry-run] [--list-models]
"""
import argparse, json, math, os, re, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

EXP = Path(__file__).resolve().parent.parent
LOCK = Lock()


def parse_verbalized(text, k):
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        p = [float(x) for x in json.loads(m.group(0))["probabilities"]]
        if len(p) != k or not all(math.isfinite(x) and 0 <= x <= 1 for x in p) or abs(sum(p) - 1) > 0.01:
            raise ValueError
        s = sum(p); return [x / s for x in p], "valid"
    except Exception:
        return [1.0 / k] * k, "invalid_uniform"


def call(base, key, model, msgs, max_tokens, timeout=300, tries=4):
    body = json.dumps({"model": model, "temperature": 0, "max_tokens": max_tokens, "messages": msgs}).encode()
    for t in range(tries):
        try:
            req = urllib.request.Request(base, data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and t < tries - 1:
                time.sleep(10 * (t + 1)); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if t < tries - 1: time.sleep(10 * (t + 1)); continue
            raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True); ap.add_argument("--judges", nargs="*"); ap.add_argument("--limit-per-set", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--list-models", action="store_true")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config).read_text()); root = Path(a.config).resolve().parent
    (root / "forecasts").mkdir(exist_ok=True); (root / "receipts").mkdir(exist_ok=True)
    base = os.environ.get("E86_API_BASE", cfg["endpoint"])
    keyf = Path(os.environ.get("E86_API_KEY_FILE", str(Path.home() / "keys" / "stanford_stair_bm_gateway_key.txt")))
    reqs = [json.loads(l) for l in (EXP / "requests.jsonl").read_text().splitlines() if l.strip()]
    if a.limit_per_set:
        seen = {}; keep = []
        for r in reqs:
            seen[r["set"]] = seen.get(r["set"], 0) + 1
            if seen[r["set"]] <= a.limit_per_set: keep.append(r)
        reqs = keep
    ledger = root / "spend_ledger.jsonl"
    total = sum(json.loads(l)["usd_est"] for l in ledger.read_text().splitlines() if l.strip()) if ledger.exists() else 0.0
    judges = [j for j in cfg["judges"] if not a.judges or j["name"] in a.judges]
    if a.dry_run:
        tin, tout = cfg["dry_run_tokens_per_call"]
        est = sum(len(reqs) * (tin / 1e6 * j["usd_per_million_in_out"][0] + tout / 1e6 * j["usd_per_million_in_out"][1]) for j in judges)
        print(json.dumps({"requests": len(reqs), "judges": len(judges), "estimated_usd": round(est, 2), "ledger_so_far": round(total, 2)})); return
    key = keyf.read_text().strip()
    if a.list_models:
        req = urllib.request.Request(base.rsplit("/chat/completions", 1)[0] + "/models", headers={"Authorization": "Bearer " + key})
        with urllib.request.urlopen(req, timeout=60) as r:
            print("\n".join(sorted(m.get("id", "") for m in json.load(r).get("data", []))))
        return
    state = {"total": total}
    for j in judges:
        fpath = root / "forecasts" / f"{j['name']}.jsonl"; rpath = root / "receipts" / f"{j['name']}.jsonl"
        done = {json.loads(l)["id"] for l in fpath.read_text().splitlines() if l.strip()} if fpath.exists() else set()
        todo = [r for r in reqs if r["id"] not in done]
        print(f"{j['name']}: {len(done)} done, {len(todo)} to run; ledger ${state['total']:.2f} of ${cfg['budget_usd']}", flush=True)

        def work(r):
            if state["total"] >= cfg["budget_usd"]: return ("budget", r["id"])
            try:
                d = call(base, key, j["model"], [{"role": "system", "content": r["system"]}, {"role": "user", "content": r["user"]}], cfg["max_tokens"])
                txt = d["choices"][0]["message"].get("content") or ""
            except Exception as e:  # transport failure: not written, retried on a later invocation
                return ("transport", r["id"], repr(e)[:200])
            u = d.get("usage") or {}; pin, pout = u.get("prompt_tokens", 0) or 0, u.get("completion_tokens", 0) or 0
            rate = j["usd_per_million_in_out"]; usd = pin / 1e6 * rate[0] + pout / 1e6 * rate[1]
            p, status = parse_verbalized(txt, r["k"])
            with LOCK:
                state["total"] += usd
                with ledger.open("a") as f: f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "judge": j["name"], "id": r["id"], "prompt_tokens": pin, "completion_tokens": pout, "usd_est": usd, "cum_usd_est": state["total"]}) + "\n")
                with fpath.open("a") as f: f.write(json.dumps({"id": r["id"], "set": r["set"], "judge": j["name"], "p": p, "status": status, "text": txt[:300]}) + "\n")
                with rpath.open("a") as f: f.write(json.dumps({"id": r["id"], "response": d}) + "\n")
            return ("ok", r["id"])
        with ThreadPoolExecutor(a.workers) as ex:
            res = list(ex.map(work, todo))
        bad = [x for x in res if x[0] == "transport"]
        print(f"{j['name']}: wrote {sum(x[0] == 'ok' for x in res)}, transport failures {len(bad)} {bad[:2]}; ledger ${state['total']:.2f}", flush=True)
        if state["total"] >= cfg["budget_usd"]:
            print(f"BUDGET STOP at ${state['total']:.2f}", flush=True); return


if __name__ == "__main__":
    main()
