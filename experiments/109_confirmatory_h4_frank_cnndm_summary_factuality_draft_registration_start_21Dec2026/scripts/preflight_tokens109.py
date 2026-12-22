#!/usr/bin/env python3
"""Exp 109 tokenizer-only preflight over judge-visible inputs ONLY (zero human votes read, zero weights loaded).

Usage: python3 scripts/preflight_tokens109.py <items_inputs_pilot.jsonl.gz> <items_inputs_analysis.jsonl.gz> <pilot/model_pins.json> <pilot/token_stats.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp109_hf_judge as HF
import exp109_lib as L
import exp109_pilot_lib as PL


def main() -> int:
    pilot_inp, analysis_inp, pins, out = sys.argv[1:5]
    inputs = PL.read_jsonl_gz(pilot_inp) + PL.read_jsonl_gz(analysis_inp)
    for it in inputs:
        PL.assert_judge_input_clean(it)
    by = {s: [i for i in inputs if i["set"] == s] for s in L.SETS}
    reports = []
    for j in json.loads(Path(pins).read_text(encoding="utf-8"))["judges"]:
        r = HF.tokenizer_preflight(j["model_id"], j["revision"], by)
        reports.append(r)
        print(
            j["model_id"],
            "passes" if r["passes"] else "FAILS",
            {s: (d["max_tokens"], round(d["mean_tokens"])) for s, d in r["sets"].items()},
            flush=True,
        )
    Path(out).write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
    return 0 if all(r["passes"] for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
