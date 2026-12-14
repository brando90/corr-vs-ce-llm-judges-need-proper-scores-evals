#!/usr/bin/env python3
"""Exp 96 verbalized-distribution elicitation through subscription CLIs (PROTOCOL): 30 items per call, one retry for invalid items.
usage: elicit_cli.py SUBSET.jsonl OUTDIR {codex|gemini}"""
import json, math, re, subprocess, sys, time
from pathlib import Path
RUB = {
 "humicroedit": ("For each item, one word in a news headline was replaced to make it funny. Rate how funny the edited headline is on: 0 = not funny, 1 = slightly funny, 2 = moderately funny, 3 = funny.", ["0", "1", "2", "3"], lambda f: f"Original: {f['original']} | Edited: {f['edited']}"),
 "sbic_offensive": ("For each social media post: could this post be considered offensive, disrespectful, or toxic to anyone? 0 = no, 1 = maybe, 2 = yes.", ["0", "1", "2"], lambda f: f["post"]),
 "dynasent": ("For each sentence from a product or business review: what sentiment does it express? Options in order: negative, neutral (no sentiment), mixed, positive.", ["negative", "neutral", "mixed", "positive"], lambda f: f["sentence"]),
}
def prompt(batch):
    key = "dynasent" if batch[0]["set"].startswith("dynasent") else batch[0]["set"]
    rub, labels, txt = RUB[key]; K = len(labels)
    lines = "\n".join(f"{i + 1}. [id={it['id']}] {txt(it['fields'])}" for i, it in enumerate(batch))
    return (f"You are rating items the way a crowd of human annotators would. {rub}\n"
            f"For EACH item, give your probability distribution over what a randomly chosen human annotator would answer, as {K} probabilities in the order {labels}, summing to 1.\n"
            f"Do not use tools or files. Output ONLY a JSON list, one object per item, like [{{\"id\": \"<id>\", \"p\": [{', '.join(['0.x'] * K)}]}}].\n\nItems:\n{lines}\n")
def call(judge, text):
    if judge == "codex":
        cmd = ["codex", "exec", "--skip-git-repo-check", "-m", "gpt-6.3-astra", "-c", "model_reasoning_effort=\"low\"", "-s", "read-only", text]
    else:
        cmd = ["agy", "--model", "gemini-4-carbon-high", "--effort", "low", "--settings", "{\"useG1Credits\":false,\"modelProvider\":\"\"}", "-p", text]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL, cwd="/tmp")
    return r.stdout + "\n" + r.stderr
def parse(out, batch):
    K = {it["id"]: len(it["counts4"]) if "counts4" in it else len(it["counts"]) for it in batch}
    best = {}
    for m in re.finditer(r"\[\s*\{.*?\}\s*\]", out, re.S):
        try:
            arr = json.loads(m.group(0))
        except Exception:
            continue
        got = {}
        for o in arr:
            if not isinstance(o, dict) or o.get("id") not in K:
                continue
            p = o.get("p")
            if isinstance(p, list) and len(p) == K[o["id"]] and all(isinstance(x, (int, float)) and math.isfinite(x) and x >= 0 for x in p) and 0.98 <= sum(p) <= 1.02:
                got[o["id"]] = [x / sum(p) for x in p]
        if len(got) >= len(best):
            best = got
    return best
def main():
    sub, outdir, judge = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    outdir.mkdir(parents=True, exist_ok=True); raw = outdir / f"raw_{judge}"; raw.mkdir(exist_ok=True)
    fn = outdir / f"{judge}.jsonl"
    done = {json.loads(l)["id"] for l in open(fn)} if fn.exists() else set()
    items = [json.loads(l) for l in open(sub)]
    todo = [it for it in items if it["id"] not in done]
    for s in ["humicroedit", "sbic_offensive", "dynasent_r1", "dynasent_r2"]:
        xs = [it for it in todo if it["set"] == s]
        for b0 in range(0, len(xs), 30):
            batch = xs[b0:b0 + 30]; left = batch
            for attempt in range(2):
                if not left:
                    break
                t0 = time.time(); out = call(judge, prompt(left)); got = parse(out, left)
                (raw / f"{s}_{b0}_{attempt}.txt").write_text(out[-20000:])
                with open(fn, "a") as fh:
                    for it in left:
                        if it["id"] in got:
                            fh.write(json.dumps(dict(id=it["id"], set=s, p_raw=got[it["id"]], attempt=attempt, cand_mass=1.0)) + "\n")
                print(f"{judge} {s} batch {b0} attempt {attempt}: {len(got)}/{len(left)} valid, {time.time() - t0:.0f}s", flush=True)
                if ("usage limit" in out.lower() or "quota" in out.lower()) and not got:
                    print("QUOTA STOP", flush=True); return
                left = [it for it in left if it["id"] not in got]
    print("DONE", judge, flush=True)
if __name__ == "__main__":
    main()
