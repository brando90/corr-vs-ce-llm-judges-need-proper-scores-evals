# Experiment 80: Model-Size and Rating-Budget LoRA Scaling Grid (Cross-Entropy (`CE`) vs `Pearson` and `Pearson-Then-Calibrate`)

**Doc link:** <https://github.com/brando90/judges-dont-need-psychometrics-or-corr/blob/main/experiments/80_model_size_and_budget_lora_grid_ce_vs_pearson_start_01Dec2026/README.md>

**As of:** 12-01-2026. **Status:** Stage 1 pre-registration complete ([`PROTOCOL.md`](PROTOCOL.md) written before any training or analysis script runs; awaiting protocol commit before Stage 2 GPU launch).

- **Question:** Across the 5-size `Qwen3` parameter ladder (`0.6B`, `1.7B`, `4B-Instruct-2507`, `8B`, `14B`) and 2-size `Llama-3` check (`3.2-3B-Instruct`, `3.1-8B-Instruct`) at total rating budgets $B_{\text{total}} \in \{16, 64, 256, 1024\}$ on `ChaosNLI`, `alphaNLI`, `DICES`, and `HelpSteer2`, does LoRA (low-rank adaptation) training with `CE` beat `Pearson`-trained LoRA and `Pearson-then-calibrate` across model scales, and does `CE` follow a joint `(N, P)` saturating scaling law?
- **Pre-registered protocol:** [`PROTOCOL.md`](PROTOCOL.md)
- **Planned outputs (Stage 2):** `results.md` (bottom line first; tables with ranked probability score (`RPS`), `CE`, and total variation distance (`TVD`) first, plus `Brier`, `Spearman`, `Pearson`, `accuracy`; caveats at end), `HOW_TO_READ_RESULTS.md`, `scripts/`, `tests/test_exp80.py`, `results/*.npz` & `*.csv`, `figures/*.png` (`ax.grid(True)`).
- **Hardware & spend (host state not verified from the repository; the helper re-checks it before launch):** `skampere1.stanford.edu` idle `NVIDIA A100-SXM4-80GB` GPUs `3, 4` (`CUDA_VISIBLE_DEVICES` pinned by UUID after live `nvidia-smi` recheck immediately before launch; `GPUs 0, 1, 2, 5, 6, 7` off-limits); `$0.00` API spend.
