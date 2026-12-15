"""Post-hoc re-run of the Exp 37 VeriBench FSC block on a later rating snapshot (added 12-14-2026).

Not preregistered. Same split (seed 37, by task), same hash features, same CCA / collapse / judge
code and bootstrap (B=1000, seed 37) as run_real.py; only the human ratings differ. Frozen files
(results.json, results.md, tables/) are never touched; output goes to results_12-14-2026/.

    TTJ_ROOT=<trustworthy-theorem-judges checkout with 2c6e19ba, 460466dd> \\
    python3 run_veribench_N318_12-14-2026.py --source snapshot            # 318 ratings, 100 items
    python3 run_veribench_N318_12-14-2026.py --source dir --dir <old Exp 09 ratings dir> --tag frozen_reproduction
    python3 run_veribench_N318_12-14-2026.py --source dir --dir <dir with native_main CSVs only> --tag native250_bridge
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
    ap.add_argument("--source", choices=["snapshot", "dir"], required=True)
    ap.add_argument("--snapshot", default="12-14-2026")
    ap.add_argument("--dir", default=None)
    ap.add_argument("--tag", default=None)
    args = ap.parse_args()
    if args.source == "snapshot":
        os.environ["VERIBENCH_NATIVE_RATINGS_SNAPSHOT"] = args.snapshot
        tag = args.tag or f"N318_{args.snapshot}"
    else:
        os.environ.pop("VERIBENCH_NATIVE_RATINGS_SNAPSHOT", None)
        os.environ["VERIBENCH_FSC_DIR"] = args.dir
        tag = args.tag or "dir"
    import numpy as np
    import run_real as rr

    t0 = time.time()
    vb, status = rr.load_veribench()
    print(status, flush=True)
    data = vb
    train, val, test = rr.data_io.split_by_group(data.groups, seed=rr.SEED)
    rr.data_io.assert_no_prompt_leakage(data.groups, data.rater_ids, train, val, test)
    block = {
        "summary": data.summary(),
        "n_train_items": int(train.size),
        "n_val_items": int(val.size),
        "n_test_items": int(test.size),
        "moment_test": rr.moment_block(data, test, rr.SEED),
        "collapse_half_full": rr.collapse_block(data, np.arange(data.n_items), rr.SEED, "half"),
        "collapse_loro_full": rr.collapse_block(data, np.arange(data.n_items), rr.SEED, "loro"),
        "collapse_half_test": rr.collapse_block(data, test, rr.SEED + 11, "half"),
        "collapse_loro_test": rr.collapse_block(data, test, rr.SEED + 11, "loro"),
    }
    print("fit", flush=True)
    block["judge"] = rr.clean(rr.fit_and_attack(data, train, test))
    out = HERE / "results_12-14-2026"
    out.mkdir(exist_ok=True)
    payload = {
        "label": "post-hoc re-run on a later snapshot, not preregistered",
        "tag": tag,
        "veribench_fsc": status,
        "dataset": rr.clean(block),
        "seconds": time.time() - t0,
    }
    path = out / f"results_veribench_{tag}.json"
    path.write_text(json.dumps(rr.clean(payload), indent=2) + "\n")
    print(f"wrote {path} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
