# Experiment 79: Human Leave-One-Vote-Out Floor and Human-Referenced Scaling-Law Re-Fit Across Experiments 26, 28, and 29

**Doc link:** <https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/main/experiments/79_human_lovo_floor_and_scaling_refit_exps26_28_29_start_01Dec2026/README.md>

**As of:** 12-01-2026. **Status:** Stage 1 pre-registration complete ([`PROTOCOL.md`](PROTOCOL.md) written before any analysis script or Lean/Python run; awaiting protocol commit before Stage 2 execution).

- **Question:** What are the exact finite-crowd `leave-one-vote-out (LOVO)` and unbiased U-statistic Bayes human floors on every dataset of Experiments 26, 28, and 29, and when Experiment 28's budgets are extended to the full training-pool limit (`N = 280` on `DICES-350`, `320` on `alphaNLI`/`DICES-990`, `477` on `SNLI`, `480` on `MNLI-m` at `d=1`; `1,400` to `2,385`/`2,400` at `d=5`) and `HelpSteer2` Qwen to `8,192` ratings under joint group-cluster bootstrap, do judges trained with cross-entropy (`CE`, the log loss on individual human ratings) follow an identified human-referenced power law while `Pearson`-trained judges fail or saturate higher?
- **Pre-registered protocol:** [`PROTOCOL.md`](PROTOCOL.md)
- **Not verified at Stage 1:** the exact `SNLI` training-pool size (`477`) and the equality of the held-out `HelpSteer2` test prompts between Experiments 24 and 25; the builder checks both before any fit (see `PROTOCOL.md` Section 4.2).
- **Planned outputs (Stage 2):** `results.md` (bottom line first; tables with ranked probability score (`RPS`), `CE`, and total variation distance (`TVD`) first, plus `Brier`, `Spearman`, `Pearson`, `accuracy`; caveats at end), `HOW_TO_READ_RESULTS.md`, `lean/LovoFloorUnbiased.lean` + compiler/`#print axioms` receipt, `scripts/check_lovo_numerics.py`, `tests/test_exp79.py`, `results/*.csv`, `figures/*.png` (`ax.grid(True)`).
- **Hardware & spend:** `skampere1.stanford.edu` CPU + core Lean 4.36.0 (`lean/lean-toolchain`: `leanprover/lean4:v4.36.0`, `~/.elan/bin/lean +v4.36.0`); `$0.00` API spend.
