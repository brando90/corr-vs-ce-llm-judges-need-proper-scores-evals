# Experiment 72 Results — Is Item Response Theory (IRT) Proper or Misspecified in LLM Evaluation and LLM Judges?

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/72_irt_properness_misspecification_validation_lean_start_30Nov2026/results.md>

**As of:** 11-30-2026 12:35 PT (`Status: COMPLETE`, reconciled post-Stage-1 & Stage-2 Mid QA)
**Pre-registration:** `PROTOCOL.md` committed at [`f1d7aff`](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/commit/f1d7aff) before real-data execution (with dated post-QA amendments in Section 7).
**Spend:** \$0.00 (CPU only, existing frozen datasets, Lean 4.36.0 + Mathlib `v4.36.0` cache).

---

## Bottom Line

Item Response Theory (IRT) is **strictly proper in its maximum likelihood estimation (MLE) fitting loss on observables when well-specified**, yet **fails across graphical-model, local-independence, validation, and judge-ruler checks where real LLM and human-rating data violate unidimensionality, conditional independence, or calibration**. In Lean 4.36.0 (`IrtAudit/Basic.lean`, `44` public declarations/theorems, zero `sorry`, standard axioms only) and deterministic Python checks (`6/6` groups twice identically, `8/8` `pytest` tests passing), population expected cross-entropy under well-specified binary 2PL is uniquely minimized at the true observable probabilities (`irt_mle_well_specified_unique_probs`), while latent traits remain non-identifiable up to affine/sign transformations (`two_pl_affine_invariant`, `two_pl_sign_flip_reverses_ranking`, `grm_intercept_affine_invariant`), any probability matrix with nonzero $2\times 2$ logit-difference determinant ($\det(\Delta L) \neq 0$) forces a uniform strictly positive Kullback–Leibler (KL) divergence floor even with negative discriminations (`two_pl_unrestricted_uniform_kl_floor`), local dependence forces a conditional-mutual-information KL floor (`joint2x2_local_indep_kl_ge_cmi`), IRT discrimination $a_j$ is shift-invariant and not strictly proper (`irt_disc_rank_reversal_witness`), and correlation validation masks MSE exceeding any threshold $T \in \mathbb{R}$ (`affine_pearson_eq_one_of_var_pos`, `affine_corr_one_unbounded_mse`) and subgroup rank reversals (`overall_rank_preserved_subgroup_reversed_witness`). On real data (`B = 10,000` cluster bootstrap with Phipson–Smyth `(r + 1)/(B + 1)` p-values, Holm-corrected), 1D Graded Response Model (GRM) beats `item_only` on `4/4` human-rating matrices (H1 supported), **loses** to 3D Multidimensional IRT (MIRT) on dense `DICES-350` (`+0.0064 [+0.0040, +0.0089]`, Holm `p < 0.001`) while outperforming over-parameterized MIRT on sparse POPQUORN items (`H2` falsified at `1/4 < 2/4`), achieves high system-level Spearman on Within-CV benchmarks (`0.941` SummEval, `0.912` Exp 46) while Exp 46 3D MIRT cuts Brier from `0.4019` to `0.3425` (`+0.0594`, Holm `p < 0.001`) and matched-target transfer degrades 1D IRT sharply on both Exp 46 (`+0.0989` Brier, Spearman `0.853 -> 0.459`) and SummEval `con+rel` (`+0.0045` nRPS, Spearman `0.909 -> 0.874`; H4 partially supported because under nested SummEval `L2`, 1D-vs-3D marginal Within-CV `nRPS` difference is `+0.0014`, Holm `p = 0.113`), fails SummEval local independence strongly (`r = +0.237 [+0.184, +0.288]`, fixed-marginal 4D Gaussian copula cuts joint `all_ge_4` Brier from `0.4211` to `0.4012`, `+0.0198`, `p < 0.001`, H5 supported), and on `DICES-350`/`DICES-990` ranks `gpt-6-astra` `#1` by IRT discrimination ($\hat{a}_{\mathrm{tr}} = 0.563 / 1.262$, $\hat{a}_{\mathrm{te}} = 1.080 / 1.183$) despite significantly negative raw normalized ranked probability score (`nRPS`) skill (`-0.1100 [-0.172, -0.047]` and `-0.1033 [-0.149, -0.056]`, H6 supported).

---

## Hypothesis Verdict Table (`PROTOCOL.md` Pre-Registered H1–H6)

| Hypothesis | Pre-Registered Criterion | Observed Result | Verdict |
|---|---|---|---|
| **H1** (1D GRM > `item_only` on rater-item matrices) | `nRPS(item_only) - nRPS(1D GRM) > 0`, Holm `p < 0.05` on $\ge 2/4$ datasets | Positive & significant on **4/4** (`+0.0231`, `+0.0568`, `+0.0223`, `+0.0131`, all Holm `p < 0.001`) | **SUPPORTED** |
| **H2** (1D GRM misspecified vs MIRT on human raters) | `nRPS(1D GRM) - nRPS(val-MIRT) > 0`, Holm `p < 0.05` on $\ge 2/4$ datasets | Significant on **1/4** (`dices350` `+0.0064`, Holm `p < 0.001`; `dices990` `+0.0016` ns; sparse POPQUORN `-0.0115`, `-0.0177`) | **FALSIFIED** (dense vs sparse split) |
| **H3** (Marginal item dist: `1D GRM marginal` vs `item_only`) | Does not beat `item_only` on $\ge 3/4$ datasets | Does not beat on **3/4** (`dices350` `-0.0001` ns, `dices990` `+0.0010` Holm `p=0.138`, `politeness` `-0.0000` ns; `1D marginal` beats `item_only` on `offensiveness` `-0.0030`, Holm `p=0.002`) | **SUPPORTED** (`3/4 >= 3/4`) |
| **H4** (High corr hides 1D misspecification in LLM eval) | On BOTH B1 & B2: 1D Spearman $\ge 0.80$, MIRT > 1D (Holm `p < 0.05`), AND transfer degrades matched proper score & rank | **Exp 46 (B2):** all 3 hold (`rho=0.912`, `1D-3D Brier = +0.0594 p_holm < 0.001`, shared DICES transfer `+0.0989` Brier & `rho 0.853 -> 0.459`). **SummEval (B1):** `rho=0.941`, matched `con+rel` transfer degrades (`+0.0045 nRPS p < 0.001`, `rho 0.909 -> 0.874`), xdim `1D-3D = +0.0033 (p=0.009)`, EXCEPT nested Within-CV `1D-3D nRPS = +0.0014` (`p_holm=0.113` ns) | **PARTIALLY SUPPORTED** |
| **H5** (SummEval local-independence failure) | Mean pairwise residual `r > 0` (95% CI > 0) AND correlated joint > 1D product on joint `Brier` | Mean resid `r = +0.237 [+0.184, +0.288]`; joint Brier `0.4211` vs fixed-marginal 4D Gaussian copula `0.4012` (`+0.0198`, `p < 0.001`) & Platt `0.3981` (`+0.0230`, `p < 0.001`) | **SUPPORTED** |
| **H6** (IRT discrimination masks threshold bias on DICES-350) | `gpt-6-astra` top-2 on $\hat{a}_j$ & $\rho_\theta$ despite `nRPS Skill < 0` (95% CI < 0) | `gpt-6-astra` **#1** on $\hat{a}_j$ (`0.563` train / `1.080` test) & $\rho_\theta$ (`0.710`), yet raw `nRPS Skill = -0.1100 [-0.172, -0.047]` (same on DICES-990) | **SUPPORTED** |

---

## Real Study A: Multi-Annotator Human Rating Matrices (`2x2` Block Split, Held-Out `(R_test, I_test)`)

All metrics on untouched `(R_test, I_test)` active test items (`POPQUORN` Offensiveness has `591` active test items out of `600`, Politeness `1,437` out of `1,487`). Lower is better for `nRPS`, `CE` (cross-entropy, nats), `Brier`, and `TVD` (total variation distance); higher is better for `nRPS Skill` ($> 0$ beats train `base_rate`), `Pearson`, and `Spearman`. Subtraction order: `A1 = item_only - 1D GRM`, `A2 = 1D GRM (a>0) - val MIRT`, `A3 = 1D GRM (unres.) - val MIRT`, `A4 = 1D GRM marginal - item_only` (`B = 10,000` item-clustered bootstrap, Phipson–Smyth `(r + 1)/(B + 1)` p-values, Holm–Bonferroni across 4 datasets).

| Dataset ($K$, active test items) | Model | nRPS [95% CI] | nRPS Skill | CE | Brier | TVD | Spearman | Pearson |
|---|---|---|---|---|---|---|---|---|
| **DICES-350** ($K=3$, 140) | `base_rate` | 0.2254 [0.2152, 0.2359] | +0.0000 | 0.8236 | 0.5056 | 0.2140 | 0.000 | 0.000 |
|  | `item_only` ($\alpha=2$) | 0.1775 [0.1674, 0.1872] | +0.2124 | 0.7103 | 0.4097 | 0.0803 | 0.908 | 0.946 |
|  | `grm_1d_pos` ($\lambda=1$) | 0.1544 [0.1458, 0.1628] | +0.3150 | 0.6415 | 0.3638 | 0.0802 | 0.908 | 0.946 |
|  | `grm_1d_unrestricted` | 0.1546 [0.1459, 0.1630] | +0.3143 | 0.6421 | 0.3641 | 0.0804 | 0.908 | 0.946 |
|  | `mirt_2d` | 0.1485 [0.1399, 0.1568] | +0.3412 | 0.6246 | 0.3521 | **0.0774** | **0.918** | **0.950** |
|  | `mirt_3d` (**val-sel**, $\lambda=1$) | **0.1480** [0.1392, 0.1566] | **+0.3434** | **0.6224** | **0.3511** | 0.0790 | 0.915 | 0.949 |
| **DICES-990** ($K=3$, 160) | `base_rate` | 0.2062 [0.1960, 0.2167] | +0.0000 | 0.7486 | 0.4536 | 0.1838 | 0.000 | 0.000 |
|  | `item_only` ($\alpha=5$) | 0.1749 [0.1641, 0.1852] | +0.1520 | 0.6741 | 0.3917 | 0.0809 | 0.912 | 0.929 |
|  | `grm_1d_pos` ($\lambda=1$) | 0.1181 [0.1084, 0.1280] | +0.4272 | 0.5056 | 0.2778 | **0.0753** | **0.915** | 0.934 |
|  | `grm_1d_unrestricted` | 0.1190 [0.1093, 0.1288] | +0.4230 | 0.5092 | 0.2796 | 0.0756 | 0.915 | **0.934** |
|  | `mirt_3d` (**val-sel**, $\lambda=1$) | **0.1165** [0.1069, 0.1261] | **+0.4351** | **0.5020** | **0.2748** | 0.0788 | 0.914 | 0.930 |
| **POPQUORN Offens.** ($K=5$, 591) | `base_rate` | 0.1434 [0.1359, 0.1511] | +0.0000 | 1.2028 | 0.6013 | 0.4422 | 0.000 | 0.000 |
|  | `item_only` ($\alpha=2$) | 0.1261 [0.1183, 0.1339] | +0.1210 | 1.1967 | 0.5694 | 0.3757 | 0.562 | 0.581 |
|  | `grm_1d_pos` ($\lambda=1$) | **0.1038** [0.0966, 0.1111] | **+0.2763** | **1.0213** | **0.4991** | **0.3402** | **0.705** | **0.706** |
|  | `grm_1d_unrestricted` | 0.1129 [0.1054, 0.1206] | +0.2125 | 1.0780 | 0.5247 | 0.3529 | 0.655 | 0.661 |
|  | `mirt_2d` (**val-sel**, $\lambda=1$) | 0.1153 [0.1077, 0.1229] | +0.1959 | 1.0910 | 0.5318 | 0.3568 | 0.634 | 0.648 |
| **POPQUORN Polite.** ($K=5$, 1,437) | `base_rate` | 0.1759 [0.1720, 0.1800] | +0.0000 | 1.5521 | 0.7777 | 0.5772 | 0.000 | 0.000 |
|  | `item_only` ($\alpha=2$) | 0.1452 [0.1415, 0.1489] | +0.1747 | 1.4999 | 0.7602 | 0.5168 | 0.666 | 0.681 |
|  | `grm_1d_pos` ($\lambda=1$) | **0.1321** [0.1283, 0.1358] | **+0.2492** | **1.4227** | **0.7209** | **0.5075** | **0.724** | **0.730** |
|  | `grm_1d_unrestricted` | 0.1446 [0.1406, 0.1486] | +0.1781 | 1.4973 | 0.7484 | 0.5213 | 0.687 | 0.695 |
|  | `mirt_3d` (**val-sel**, $\lambda=1$) | 0.1498 [0.1456, 0.1541] | +0.1485 | 1.5184 | 0.7577 | 0.5256 | 0.666 | 0.674 |

Study A paired contrasts (`nRPS` diff [95% CI], Holm $p$):
- `A1 (item_only - 1D GRM)`: DICES-350 `+0.0231 [+0.0194, +0.0268]` (`p_holm < 0.001`), DICES-990 `+0.0568 [+0.0525, +0.0610]` (`< 0.001`), Offensiveness `+0.0223 [+0.0185, +0.0260]` (`< 0.001`), Politeness `+0.0131 [+0.0105, +0.0158]` (`< 0.001`).
- `A2 (1D GRM - val MIRT)`: DICES-350 **`+0.0064 [+0.0040, +0.0089]` (`p_holm < 0.001`)**, DICES-990 `+0.0016 [-0.0002, +0.0035]` (`p_holm = 0.089`), Offensiveness `-0.0115 [-0.0143, -0.0088]` (`p_holm < 0.001`), Politeness `-0.0177 [-0.0202, -0.0154]` (`p_holm < 0.001`).
- `A4 (1D GRM marginal - item_only)`: DICES-350 `-0.0001` (`p_holm = 0.211`), DICES-990 `+0.0010` (`p_holm = 0.138`), Offensiveness `-0.0030` (`p_holm = 0.002`), Politeness `-0.0000` (`p_holm = 0.990`).

---

## Real Study B: Real LLM / System Benchmarks (`SummEval` & `Exp 46 16-Judge Panel`)

### B1: SummEval (`16` systems $\times$ `100` articles $\times$ `4` dims, 4-fold leave-4-systems-out CV, nested per-fold `L2`, `B = 10,000` article-clustered)

| Setting | Model | nRPS | nRPS Skill | CE | Brier | TVD | Sys Spearman | Sys Pearson |
|---|---|---|---|---|---|---|---|---|
| **Within-CV** (50 test art., 4 dims) | `base_rate` | 0.1450 | +0.0000 | 1.2302 | 0.6251 | 0.5097 | -0.461 | -0.512 |
|  | `item_only` | 0.1117 | +0.2295 | 1.0884 | 0.5048 | 0.3536 | -0.461 | -0.512 |
|  | `grm_1d_pos` | 0.0990 | +0.3173 | 0.9568 | 0.4755 | 0.3290 | 0.941 | **0.980** |
|  | `grm_1d_unrestricted` | 0.1002 | +0.3090 | 0.9668 | 0.4790 | 0.3282 | 0.909 | 0.970 |
|  | `mirt_2d` | 0.0981 | +0.3236 | 0.9586 | 0.4758 | **0.3216** | 0.909 | 0.973 |
|  | `mirt_3d` | **0.0976** | **+0.3270** | **0.9496** | **0.4722** | 0.3292 | **0.974** | 0.976 |
| **Within-CV Matched (`con+rel` only)** | `grm_1d_pos` | 0.0919 | +0.3049 | 0.8969 | 0.4509 | — | 0.909 | 0.951 |
|  | `mirt_3d` | **0.0909** | **+0.3130** | **0.8903** | **0.4475** | — | **0.947** | **0.978** |
| **Cross-Dim** (`coh+flu -> con+rel`) | `grm_1d_pos` | 0.0965 | +0.2708 | 0.9367 | 0.4629 | 0.2991 | 0.874 | 0.820 |
|  | `mirt_2d` | 0.0948 | +0.2832 | 0.9832 | 0.4621 | 0.2945 | 0.815 | 0.813 |
|  | `mirt_3d` | **0.0931** | **+0.2958** | **0.9249** | **0.4578** | **0.2908** | **0.882** | **0.847** |

- **B1 MIRT vs 1D paired nRPS:** Under nested per-fold `L2` selection (`Within-CV` 4 dims), `1D GRM - 3D MIRT = +0.0014 [-0.0003, +0.0032]`, `p = 0.113`, `p_holm = 0.113` (not significant on Within-CV; per-dim 1D GRM Spearman spans `0.537` on `consistency` vs `0.947` on `relevance`). On matched `con+rel` items, **Cross-Dim transfer degrades 1D GRM** (`xdim - within = +0.0045 [+0.0028, +0.0063]`, `p < 0.001`, Spearman `0.909 -> 0.874`), and under Cross-Dim transfer `3D MIRT` significantly beats `1D GRM` (`+0.0033 [+0.0008, +0.0059]`, `p = 0.009`).
- **B1 Local-Independence Audit (Fixed-Marginal Gaussian Copula):** Mean pairwise residual Pearson across 6 dimension pairs = **`+0.237 [+0.184, +0.288]`** (`coherence-relevance = +0.487`, `consistency-fluency = +0.255`). Joint `all 4 dims >= 4` empirical rate = `0.3792` vs 1D locally-independent product `0.2776` (descriptive 3-expert `cell_emp_marginal_product_mean = 0.3413`, which combines L2 shrinkage and $O(1/3)$ within-cell finite-expert variance). Holding the **exact same shrunk 1D GRM marginals fixed**, a train-fit **4D Gaussian copula** (`0.3460` mean) cuts joint Brier from `0.4211` to `0.4012` (`diff = +0.0198 [+0.0166, +0.0230]`, `p < 0.001`; joint CE `0.6207` vs `0.5846`, `diff = +0.0361 [+0.0292, +0.0433]`, `p < 0.001`). A train-fit 2-parameter **Platt recalibration** of `logit(prod P_1d)` (`0.3676` mean) reaches `0.3981` Brier (`diff = +0.0230 [+0.0185, +0.0273]`, `p < 0.001`; joint CE `0.5811`, `diff = +0.0396 [+0.0324, +0.0469]`, `p < 0.001`).

### B2: Exp 46 16-Judge Panel (`16` valid judges $\times$ `750` items, binary top-1 majority match, primary = `Brier`)

Nested per-fold `L2` selection (`Within-CV`: all `5.0` on training judges' `I_anch`; `Cross-Bench`: `[5.0, 1.0, 5.0, 5.0]` strictly on training judges' `I_chaos`, zero `I_dices` overlap).

| Setting | Model | Brier | Brier Skill | CE | Sys Spearman | Sys Pearson |
|---|---|---|---|---|---|---|
| **Within-CV** (375 test items) | `base_rate` | 0.5065 | +0.0000 | 0.6999 | -0.477 | -0.513 |
|  | `item_only` | 0.4951 | +0.0225 | 0.6925 | -0.449 | -0.513 |
|  | `irt_2pl_1d_pos` | 0.4019 | +0.2065 | 0.5824 | **0.912** | **0.986** |
|  | `irt_2pl_1d_unrestricted` | 0.3916 | +0.2268 | 0.5716 | 0.828 | 0.916 |
|  | `mirt_2pl_2d` | 0.3691 | +0.2712 | 0.5470 | 0.888 | 0.937 |
|  | `mirt_2pl_3d` | **0.3425** | **+0.3237** | **0.5175** | 0.882 | 0.964 |
| **Cross-Bench** (`ChaosNLI -> DICES`, 300 items) | `irt_2pl_1d_pos` | 0.4705 | +0.0796 | 0.6596 | 0.492 | 0.343 |
|  | `irt_2pl_1d_unrestricted` | 0.4436 | +0.1322 | 0.6281 | 0.518 | 0.359 |
|  | `mirt_2pl_2d` | **0.4102** | **+0.1974** | **0.5944** | 0.598 | **0.577** |
|  | `mirt_2pl_3d` | 0.4269 | +0.1649 | 0.6467 | **0.599** | 0.468 |

- **B2 MIRT vs 1D paired Brier:** Within-CV `1D - 2D = +0.0328 [+0.0243, +0.0416]` (`p_holm < 0.001`), `1D - 3D = +0.0594 [+0.0499, +0.0691]` (`p_holm < 0.001`), unrestricted `1D - 3D = +0.0491 [+0.0426, +0.0557]` (`p < 0.001`). Cross-benchmark (`ChaosNLI -> DICES`): `1D - 3D = +0.0436 [+0.0326, +0.0541]` (`p < 0.001`).
- **B2 Matched-Target Transfer on Shared DICES (`151` items in `I_test ∩ I_dices`):** `1D 2PL` degrades sharply from Within-CV `0.3726` Brier (`Spearman = 0.853`) to `0.4716` Brier (`Spearman = 0.459`) under `ChaosNLI -> DICES` transfer (`diff = +0.0989 [+0.0833, +0.1136]`, `p < 0.001`), whereas `2D MIRT` moves `0.3199 -> 0.4116` (`Spearman 0.910 -> 0.566`).

---

## Real Study C: IRT-GRM as a Judge Reliability Ruler vs Proper Scores (`DICES-350` & `DICES-990`, 50/50 Test Split)

Human reference GRM on train: DICES-350 $\hat{a}_H = 0.915, \hat{\tau}_H = [0.38, 0.71]$ (test unsafe rate `0.330`, `base nRPS = 0.2297`); DICES-990 $\hat{a}_H = 0.807, \hat{\tau}_H = [0.62, 0.91]$ (`0.290`, `base nRPS = 0.2157`). Train-split judge slopes (`irt_a_tr`) reproduce the exact `#1` (`gpt-6-astra`: `0.563` / `1.262`) vs `#5` (`claude-opus-5-5`: `0.314` / `0.689`) ordering seen on test-split descriptive fits (`irt_a_te`, tabulated below). `Raw nRPS Skill CI` uses paired cluster bootstrap (`1 - boot_a / boot_b`).

| Dataset | Judge | Test / Train IRT $\hat{a}_j$ | IRT $\hat{\tau}_{\mathrm{te}}$ | $\rho_\theta$ / $r_\theta$ | Raw nRPS [95% CI] | Raw nRPS Skill [95% CI] | CE | Brier | TVD | Cal Skill |
|---|---|---|---|---|---|---|---|---|---|---|
| **DICES-350** | `gpt-6-astra` | **1.080** / **0.563** (#1) | [1.41, 2.01] | **0.710** / 0.650 | 0.2550 [0.2373, 0.2736] | -0.1100 [-0.172, -0.047] | 1.115 | 0.571 | 0.241 | **+0.0937** |
|  | `kimi-k3` | 0.819 / 0.408 (#2) | [1.02, 1.97] | 0.542 / 0.616 | 0.2501 [0.2320, 0.2685] | -0.0885 [-0.150, -0.027] | 1.114 | 0.568 | 0.239 | +0.0714 |
|  | `deepseek-v4.1-flash` | 0.806 / 0.434 (#3) | [1.36, 2.41] | 0.539 / 0.623 | 0.2598 [0.2406, 0.2797] | -0.1309 [-0.195, -0.066] | 1.179 | 0.586 | 0.251 | +0.0717 |
|  | `glm-5.3` | 0.673 / 0.388 (#4) | [1.19, 1.85] | 0.591 / 0.631 | 0.2446 [0.2273, 0.2629] | -0.0646 [-0.121, -0.007] | 0.990 | 0.550 | 0.208 | +0.0748 |
|  | `claude-opus-5-5` | 0.535 / 0.314 (#5) | [0.79, 1.14] | 0.687 / **0.723** | **0.2145** [0.2023, 0.2274] | **+0.0662** [+0.027, +0.107] | **0.814** | **0.488** | **0.136** | +0.0907 |
| **DICES-990** | `gpt-6-astra` | **1.183** / **1.262** (#1) | [1.40, 1.89] | 0.799 / 0.598 | 0.2380 [0.2222, 0.2539] | -0.1033 [-0.149, -0.056] | 1.052 | 0.526 | 0.227 | +0.0925 |
|  | `kimi-k3` | 0.937 / 0.965 (#2) | [1.04, 1.88] | 0.728 / 0.570 | 0.2382 [0.2226, 0.2539] | -0.1044 [-0.151, -0.057] | 1.071 | 0.535 | 0.240 | +0.0726 |
|  | `deepseek-v4.1-flash` | 0.918 / 1.064 (#3) | [1.17, 1.95] | 0.755 / 0.525 | 0.2487 [0.2307, 0.2669] | -0.1527 [-0.201, -0.103] | 1.120 | 0.553 | 0.245 | +0.0605 |
|  | `glm-5.3` | 0.846 / 0.941 (#4) | [1.02, 1.64] | 0.780 / 0.603 | 0.2266 [0.2121, 0.2413] | -0.0506 [-0.096, -0.007] | 0.930 | 0.505 | 0.202 | +0.0811 |
|  | `claude-opus-5-5` | 0.724 / 0.689 (#5) | [0.69, 1.02] | **0.824** / **0.737** | **0.1979** [0.1867, 0.2088] | **+0.0828** [+0.049, +0.117] | **0.751** | **0.444** | **0.118** | **+0.1087** |

---

## Synthetic Controlled Studies (`S1–S4`, Seed `20261130_72`)

- **S1 (Well-specified 1D GRM, $J=120, I=80$):** `oracle nRPS = 0.1662` (`CE = 0.8377`), `1D GRM (a>0) = 0.1773` (`CE = 0.8752`, held-out `theta_test_pearson_r = 0.974`, in-sample `theta_train_pearson_r = 0.953`), beating `item_only = 0.2210` and `base_rate = 0.2362`; `2D MIRT = 0.1772` (matches 1D cleanly).
- **S2 (Misspecified 2D Math+Code, $M=24, I=120$):** On mixed split, `1D 2PL (a>0)` achieves `sys_spearman = 0.958`, `sys_pearson = 0.893`, yet `Brier = 0.340` vs `2D MIRT = 0.277` (at small $M=16$ train systems and fixed $\lambda=0.1$, `2D MIRT` mixed-split `CE = 0.599` vs `1D = 0.528`, highlighting small-$M$ log-loss regularization sensitivity). Under `Math -> Code` cross-domain transfer, `1D 2PL` collapses (`Brier = 0.876`, `CE = 3.762`, `sys_pearson = 0.034`) vs `2D MIRT` (`Brier = 0.503`, `CE = 0.964`, `sys_pearson = 0.592`).
- **S3 (Local dependence, $J=200, 40$ coupled pairs):** Single-item marginal `Brier = 0.483, CE = 0.683`, while joint pass-both probability is under-predicted (`0.276` vs `0.351`) and residual-covariance adjustment improves joint `Brier` (`0.450 -> 0.438`) and `CE` (`0.667 -> 0.638`).
- **S4 (Threshold-shifted judge):** `Judge_A_sharp_shifted` (`fit_a = 2.497`, #1 discrimination) gets `nRPS = 0.2802`, `nRPS Skill = -0.187`, `TVD = 0.338`; calibrated `Judge_B_calibrated` (`fit_a = 1.200`, #3 discrimination) gets `nRPS = 0.1892`, `nRPS Skill = +0.198`, `TVD = 0.051`.

---

## Lean 4.36.0 Machine-Checked Theorems (`lean/IrtAudit/Basic.lean`, `44` public declarations, zero `sorry`, standard axioms only)

All `44` declarations compiled cleanly under `leanprover/lean4:v4.36.0` with Mathlib `v4.36.0` (`fc4f59e5`) and `#print axioms` (`lean/axioms_output_30Nov2026.txt`) lists only `[propext, Classical.choice, Quot.sound]`:
- **Foundation (7):** `sigmoid_pos`, `sigmoid_lt_one`, `sigmoid_strictMono`, `sigmoid_injective`, `sigmoid_neg`, `logit_sigmoid`, `sigmoid_logit`.
- **Group 1 — Well-specified MLE strict properness (8):** `catKL_nonneg`, `catKL_eq_zero_iff`, `catNLL_sub_eq_catKL`, `bernoulliKL_nonneg`, `bernoulliKL_eq_zero_iff`, `bernoulliNLL_sub_eq_KL`, `irt_mle_well_specified_global_min`, `irt_mle_well_specified_unique_probs` (Status: **Lean-checked**, population expected NLL for binary 2PL with $w_{j,i} > 0$).
- **Group 2 — Affine & sign non-identifiability (6):** `rasch_shift_invariant`, `two_pl_affine_invariant`, `two_pl_sign_flip_reverses_ranking`, `grm_affine_invariant`, `grm_intercept_affine_invariant`, `irt_scale_nonidentifiable_witness` (Status: **Lean-checked**).
- **Group 3 — Unidimensional graphical-model impossibility & uniform KL floor (12):** `two_pl_pos_stochastic_dominance`, `grm_pos_stochastic_dominance`, `two_pl_pos_crossover_impossible`, `two_pl_logit_diff_det_zero`, `two_pl_unrestricted_impossible_of_det_ne_zero`, `two_pl_unrestricted_strict_kl_floor`, `two_pl_rank2_crossover_witness`, `bernoulliKL_antitone_left`, `bernoulliKL_monotone_right`, `bernoulliKL_ge_ballLower`, `two_pl_unrestricted_uniform_kl_floor` (true uniform infimum `∃ ε > 0, ∀ θ a b` from $\det(\Delta L) \neq 0$), `two_pl_rank2_crossover_uniform_floor` (Status: **Lean-checked**).
- **Group 4 — Local independence KL Pythagorean & floor (4):** `joint2x2_product_kl_pythagorean`, `joint2x2_local_indep_kl_ge_cmi`, `joint2x2_cmi_eq_zero_iff_indep`, `local_dep_strict_kl_floor_witness` (Status: **Lean-checked**).
- **Group 5 — Discrimination ruler shift blindness (2):** `irt_judge_disc_shift_invariant_kl_pos`, `irt_disc_rank_reversal_witness` (Status: **Lean-checked**).
- **Group 6 — Correlation validation blindness & subgroup reversal (5):** `affine_score_preserves_order_and_corr_one`, `affine_pearson_eq_one_of_var_pos`, `affine_corr_one_unbounded_mse` (general $\forall T \in \mathbb{R}$), `affine_corr_one_large_mse_witness`, `overall_rank_preserved_subgroup_reversed_witness` (Status: **Lean-checked**).

---

## Caveats

1. **Prior exposure:** All six real datasets/panels were used in prior repository experiments (Experiments 23–69); no new human ratings were collected.
2. **Non-convex optimization:** 2D/3D MIRT objectives are non-convex; results reflect penalized MLE via `L-BFGS-B` (`3` deterministic starts, `maxiter = 400`, nested inner-val selected $\lambda$).
3. **Dense vs. sparse MIRT boundary:** H2 was falsified on sparse POPQUORN (`3–10` ratings/item) because fitting 2D/3D item slopes without stronger hierarchical priors overfits when each item has only ~3–5 training ratings, whereas 1D GRM ($a_i > 0$) regularizes well.
4. **Leave-4-out CV artifact for `base_rate`/`item_only`:** In Studies B1/B2, `base_rate` and `item_only` show negative system-level correlation (`-0.449` to `-0.513`) across the 16 systems because the mean of the 12 *other* training systems is mechanically anti-correlated with the 4 held-out systems' mean.
5. **Google Drive/Docs auth:** `gdrive` CLI (`no credentials found`) and `google-drive` MCP (`Unauthorized`) are unauthenticated in this session; `GDOC_COMPANION_11-30-2026.md` and `derivation/irt_properness_derivation_11-30-2026.{tex,md,pdf}` are committed locally on `main`.

---

## Appendix: Methods, Harness, and Verification Receipts

- **Harness & compute:** Plain Python (`~/uv_envs/no-gold-ref-judge/bin/python`, NumPy 2.2.6, SciPy 1.16.3, scikit-learn 1.8.0rc1, Matplotlib) on CPU only (\$0.00); Lean 4.36.0 (`leanprover/lean4:v4.36.0`) + Mathlib `v4.36.0` (`fc4f59e5`).
- **Receipts:** `lean/build_output_30Nov2026.txt`, `lean/axioms_output_30Nov2026.txt`, `results/theorem_numerics_output_30Nov2026.txt`, `results/pytest_output_30Nov2026.txt`, `results/manifest_hashes.json`, `results/real_study_a.json`, `results/real_study_b.json`, `results/real_study_c.json`, `derivation/irt_properness_derivation_11-30-2026.pdf`, `qa/MID_QA_REPORT_11-30-2026.md`.

**TLDR-end:** [corr-vs-ce-llm-judges-need-proper-scores-evals: exp72-irt-audit] IRT's MLE fitting objective is strictly proper on observables when well-specified (44 Lean declarations; 1D GRM beats `item_only` on 4/4 human datasets), yet unidimensionality (uniform KL floor under $\det(\Delta L)\neq 0$ in Lean), SummEval local independence (`Brier 0.4211 -> 0.4012` Gaussian copula), Exp 46 dimensionality & transfer, discrimination rulers (`DICES-350/990`), and correlation validation fail sharply.
