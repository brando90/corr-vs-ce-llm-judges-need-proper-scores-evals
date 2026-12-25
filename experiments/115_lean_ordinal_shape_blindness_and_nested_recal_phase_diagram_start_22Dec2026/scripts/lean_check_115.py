#!/usr/bin/env python3
"""Verify OrdinalShape115.lean with Lean 4.36.0 kernel (0 sorry, core axioms only) and save JSON report."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

EXP115_DIR = Path(__file__).resolve().parents[1]
REPO = EXP115_DIR.parents[1]
LEAN_DIR = EXP115_DIR / "lean"
EXP110_LEAN_DIR = REPO / "experiments/110_lean_full_theory_closure_label_noise_invariance_and_monotone_recalibration_start_21Dec2026/lean"
RESULTS_DIR = EXP115_DIR / "results"

DECLARATIONS = [
    "OrdinalShape115.ordinalRPS_proper_decomp",
    "OrdinalShape115.ordinalRPS_strictly_proper",
    "OrdinalShape115.cdf_eq_imp_pmf_eq",
    "OrdinalShape115.mean_equiv_corr_and_scalar_recal_blind",
    "OrdinalShape115.ordinal_k3_mean_matched_neg_skill_witness",
    "OrdinalShape115.ordinal_k3_any_mean_recal_lower_bound",
    "OrdinalShape115.ordinal_k3_witness_skill_value",
]
CORE_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def main() -> int:
    src = (LEAN_DIR / "OrdinalShape115.lean").read_text(encoding="utf-8")
    # Reuse Exp 110's offline Mathlib v4.36.0 Lake environment (zero network fetch)
    tmp_file = EXP110_LEAN_DIR / "_CheckOrdinalShape115.lean"
    try:
        ax_lines = "\n".join(f"#print axioms {d}" for d in DECLARATIONS)
        tmp_file.write_text(src + "\n\n" + ax_lines + "\n", encoding="utf-8")
        ver = subprocess.check_output(["lake", "env", "lean", "--version"], cwd=str(EXP110_LEAN_DIR), text=True).strip()
        proc = subprocess.run(
            ["lake", "env", "lean", tmp_file.name],
            cwd=str(EXP110_LEAN_DIR),
            capture_output=True,
            text=True,
            timeout=240,
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    finally:
        if tmp_file.exists():
            tmp_file.unlink()

    axioms: dict[str, list[str]] = {}
    problems: list[str] = []
    if proc.returncode != 0:
        problems.append(f"lean exited with code {proc.returncode}")
    if "sorryAx" in out:
        problems.append("sorryAx detected in output")

    for d in DECLARATIONS:
        m = re.search(rf"'{re.escape(d)}' depends on axioms: \[([^\]]*)\]", out)
        m0 = re.search(rf"'{re.escape(d)}' does not depend on any axioms", out)
        if m0:
            axioms[d] = []
        elif m:
            ax = sorted(x.strip() for x in m.group(1).split(",") if x.strip())
            axioms[d] = ax
            extra = set(ax) - CORE_AXIOMS
            if extra:
                problems.append(f"{d} uses non-core axioms: {sorted(extra)}")
        else:
            problems.append(f"Missing axiom print for {d}")

    report = {
        "file": "OrdinalShape115.lean",
        "toolchain_pin": "leanprover/lean4:v4.36.0",
        "lean_version": ver,
        "declarations": DECLARATIONS,
        "axioms": axioms,
        "exit_code": proc.returncode,
        "problems": problems,
        "outcome": "passed" if not problems else "failed",
        "output_tail": out[-2500:],
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "lean_check_115_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"outcome": report["outcome"], "problems": problems, "n_decls": len(axioms)}, indent=2))
    if problems:
        print(out[-2500:])
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
