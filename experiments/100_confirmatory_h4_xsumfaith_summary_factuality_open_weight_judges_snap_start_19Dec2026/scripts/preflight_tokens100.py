"""Exp 100 tokenizer-only preflight over ALL 1,858 inputs (pilot + analysis): label-token candidates and exact prompt lengths per judge; no weights, no votes read.
Usage: python scripts/preflight_tokens100.py <full_manifest> <pins.json> <out.json>"""
import sys, json
sys.path.insert(0, "scripts")
import exp100_lib as L, exp100_pilot_lib as PL, exp100_hf_judge as HF
full, pins, out = sys.argv[1:4]
inputs = []
for sp in ("pilot", "analysis"):
    i, _, rep = PL.build_items(full, split=sp); inputs += i
by = {s: [i for i in inputs if i["set"] == s] for s in L.SETS}
reports = []
for j in json.load(open(pins))["judges"]:
    r = HF.tokenizer_preflight(j["model_id"], j["revision"], by); reports.append(r)
    print(j["model_id"], "passes" if r["passes"] else "FAILS", {s: (d["max_tokens"], round(d["mean_tokens"])) for s, d in r["sets"].items()}, flush=True)
json.dump(reports, open(out, "w"), indent=1)
