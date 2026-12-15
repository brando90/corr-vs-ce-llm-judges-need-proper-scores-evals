"""Post-hoc re-run of the Exp 36 VeriBench native_main objective-by-metric matrix on a later rating snapshot.

Added 12-14-2026. Not preregistered. Same split (seed 0, 0.6/0.2/0.2 by task_folder), same
features, same objectives, same bootstrap (B=1000, seed 1), same fixed shuffle seed as
run_all.py; only the set of human ratings differs. Frozen files (results.json, tables/) are
never touched; output goes to results_12-14-2026/.

    TTJ_ROOT=<checkout of brando90/trustworthy-theorem-judges with 2c6e19ba and 460466dd> \
    python3 run_veribench_native_N318_12-14-2026.py --snapshot 12-14-2026
    python3 run_veribench_native_N318_12-14-2026.py --snapshot frozen   # 250-rating reproduction check

The pooled R_v1 + native_main set is not re-run: veribench@d1c47355 (the pinned R_v1 commit) is not
in the local clone and 60 of 225 gold reference files at the local HEAD fail their pinned SHA-256.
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
    import run_all  # noqa: E402  (imports are cheap; main() is guarded)
    from data_io import load_veribench_fsc_native_main

    t0 = time.time()
    data = load_veribench_fsc_native_main()
    print(data.notes, flush=True)
    block = run_all.matrix_for(data)
    block.pop("_prep", None)
    block.pop("_packs", None)
    out = HERE / "results_12-14-2026"
    out.mkdir(exist_ok=True)
    payload = {
        "label": "post-hoc re-run on a later snapshot, not preregistered",
        "snapshot": args.snapshot,
        "bootstrap_B": run_all.BOOT,
        "dataset": data.name,
        "summary": data.summary(),
        "matrix": block,
        "seconds": time.time() - t0,
    }
    path = out / f"results_veribench_native_main_{tag}.json"
    path.write_text(json.dumps(run_all._jsonable(payload), indent=2))
    print(f"wrote {path} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
