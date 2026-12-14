#!/usr/bin/env python3
"""Exp 96 wrapper around the FROZEN Exp 94 analysis (run_exp94.py, Amendment 02 rule), unchanged except:
 --judges: judge pool (forecast files DIR/<judge with / -> __>.jsonl), --sets: sets analysed.
 FAMILY is restricted to the sets present, so the 'all families' clause means all families present (PROTOCOL Exp 96).
Remaining args go to run_exp94.main (--items --forecasts --workers --outdir)."""
import argparse, importlib.util, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
EXP96 = HERE.parent
SRC = next(EXP96.parent.glob("94_*/scripts/run_exp94.py"))
spec = importlib.util.spec_from_file_location("run_exp94", SRC)
m = importlib.util.module_from_spec(spec); sys.modules["run_exp94"] = m; spec.loader.exec_module(m)
ap = argparse.ArgumentParser(); ap.add_argument("--judges", required=True); ap.add_argument("--sets", required=True); ap.add_argument("--label", default="")
a, rest = ap.parse_known_args()
m.JUDGES = a.judges.split(","); m.SETS = a.sets.split(",")
m.FAMILY = {s: m.FAMILY[s] for s in m.SETS}
m.EXP = EXP96
sys.argv = [str(SRC)] + rest
m.main()
od = EXP96 / rest[rest.index("--outdir") + 1]
h = json.loads((od / "hypotheses.json").read_text())
h["exp96"] = dict(wrapper="scripts/run_exp96.py", frozen_analysis=str(SRC.relative_to(EXP96.parent)), judges=m.JUDGES, sets=m.SETS, label=a.label)
(od / "hypotheses.json").write_text(json.dumps(h, indent=2, default=float))
