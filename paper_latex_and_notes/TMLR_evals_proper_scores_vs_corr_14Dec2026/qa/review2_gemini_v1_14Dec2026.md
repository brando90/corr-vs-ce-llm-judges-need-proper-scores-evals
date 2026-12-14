# Gemini (agy) second-round review of v1 (14 Dec 2026). Raw output, local paths removed.

Verdict on Brando Miranda's Transactions on Machine Learning Research (TMLR) v1 submission *"Correlation Cannot Certify an LLM Judge as a Forecaster of Human Ratings: Proper-Score Selection in Miscalibrated Judge Pools"* (large language model, LLM; [paper_src.txt], [main.pdf]): **GO-AFTER-FIXES**. All empirical values match [numbers.json] and [exp_readmes.txt], but surgical math, Lean-label, citation, and clarity defects remain.

1) **First-round must-fixes:**
- *Fixed:* Title/abstract scope (76–84% Humicroedit share, 3/4 accuracy tie, `INCONCLUSIVE` frontier test), H3 equivalence wording, `96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026` (Exp 96) $n=25$ Pearson (`2/4`), and `94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026` (Exp 94) design disclosure (`92_main_hypothesis_verdict_nine_sets_strata_selection_h3_exp59_pathB_rerun_start_13Dec2026`, `93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026`).
- *Not fixed:* (a) Abstract Q1 (L46) keeps *"or agreement"*, though affine/monotone invariance and Section 2 cover only correlation. (b) Proposition 2 (L137) keeps header `[L]` (Lean-checked) and Table 1 (L99) marks `toy example` Lean-checked despite its `[P]` (paper proof) monotone step (L139). (c) `murphy1973vector` remains misused (L121, L311; see 4).
- *Newly introduced:* Table 1 (L103) puts Exp 96's secondary $n=25$ counts under `PREREG` without a descriptive label (`exp_readmes.txt` L270).

2) **Overclaims and preregistered vs post hoc labelling:**
- *Overclaim:* L46, L73, L259, and L328 state unqualifiedly that Pearson orders judges by best-affine-recalibrated risk. Proposition 1 proves this only for *scalar* forecasts under *squared error* ($K=2$ Brier excess risk), ordered by $\rho^2$ ($b<0$ allowed), and against noisy labels only in the population limit—not $K\ge 3$ normalized ranked probability score (nRPS) on $\Delta^{K-1}$ with ridge log-linear recalibration.
- *Labelling:* L215 should note Exp 96's 300-item subsets and 7 open-weight forecasts/labels were seen in Exp 94.

3) **Spot-check (10+ prose numbers; 0 mismatches across 102 decimals/percentages):**
(1) DICES-990 GPT-6 Astra `0.76`, `-0.087 [-0.122,-0.053]`; (2) Wikipedia Toxicity DeepSeek `0.63`, `-0.450 [-0.564,-0.344]`; (3) Exp 92 H2 `8/9` point, `7/9` Holm, DICES-990 `+41.6`; (4) Exp 93 H4 `3/9` Spearman, `1/9` Pearson, H3 `[-0.53,+0.57]`; (5) Exp 94 pooled `+32.4 [+28.6,+36.0]`, `+28.6 [+25.0,+32.3]`, shares `76%`/`84%`; (6) Exp 94 `18/28` `<0`, `5` intervals `>0`, `7` H1 cells; (7) Social Bias Inference Corpus (SBIC) H3 `+3.75 [+2.18,+5.40]`; (8) `95_lean_finite_n_regret_bound_raw_proper_selection_exp90_followup_start_14Dec2026` (Exp 95) regrets `0.0297,0.0081,0.0021,0.0004`; (9) Exp 96 Humicroedit `+31.37`, shares `78%`/`97–100%`, `384,580` tokens; (10) Part D DynaSent R1 `+4.48 [+2.26,+6.82]`, total variation distance (TVD) `+2.19 [+1.32,+3.12]`, `97_posthoc_dynasent_cramers_v_selector_and_four_way_brier_check_start_14Dec2026` (Exp 97) Cramér's $V$ `+11.22`, `+12.27`. Minor slip: L215 states realized $n\ge 85$; L233 says *"100 single ratings"*.

4) **Math, Lean-label, and citation errors:**
- *Proposition 2 (L137–139):* Claims *"best-monotone-recalibrated risk puts Aff and Mono tied at 0"*. Strict monotonicity of `Mono` with $\rho^2<1$ requires $\ge 3$ values of $p^*$, so some $p^*_i\in(0,1)$ and $\frac{1}{M}\sum_i p^*_i(1-p^*_i)>0$: deployed Brier risk (L116, L121) is positive; *excess* Brier risk $\frac{1}{M}\sum_i(f(q_i)-p^*_i)^2$ is $0$. Drop `; L` (L137); qualify L99.
- *Proposition 1 (L127):* $\sqrt{\mathrm{Var}(p^*)/\mathrm{Var}(Y)}>0$ requires $0<\mathrm{Var}(p^*),\mathrm{Var}(q_j),\mathrm{Var}(Y)<\infty$.
- *Citation (L121, L311):* Murphy (1973) gives a 3-term sample partition (base-rate uncertainty + reliability $-$ resolution), *not* item-level $\mathbb{E}_{Y\sim\mathrm{Bern}(p)}(q-Y)^2=p(1-p)+(q-p)^2$ (cite `gneiting2007strictly`).

5) **Blocking clarity issues:**
- *Recalibrator F3 (L168, L334):* Omits parameterization (diagonal vs $K\times K$ on $\log\max(q,10^{-3})$) and loss (log-loss vs nRPS/Brier + ridge).
- *Bootstrap/testing (L161–170, L187):* Omits within-replicate averaging over 50 splits, multiplicity weighting of test risk and base rate $b$, and factor $2$ in floor $2/(B+1)=0.002$ ($p_{\text{Holm}}=0.008$).
- *Token forecasts (L174, L336):* Omits renormalization of $K$-token probabilities (median mass $\ge 0.5$) onto $\Delta^{K-1}$.

**MUST-FIX & Verdict: GO-AFTER-FIXES**
- `[p 8/10]` Fix Proposition 2 (`excess Brier risk = 0`, drop `; L`) and Proposition 1 (variance bounds; scalar/$K=2$ scope).
- `[p 8/10]` Replace `murphy1973vector` (L121, L311) with `gneiting2007strictly`; drop *"or agreement"* (L46).
- `[p 7/10]` Specify F3, split averaging + $2/(B+1)$ $p$-values, and token renormalization; mark Exp 96 $n=25$ descriptive (L103) and seen-subset reuse (L215).

**TLDR-end:** [cevcpaper: r2 TMLR review] GO-AFTER-FIXES: all 102 numbers verify; fix Proposition 2 excess risk/Lean tag, Proposition 1 scalar scope, Murphy (1973), and Methods formulas.
