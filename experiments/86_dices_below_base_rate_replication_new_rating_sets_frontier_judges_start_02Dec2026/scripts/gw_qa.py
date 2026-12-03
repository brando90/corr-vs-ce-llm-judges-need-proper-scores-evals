#!/usr/bin/env python3
"""Mega-QA via the Stanford gateway (API route) for reviewers whose subscription CLI is rate-limited. Logs spend to the Exp 86 ledger
with a qa_ prefix. Usage: python gw_qa.py MODEL RATE_IN RATE_OUT OUT_MD FILE1 [FILE2 ...]  (files are concatenated as the prompt)."""
import json, sys, time, urllib.request
from pathlib import Path
model, rin, rout, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
prompt = "\n\n".join(f"===== {f} =====\n" + Path(f).read_text() for f in sys.argv[5:])
key = (Path.home() / "keys" / "stanford_stair_bm_gateway_key.txt").read_text().strip()
body = json.dumps({"model": model, "temperature": 0, "max_tokens": 8000, "messages": [{"role": "user", "content": prompt}]}).encode()
req = urllib.request.Request("https://aiapi-prod.stanford.edu/v1/chat/completions", data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
d = json.load(urllib.request.urlopen(req, timeout=900))
u = d.get("usage") or {}; usd = u.get("prompt_tokens", 0) / 1e6 * rin + u.get("completion_tokens", 0) / 1e6 * rout
Path(out).write_text(d["choices"][0]["message"].get("content") or "")
led = Path(__file__).resolve().parent.parent / "api" / "spend_ledger.jsonl"
with led.open("a") as f:
    f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "judge": "qa_" + model, "id": Path(out).name, "prompt_tokens": u.get("prompt_tokens", 0), "completion_tokens": u.get("completion_tokens", 0), "usd_est": usd, "cum_usd_est": None}) + "\n")
print(model, "usd", round(usd, 4))
