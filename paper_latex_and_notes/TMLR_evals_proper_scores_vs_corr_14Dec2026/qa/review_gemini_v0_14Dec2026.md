# Gemini (agy) review of draft v0 (14 Dec 2026). Raw output, local paths removed.

Verdict: **GO-AFTER-FIXES** for *Transactions on Machine Learning Research* (TMLR) — [~/agent-tools/cevcpaper/paper_src.txt]() ([~/agent-tools/cevcpaper/main.pdf]()) has Lean/math bugs, overclaims, missing specs, and citation gaps.

1) **Overclaims**
- *Title & `CONFIRMED`* (L33–47, L187): "Proper Scores Can Select One" overstates `94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026`: 18/28 cells have normalized ranked probability score (nRPS) skill $<0$ (Humicroedit $[-1.99,-0.65]$, 76%–84% of pooled gain), argmax accuracy ties on 3/4 sets, DynaSent holds in 1/2 rounds; 0/4 tasks grade large language model (LLM) outputs.
- *Preregistration* (Table 1, L99–106, L317–320): Unqualified `PREREG` on Exp 94 hides post-elicitation amendments (`gemma-3-27b-it`, splits 10→50, family bar) and post hoc F3 tuning on `92_main_hypothesis_verdict_nine_sets_strata_selection_h3_exp59_pathB_rerun_start_13Dec2026` / `93_calibrator_convergence_fix_and_nominal_association_rerun_nine_sets_start_13Dec2026` after Exp 92's `INCONCLUSIVE`.
- *Frontier* (L46, L233, L328): `96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026` confounds scale with verbalized JavaScript Object Notation (JSON) elicitation, cites $n=25$ Spearman (4/4) without Pearson (2/4, `INCONCLUSIVE`), with 0/9 preregistered (3/9 Spearman, 1/9 Pearson post hoc) frontier-only wins.
- *Recalibration* (L79, L259, L328): Saying selector choice "matters little" and "largely disappears" ("as Proposition 1 implies") mistakes non-significance for equivalence: $\pm 1$-point 95% confidence interval (CI) equivalence fails on 8/9 Exp 93 and 3/4 Spearman / 4/4 Pearson Exp 94 sets (Pearson CIs exclude 0 on Social Bias Inference Corpus (SBIC) $[+0.05,+2.40]$, DynaSent R1 $[+0.04,+2.06]$), contradicting [~/agent-tools/cevcpaper/exp_readmes.txt]() and L325.

2) **Numeric errors**
Matched 11 numbers in [~/agent-tools/cevcpaper/numbers.json]() and `exp_readmes.txt`: Astra ($0.76,-0.087$), Opus ($0.81,+0.091$), DeepSeek ($0.63,-0.450$), H1 ($7$), Humicroedit ($76\%,84\%$), pooled ($+32.4,+28.6$), $<0$ cells ($18/28;5$ CIs $>0$), Part D R1 ($+4.48,+3.71$, total variation distance (TVD) $+2.19$), Exp 93 ($3/9,1/9$; H3 $[-0.53,+0.57]$), H2 ($8/9,7/9$). Mismatches: (a) L170 vs README L135: Exp 93 used $k/1000$ $p$-values (no $+1$ floor); (b) L187 vs README L184: TVD/nRPS ratio $1/7$–$1/2$ vs $1/3$–$1/7$ (incompatible units); (c) L243 vs README L31, L53: Measuring Hate Speech (MHS) averaged $88.7$ labels (min $81$, not $100$); POPQUORN 92 A02 has $9{,}994/10{,}000$ draws; (d) L259 vs L369: Humicroedit H3 Pearson CI $[-1.02,+0.40]$ breaches $\pm 1$; (e) L375 vs README L264: SBIC `100.0%` rounds `99.996%`; (f) L243, L366–382: 3-class DynaSent differs in Tables 2 vs 6 ($+6.78$ vs $+6.68$, stream shift in `97_posthoc_dynasent_cramers_v_selector_and_four_way_brier_check_start_14Dec2026`); Table 4 Col. 4 omits 3 bold cells.

3) **Theory**
In `90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026` ([~/judges-dont-need-psychometrics-or-corr/experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/SelectionSC/Basic.lean](), [~/judges-dont-need-psychometrics-or-corr/experiments/90_selection_sample_complexity_corr_vs_proper_vs_corr_recal_toy_theory_scaling_start_07Dec2026/lean/SelectionSC/Hoeffding.lean]()) and `95_lean_finite_n_regret_bound_raw_proper_selection_exp90_followup_start_14Dec2026`: `label_corr_same_order` (L127) proves only $0<s\Rightarrow(sr_2<sr_1\leftrightarrow r_2<r_1)$; Prop 2 (L138) omits monotone recalibration in Lean; L46/L83 overstate Lean coverage of `[P]` Remark 1 and Prop 4's `[P]` integral/unlinked hypothesis. Math bugs: finite-$M$ label noise does **not** scale sample correlations uniformly (population only, $\mathbb{E}[Y\mid X,q(X)]=p^*(X)$); unconstrained ordinary least squares (OLS) orders by $\rho^2$ ($b<0$ allowed) whereas Pearson selector AP uses signed $\rho$; Prop 2's `qAff` and `qMono` tie at monotone risk $0$; Prop 3 omits $N,w,\Delta>0,\delta\in(0,1]$ (zero-division).

4) **Related work**
Guo et al. (2017, *On Calibration of Modern Neural Networks*, L311) assess calibration via improper Expected Calibration Error (ECE), not Brier/nRPS; Cronbach & Meehl (1955, *Construct Validity in Psychological Tests*, L313) critiqued criterion validity; L174 cites Hossain et al. (2019) for SemEval-2020 Task 7 (L340; Hossain et al., 2020). Missing: Murphy (1973, *A New Vector Partition of the Probability Score*) and Murphy (1988, *Skill Scores Based on the Mean Square Error and Their Relationships to the Correlation Coefficient*) for Prop 1's mean squared error (MSE) skill/$\rho^2$ identity (uncited, L311); Baan et al. (2022, *Stop Measuring Calibration When Humans Disagree*); Kadavath et al. (2022) / Tian et al. (2023); Angelopoulos et al. (2023, *Prediction-Powered Inference*).

5) **Structure and clarity**
Exp 92/93's 5 frontier judges (`GLM-5.3` unnamed), elicitation, and prompts/rubrics are omitted; `H5` (L239) and H2's agreement metric/denominators (L172) are undefined; `B2` (L165) is unreported; Appendix A's $10^{-6}$ floor omits renormalization; Appendix B's table (Portable Document Format (PDF) p. 13) lacks caption/number.

**MUST-FIX:** (1) Fix Prop 1–3 math and `[L]`/`[P]` labels; (2) narrow Title/H3 claims, mark Exp 94 amended, report Exp 96 $n=25$ Pearson ($2/4$); (3) fix 6 numeric/table mismatches and specify judges, prompts, `H5`/`B2`, H2; (4) cite Murphy (1973, 1988), Baan et al. (2022), Hossain et al. (2020); fix Guo/Cronbach claims.

**Verdict:** **GO-AFTER-FIXES**

- `[p 8/10]` Fix Section 2 math and Lean labels.
- `[p 7/10]` Fix overclaims, Table 1, and numeric/table mismatches.
- `[p 6/10]` Add missing specs and citations.

**TLDR-end:** [cevcpaper: TMLR review] **GO-AFTER-FIXES**: fix Prop 1–3 math/Lean labels, recalibration/preregistration overclaims, 6 numeric/table mismatches, missing specs, and Murphy (1973, 1988)/Baan et al. (2022) citations.
