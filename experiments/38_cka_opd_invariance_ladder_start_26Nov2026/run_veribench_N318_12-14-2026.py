"""Post-hoc re-run of the Exp 38 VeriBench invariance ladder on a later rating snapshot (added 12-14-2026).

Not preregistered. Same head, split (seed 0, by item_id), temperature grid, transforms and bootstrap
(B=1000, seed 20261126) as run_real.py; only the human ratings differ. Frozen files (results.json,
tables/) are never touched; output goes to results_12-14-2026/.

    TTJ_ROOT=<trustworthy-theorem-judges checkout with 2c6e19ba, 460466dd> \\
    VERIBENCH_ROOT_EXP09=<pinned 460466dd experiments/09_... tree with rating_task_packet and ratings> \\
    python3 run_veribench_N318_12-14-2026.py --source snapshot
    python3 run_veribench_N318_12-14-2026.py --source folder --tag frozen_reproduction   # reads VERIBENCH_ROOT_EXP09/ratings
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["snapshot", "folder"], required=True)
    ap.add_argument("--snapshot", default="12-14-2026")
    ap.add_argument("--tag", default=None)
    args = ap.parse_args()
    if args.source == "snapshot":
        os.environ["VERIBENCH_NATIVE_RATINGS_SNAPSHOT"] = args.snapshot
        tag = args.tag or f"N318_{args.snapshot}"
    else:
        os.environ.pop("VERIBENCH_NATIVE_RATINGS_SNAPSHOT", None)
        tag = args.tag or "folder"
    import run_real as rr

    t0 = time.time()
    data, note = rr.load_veribench()
    print(note, flush=True)
    block = rr.prepare(data)
    ident = block["transforms"]["identity"]
    print(f"test CE {ident['proper']['ce']['mean']:.4f} CKA {ident['linear_cka']:.4f}", flush=True)
    out = HERE / "results_12-14-2026"
    out.mkdir(exist_ok=True)
    payload = {
        "label": "post-hoc re-run on a later snapshot, not preregistered",
        "tag": tag,
        "veribench_note": note,
        "dataset": {"veribench_fsc_exp09": block},
        "seconds": time.time() - t0,
    }
    path = out / f"results_veribench_{tag}.json"
    path.write_text(json.dumps(payload, indent=2, default=rr._json_default))
    print(f"wrote {path} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
