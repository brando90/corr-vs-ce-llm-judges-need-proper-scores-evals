# Experiment 79: Human Leave-One-Vote-Out Floor and Human-Referenced Scaling-Law Re-Fit Across Experiments 26, 28, and 29

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/79_human_lovo_floor_and_scaling_refit_exps26_28_29_start_01Dec2026/README.md>

**As of:** 12-01-2026. **Status:** Stage 2 complete (run 12-01-2026 by Claude Opus 5.5 via the Claude Code CLI, personal lane, effort high, on `skampere2` CPUs and core Lean 4.36.0; `$0.00` API spend; committed to main after QA (12-01-2026)). Stage 1 pre-registration ([`PROTOCOL.md`](PROTOCOL.md)) is unchanged; deviations and readings are in [`AMENDMENTS_12-01-2026.md`](AMENDMENTS_12-01-2026.md).

**Bottom line (12-01-2026, from [`results.md`](results.md)):**
- **Scaling, success rule met.** The pre-registered success rule is met, so "scaling law" survives: 25 of 25 Exp 28 cross-entropy (CE)-selected curves fit and identify `c_irr` and `b` (median `b = 0.58`), and 3 of 5 LoRA CE curves pass the 0.10 residual cutoff (the minimum; HelpSteer2/Qwen3-4B fails).
- **Not CE-specific.** The same holds without the human-floor anchor and for Pearson-then-calibrate (25/25).
- **CE does not reach the human floor.** The irreducible gap `c_irr` is above 0 in 30 of 30 CE curves (post-hoc, not pre-registered), and H79-3 fails.
- **CE beats raw Pearson.** It wins on held-out excess risk at the largest budget in 23 of 25 Exp 28 cells and 5 of 5 LoRA panels (Holm-Bonferroni).
- **CE does not beat Pearson-then-calibrate.** That baseline is better in 10 of 25 cells, CE in 3 of 25 (Exp 28 at the largest budget, Holm-Bonferroni), and the LoRA panels are 0 and 0 of 5.
- **Human floors.** The unbiased U-statistic floor and leave-one-vote-out (LOVO) agree on ChaosNLI/DICES but not on HelpSteer2 (0.1015 vs 0.1457 normalized ranked probability score (RPS)) or UNT (0.0638 vs 0.1723).
- **Lean.** Unbiasedness of the U-statistic floors for every `m >= 2` votes is Lean-checked in integer-weight form (every finite rational law; the final division by `W^m` and the `m/(m-1)` rescaling are not formalized).

- **Question:** What are the exact finite-crowd `leave-one-vote-out (LOVO)` and unbiased U-statistic Bayes human floors on every dataset of Experiments 26, 28, and 29? When Experiment 28's budgets are extended to the full training-pool limit (`N = 280` on `DICES-350`, `320` on `alphaNLI`/`DICES-990`, `477` on `SNLI`, `480` on `MNLI-m` at `d=1`; `1,400` to `2,385`/`2,400` at `d=5`) and `HelpSteer2` Qwen to `8,192` ratings under a joint group-cluster bootstrap, do judges trained with cross-entropy (`CE`, the log loss on individual human ratings) follow an identified human-referenced power law while `Pearson`-trained judges fail or saturate higher?
- **Pre-registered protocol:** [`PROTOCOL.md`](PROTOCOL.md)
- **Verified in Stage 2:**
  - the exact `SNLI` training-pool sizes (`482, 479, 482, 477, 480`; minimum `477`, as written);
  - the identity of the held-out `HelpSteer2` test prompts between Experiments 24/29 and 25 (identical 1,038 responses).

## Files

| path | content |
|---|---|
| [`results.md`](results.md) | results, bottom line first; tables; caveats at the end |
| [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md) | data, metrics, subtractions, uncertainty, how judges were chosen |
| [`AMENDMENTS_12-01-2026.md`](AMENDMENTS_12-01-2026.md) | dated deviations (Exp 29 bundle hash, UNT mirror) and readings of ambiguous protocol text |
| `results/tables_exp79_12-01-2026.md` | every table (T1-T11) printed by `scripts/build_tables.py` |
| `results/*.csv`, `results/hypotheses.json` | human floors, curve points, fits, Holm tests, closures, consistency, pins, reproduction checks |
| `figures/fig1`-`fig5` | human floors, LoRA curves, Exp 28 excess curves (1 and 5 ratings per item), exponents |
| `lean/LovoFloorUnbiased.lean`, `lean/lean-toolchain`, `lean/LovoFloorUnbiased_compile_output_12-01-2026.txt` | core Lean 4.36.0 proofs and the compiler / `#print axioms` receipt |
| `scripts/` | `prepare_inputs.py` (pins, downloads, rebuilds), `check_lovo_numerics.py`, `compute_floors.py`, `run_exp28_curves.py`, `run_lora_curves.py`, `fit_and_test.py`, `build_tables.py`, `make_figures.py`, `extra_summaries.py`, `lib79.py` |
| `tests/test_exp79.py` | 10 pytest checks |
| `run_all.sh` | the full pipeline (run twice, byte-identical) |
| `data/` | public raw downloads and rebuilt label files and bundles (`data/raw`, `data/prepared`) and per-item derived arrays (`data/derived`); regenerable by `run_all.sh`, not intended for git |

**Reproduce:**

```bash
uv venv .venv
uv pip install --python .venv/bin/python numpy pandas scipy matplotlib pytest
bash run_all.sh
.venv/bin/python -m pytest -q tests/test_exp79.py
~/.elan/bin/lean +v4.36.0 lean/LovoFloorUnbiased.lean
```

**Hardware & spend:** CPU only (`CUDA_VISIBLE_DEVICES=""`; the protocol named `skampere1`, the run used `skampere2`). Core Lean 4.36.0 (`lean/lean-toolchain`: `leanprover/lean4:v4.36.0`, `~/.elan/bin/lean +v4.36.0`). `$0.00` API spend.
