"""Post-hoc re-run of the Exp 40 VeriBench native_main G/D-study, allocation and rebin blocks on a later snapshot.

Added 12-14-2026. Not preregistered. Same code path as run_all.main() for the one dataset
`veribench_fsc_native_main`: the frozen task-pure `exp27_split` (read from provenance/ttj_efdc8c3/, not
re-drawn), same hashed-feature head, same budgets, same k grid, same bootstrap (B=1000, seed 1). Only the
human ratings differ. Frozen files (results.json, tables/, REPORT.md) are never touched; output goes to
results_12-14-2026/. The other datasets, the synthetic K-sweep and the GPU bridge do not read these
ratings and are not re-run.

    TTJ_ROOT=<trustworthy-theorem-judges checkout with 2c6e19ba and 460466dd> \\
    python3 run_veribench_native_N318_12-14-2026.py --snapshot 12-14-2026
    python3 run_veribench_native_N318_12-14-2026.py --snapshot frozen    # 250-rating reproduction check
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
    ap.add_argument("--snapshot", required=True, help="12-14-2026, or 'frozen' for the 11-26-2026 250-rating sync")
    args = ap.parse_args()
    if args.snapshot == "frozen":
        os.environ.pop("VERIBENCH_NATIVE_RATINGS_SNAPSHOT", None)
        tag = "N250_frozen_reproduction"
    else:
        os.environ["VERIBENCH_NATIVE_RATINGS_SNAPSHOT"] = args.snapshot
        tag = f"N318_{args.snapshot}"
    import run_all as ra

    t0 = time.time()
    data = ra.load_veribench_fsc_native_main()
    print(data.notes, flush=True)
    split = ra.exp27_split(data)
    if split["missing_groups"] or split["mixed_tasks"] or split["train"].size < 4:
        raise SystemExit("exp27_split does not cover every task; refusing to fall back to a different split")
    train, val, test = split["train"], split["val"], split["test"]
    ra.assert_no_prompt_leakage(data.groups, data.rater_ids, train, val, test)
    g_train = ra.run_gstudy(data, train, "crossed_person")
    g_all = ra.run_gstudy(data, None, "crossed_person")
    features = ra.hash_features(data.texts)
    alloc = ra.allocation(data, features, train, val, test, g_train)
    block = {
        "split": split["source"],
        "n_items": data.n_items,
        "n_ratings": int(sum(r.size for r in data.ratings)),
        "n_train": int(len(train)), "n_val": int(len(val)), "n_test": int(len(test)),
        "facet": "crossed_person",
        "gstudy_train": {k: v for k, v in g_train.items() if k != "curve"} | {"curve": g_train.get("curve", [])[:8]},
        "gstudy_all": {k: v for k, v in g_all.items() if k != "curve"} | {"curve": g_all.get("curve", [])[:8]},
        "allocation": alloc,
        "dollars": ra.dollar_hits(alloc),
    }
    rebin = ra.rebin_sweep([(data, train, val, test, features)])
    out = HERE / "results_12-14-2026"
    out.mkdir(exist_ok=True)
    payload = {
        "label": "post-hoc re-run on a later snapshot, not preregistered",
        "snapshot": args.snapshot,
        "bootstrap_B": ra.BOOT,
        "datasets": {"veribench_fsc_native_main": block},
        "rebin": rebin,
        "seconds": time.time() - t0,
    }
    path = out / f"results_veribench_native_main_{tag}.json"
    path.write_text(json.dumps(ra._jsonable(payload), indent=2))
    print(f"wrote {path} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
