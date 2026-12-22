# Round 7b Mid QA — Reviewer 2 (Google Gemini Neon High, Read-Only)

**Verdict:** **`VERDICT: GO`** (`0` Critical, `0` Major, `4` non-blocking Minor polish items).

## Verified Passes
- **Exp 113A (`results/exp113a_results.json`):** `T=198`, `N=594`, `1,782` votes, `6/6` usable (`5/6` at `594/594`, Opus `576/594 = 97.0%`), `6/6 >` base rate (`+25.89` to `+37.17` sp), dominance `7.4%`, `CONFIRMED`. Primary `n=100` (`+4.42/+2.77` sp, `p_Holm=0.0040`, CE `+0.073/+0.045`), recalibrated `H113-recal` (`+3.78/+1.18` sp, `p_Holm=0.0040/0.0060`), `val_skill>0` (`+4.37/+2.75` sp, `0.02%` fb), `ignore-GramE` (`+5.11/+2.62` sp), `unanimous` (`+2.93/+1.35` sp), and downstream (`mean_fact_mae` `+2.20/+1.37` pp, honest negative `pass_rate_mae` `-1.37/-0.81` pp, `top1_article_acc` `-0.85/-0.62` pp, `aurc` `+0.47/+0.26` pp) all match JSON exactly across `results.md`, `RESULTS_EXP113_12-22-2026.md`, and ICML 2027 LaTeX. `REGISTRATION.json` pins 40-hex `fe72b3e0ad062e9a237b50e6d8b60242b28561dd` with SHA-256 entries for all 5 `REQUIRED_FROZEN_FILES`.
- **Exp 113B (`results/exp113b_hs2_recal_downstream.json`):** Explicitly labeled `POST HOC` everywhere; all Frontier-5 and Frontier-6 values/CIs match JSON exactly.
- **Exp 101e (`meta_analysis_22sets_sensitivity.json`):** `unseen_19` (`+12.43/+8.57` sp, `p_HKSJ=0.0064/0.0213`, `0/19` CIs `<0`) and `all_22` (`+12.20/+8.17` sp, `p_HKSJ=0.0028/0.0127`) match `B_overnight_appendix.tex` exactly.
- **Exp 109 post-Round-7a hardening:** `REQUIRED_FROZEN_FILES` (14 files incl. `pilot/token_stats.json`) enforced fail-closed in `exp109_lib.py`; 7-judge `verify_pilot_provenance` and required `--pilot-results`/`--pilot-forecasts`/`--registration-commit` enforced fail-closed in `run_exp109.py`; `POINTER_COMMIT` vs `REG_COMMIT` 2-step freeze separation enforced in `pilot/launch109.sh`.

## Minor Polish Notes
1. `results.md` line 26 `Secondary n = 200` -> `Secondary n <= 200` (fixed).
2. `RESULTS_EXP113_12-22-2026.md` exact HelpSteer2 recalibration shrinkage is `82.5%` (Sp) / `88.4%` (Pe) on Frontier-5 (`84.2%` / `92.1%` on Frontier-6) (fixed).
3. `run_exp109.py` `--pilot-forecasts` help string updated from optional to required for confirmatory analysis (fixed).
4. Non-blocking notes: `01_intro.tex` `tab:status` summarizes preregistered `113A` (with post hoc `113B` detailed in `04b_stress_tests.tex` and `tab:exp113`); `launch109.sh` `-I` assumes `numpy`/`scipy` inside `$WORK98/venv` (fails closed if absent).
