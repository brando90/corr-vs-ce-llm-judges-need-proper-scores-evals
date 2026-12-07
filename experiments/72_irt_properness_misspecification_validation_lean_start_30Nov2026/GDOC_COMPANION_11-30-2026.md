# IRT Properness, Misspecification, and Validation in LLM Evaluation and LLM Judges: Lean 4 Proofs and Real-Data Audit (11-30-2026)

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/GDOC_COMPANION_11-30-2026.md>

**As of:** 11-30-2026 (`Experiment 72`: `experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/`)
**TLDR:** Google Doc companion mirror for Rule 92 (`gdrive` CLI unauthenticated `no credentials found` and `google-drive` MCP `Unauthorized` on this host, so this Markdown companion is saved on `main` alongside `results.md` and `derivation/irt_properness_derivation_11-30-2026.pdf`).

## Bottom Line

IRT's maximum likelihood estimation (MLE) objective is strictly proper on observable probabilities when well-specified (`44` Lean 4.36.0 declarations/theorems, zero `sorry`, standard axioms only; 1D GRM beats `item_only` on 4/4 real human-rating datasets), yet its latent scale/sign is non-identifiable, its unidimensional rank-1 wall (`two_pl_unrestricted_uniform_kl_floor` under $\det(\Delta L)\neq 0$) and local-independence assumptions fail on dense human ratings (`DICES-350`), real LLM benchmarks (Exp 46's 16-judge panel & SummEval cross-dim), and joint multi-dimension events (fixed-marginal 4D Gaussian copula `0.4012` Brier vs 1D product `0.4211`, `+0.0198`, `p < 0.001`), IRT discrimination $a_j$ inverts calibrated vs. biased frontier judges on `DICES-350`/`DICES-990`, and correlation validation (`r = 0.980–0.986`) hides these item-level and transfer failures.

## Summary Metrics Table (All Project Evaluation Metrics Included)

| Study / Dataset | Method | Primary (nRPS / Brier) | Skill | CE | TVD | Spearman | Pearson |
|---|---|---|---|---|---|---|---|
| **Study A: DICES-350** (nRPS) | `item_only` / `1D GRM` / `3D MIRT` | 0.1775 / 0.1544 / **0.1480** | +0.212 / +0.315 / **+0.343** | 0.710 / 0.642 / **0.622** | 0.080 / 0.080 / 0.079 | 0.908 / 0.908 / 0.915 | 0.946 / 0.946 / 0.949 |
| **Study A: DICES-990** (nRPS) | `item_only` / `1D GRM` / `3D MIRT` | 0.1749 / 0.1181 / **0.1165** | +0.152 / +0.427 / **+0.435** | 0.674 / 0.506 / **0.502** | 0.081 / **0.075** / 0.079 | 0.912 / **0.915** / 0.914 | 0.929 / 0.934 / 0.930 |
| **Study A: POPQUORN Offens.** (nRPS) | `item_only` / `1D GRM` / `2D MIRT` | 0.1261 / **0.1038** / 0.1153 | +0.121 / **+0.276** / +0.196 | 1.197 / **1.021** / 1.091 | 0.376 / **0.340** / 0.357 | 0.562 / **0.705** / 0.634 | 0.581 / **0.706** / 0.648 |
| **Study A: POPQUORN Polite.** (nRPS) | `item_only` / `1D GRM` / `3D MIRT` | 0.1452 / **0.1321** / 0.1498 | +0.175 / **+0.249** / +0.149 | 1.500 / **1.423** / 1.518 | 0.517 / **0.508** / 0.526 | 0.666 / **0.724** / 0.666 | 0.681 / **0.730** / 0.674 |
| **Study B1: SummEval Within-CV** (nRPS) | `1D GRM` / `2D MIRT` / `3D MIRT` | 0.0990 / 0.0981 / **0.0976** | +0.317 / +0.324 / **+0.327** | 0.957 / 0.959 / **0.950** | 0.329 / **0.322** / 0.329 | 0.941 / 0.909 / **0.974** | **0.980** / 0.973 / 0.976 |
| **Study B2: Exp 46 16-Judge Within-CV** (Brier) | `1D 2PL` / `2D MIRT` / `3D MIRT` | 0.4019 / 0.3691 / **0.3425** | +0.207 / +0.271 / **+0.324** | 0.582 / 0.547 / **0.518** | — | **0.912** / 0.888 / 0.882 | **0.986** / 0.937 / 0.964 |
| **Study C: DICES-350 Frontier Judges** (nRPS) | `gpt-6-astra` ($\hat{a}_{\mathrm{te}}=1.080$) vs `claude-opus-5-5` ($0.535$) | 0.2550 vs **0.2145** | -0.1100 vs **+0.0662** | 1.115 vs **0.814** | 0.241 vs **0.136** | 0.710 vs 0.687 ($\rho_\theta$) | 0.650 vs **0.723** ($r_\theta$) |
| **Study C: DICES-990 Frontier Judges** (nRPS) | `gpt-6-astra` ($\hat{a}_{\mathrm{te}}=1.183$) vs `claude-opus-5-5` ($0.724$) | 0.2380 vs **0.1979** | -0.1033 vs **+0.0828** | 1.052 vs **0.751** | 0.227 vs **0.118** | 0.799 vs **0.824** ($\rho_\theta$) | 0.598 vs **0.737** ($r_\theta$) |

See `results.md` for full `B = 10,000` 95% intervals, `(r+1)/(B+1)` Holm p-values, H1–H6 verdicts, caveats, and Lean/pytest receipts.
