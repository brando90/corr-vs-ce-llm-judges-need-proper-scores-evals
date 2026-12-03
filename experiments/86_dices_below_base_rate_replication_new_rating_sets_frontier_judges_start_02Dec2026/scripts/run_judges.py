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


def _ok(p, k):
    p = [float(x) for x in p]
    if len(p) != k or not all(math.isfinite(x) and 0 <= x <= 1 for x in p) or abs(sum(p) - 1) > 0.01:
        raise ValueError
    s = sum(p); return [x / s for x in p]


def parse_verbalized(text, k):
    """Exp 28 parser (greedy {...}); Amendment 01 fallback: first JSON object with a valid "probabilities" via raw_decode."""
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        return _ok(json.loads(m.group(0))["probabilities"], k), "valid"
    except Exception:
        pass
    dec = json.JSONDecoder()
    for pos in [i for i, ch in enumerate(text or "") if ch == "{"]:
        try:
            obj, _ = dec.raw_decode(text[pos:])
            return _ok(obj["probabilities"], k), "valid_fallback_parse"
        except Exception:
            continue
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
    ap.add_argument("--max-tokens", type=int, default=0); ap.add_argument("--out-subdir", default="forecasts"); ap.add_argument("--only-ids-from", action="store_true", help="re-query only items whose primary forecast hit finish_reason=length")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config).read_text()); root = Path(a.config).resolve().parent
    (root / "forecasts").mkdir(exist_ok=True); (root / "receipts").mkdir(exist_ok=True)
    base = os.environ.get("E86_API_BASE", cfg["endpoint"])
    keyf = Path(os.environ.get("E86_API_KEY_FILE", str(Path.home() / "keys" / "stanford_stair_bm_gateway_key.txt")))
    import hashlib
    rq = EXP / "requests.jsonl"; man = json.loads((EXP / "manifest.json").read_text())
    assert hashlib.sha256(rq.read_bytes()).hexdigest() == man["requests_sha256"], "requests.jsonl does not match manifest.json"
    reqs = [json.loads(l) for l in rq.read_text().splitlines() if l.strip()]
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
    state = {"total": total, "reserved": 0.0}
    max_tokens = a.max_tokens or cfg["max_tokens"]
    fdir, rdir = root / a.out_subdir, root / ("receipts" if a.out_subdir == "forecasts" else "receipts_" + a.out_subdir)
    fdir.mkdir(exist_ok=True); rdir.mkdir(exist_ok=True)
    only = None
    if a.only_ids_from:  # secondary re-query: only the ids whose primary forecast was truncated
        only = True
    for j in judges:
        fpath = fdir / f"{j['name']}.jsonl"; rpath = rdir / f"{j['name']}.jsonl"
        done = {json.loads(l)["id"] for l in fpath.read_text().splitlines() if l.strip()} if fpath.exists() else set()
        todo = [r for r in reqs if r["id"] not in done]
        if only is not None:
            prim = {x["id"]: x for x in map(json.loads, (root / "forecasts" / f"{j['name']}.jsonl").read_text().splitlines()) if x}
            todo = [r for r in todo if r["id"] in prim and (prim[r["id"]]["status"] == "invalid_truncated_uniform" or prim[r["id"]].get("finish_reason") == "length")]
        print(f"{j['name']}: {len(done)} done, {len(todo)} to run; ledger ${state['total']:.2f} of ${cfg['budget_usd']}", flush=True)

        def work(r):
            if state["total"] >= cfg["budget_usd"]: return ("budget", r["id"])
            rate = j["usd_per_million_in_out"]
            reserve = (len(r["system"]) + len(r["user"])) / 3 / 1e6 * rate[0] + max_tokens / 1e6 * rate[1]  # conservative per-call reservation
            with LOCK:
                if state["total"] + state["reserved"] + reserve > cfg["budget_usd"]: return ("budget", r["id"])
                state["reserved"] += reserve
            try:
                d = call(base, key, j["model"], [{"role": "system", "content": r["system"]}, {"role": "user", "content": r["user"]}], max_tokens)
                ch = d["choices"][0]; txt = ch["message"].get("content") or ""; finish = ch.get("finish_reason")
            except urllib.error.HTTPError as e:
                if e.code == 400:  # non-retryable (e.g. content filter): recorded as a refusal -> uniform forecast, invalid
                    body = e.read().decode("utf-8", "replace")[:500]
                    d = {"error": body, "usage": {}}; txt = ""; finish = "http_400_refusal"
                else:
                    with LOCK: state["reserved"] -= reserve
                    return ("transport", r["id"], repr(e)[:200])
            except Exception as e:  # transport failure: not written, retried on a later invocation (cell stays INCOMPLETE)
                with LOCK: state["reserved"] -= reserve
                return ("transport", r["id"], repr(e)[:200])
            u = d.get("usage") or {}; pin, pout = u.get("prompt_tokens", 0) or 0, u.get("completion_tokens", 0) or 0
            usd = pin / 1e6 * rate[0] + pout / 1e6 * rate[1]
            if not u and finish != "http_400_refusal": usd = reserve  # unknown billing: keep the reservation as the charge
            p, status = parse_verbalized(txt, r["k"])
            if finish == "http_400_refusal": status = "refusal_uniform"
            elif status == "invalid_uniform" and finish == "length": status = "invalid_truncated_uniform"
            with LOCK:
                state["reserved"] -= reserve; state["total"] += usd
                with ledger.open("a") as f: f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "judge": j["name"], "id": r["id"], "prompt_tokens": pin, "completion_tokens": pout, "usd_est": usd, "cum_usd_est": state["total"]}) + "\n")
                with fpath.open("a") as f: f.write(json.dumps({"id": r["id"], "set": r["set"], "judge": j["name"], "p": p, "status": status, "finish_reason": finish, "max_tokens": max_tokens, "text": txt[:300]}) + "\n")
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
