"""Experiment 88 sensitivity after QA (12-07-2026; post-hoc): rewrites the fold group of Exp 28 labels so ChaosNLI-MNLI items that share a premise
(ids differ only by the trailing label letter c/e/n) and alphaNLI items that share a story (ids differ only by the trailing -1/-2) land in one group.
Usage: python3 regroup88.py LABELS.json OUT.json ; then run run88.py with OUT.json. Result: results/sensitivity_premise_groups/."""
import json, re, sys
L = json.load(open(sys.argv[1]))
for i, v in L.items():
    if i.startswith("chaosnli_mnli/"):
        v["group"] = re.sub(r"[cen]$", "", v["group"])
    elif i.startswith("chaosnli_alphanli/"):
        v["group"] = re.sub(r"-\d$", "", v["group"])
json.dump(L, open(sys.argv[2], "w"))
