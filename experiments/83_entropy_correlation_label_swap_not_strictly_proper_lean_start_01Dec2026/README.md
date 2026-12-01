# Experiment 83: entropy correlation does not identify the human label distribution (Lean 4 + numerics + ChaosNLI-SNLI)

**Status:** complete 12-01-2026 (America/Los_Angeles). Pre-registered in [PROTOCOL.md](PROTOCOL.md) (commit `7790e18`, committed before the scripts and results). CPU only, no model calls, \$0 spend.

> **Note 12-01-2026 (mid QA).** Corrections to the exploratory H3 count, the A7 witness, the scope of "a forecast and its swap both score 1" (truthful forecast only), the pre-registration wording and the bundle hash are in [AMENDMENT_12-01-2026.md](AMENDMENT_12-01-2026.md). `PROTOCOL.md`, the Lean sources, the scripts and the stored results are unchanged.

**Question.** Plank (EMNLP 2022, Section 4) lists *entropy correlation* (Uma et al., 2020: Pearson correlation across items between the entropy of the human soft label and the entropy of the model prediction) next to cross-entropy and KL / Jensen–Shannon divergence as soft evaluation metrics. Is entropy correlation a valid ruler for a forecast of the human label distribution?

**Answer.** No. It cannot tell a forecast from the same forecast with its labels permuted.

- **Lean-checked** (`lean/EntropyCorr/Basic.lean`, Lean 4.36.0, Mathlib `fc4f59e5`, zero `sorry`, `#print axioms` = `propext`, `Classical.choice`, `Quot.sound` only; outputs in `lean/build_output_01Dec2026.txt`, `lean/axioms_output_01Dec2026.txt`):
  - `entropy_comp_perm`, `entCorrK_perm`: on any finite label set, per-item label permutations leave Shannon entropy and hence entropy correlation unchanged.
  - `entCorr_truth_eq_swap_eq_one`: binary labels, real numbers, $`n`$ items. If the human entropies $`H(p_{i})`$ are **not all equal**, the truthful forecast $`p`$ and the swapped forecast $`1 - p`$ both have entropy correlation exactly 1.
  - `entCorr_const_zero`: if the human entropies are constant, the variance is 0 and the correlation is undefined (Lean's `x / 0 = 0` convention), so the non-constant hypothesis is needed.
  - `brier_swap_gap`, `brier_swap_strict`: expected Brier score of $`1 - p_{i}`$ minus that of $`p_{i}`$ is $`(1 - 2p_{i})^{2}`$ (one-coordinate Brier), so the swap is strictly worse whenever some $`p_{i} \neq 1/2`$.
  - `logloss_swap_gap_pos`, `logloss_swap_strict`: for $`0 < p_{i} < 1`$ the expected log-loss gap is $`(2p_{i} - 1)(\log p_{i} - \log(1 - p_{i})) > 0`$ when $`p_{i} \neq 1/2`$.
  - `swap_mode_is_minority`: on items with $`p_{i} \neq 1/2`$ the swapped forecast's mode is the human minority label.
  - `instance_half_ninetenths`: concrete instance $`p = (1/2, 9/10)`$ where every hypothesis holds.
- **Numerics** (`scripts/numeric_checks.py`, 16/16 PASS, byte-identical reruns, `results/numeric_checks_output.txt`): the same claims on random instances, K-class permutations for $`K \in \lbrace 3, 4, 6 \rbrace`$, exact-fraction Brier gaps, a forecast whose entropies are a positive affine function of the human entropies (entropy correlation 1; the original construction's $`\max_{i} |q_{i} - p_{i}| = 0.882`$ also swaps labels, and a same-side version has 0.31 to 0.33, see the amendment), and three claimed-false statements refuted.
- **Exploratory, synthetic law, numerics only** (`scripts/finite_d_exploratory.py`, `results/finite_d_exploratory_output.txt`): when entropy correlation is computed against plug-in entropies from $`d`$ human labels per item, a non-truthful forecast (entropies matched to $`\mathbb{E}[\hat H_{i}]`$) has *higher* expected entropy correlation than the truthful forecast at $`d = 2, 3, 5, 10`$ (differences $`+0.0006`$ to $`+0.0025`$, each beyond 2 Monte Carlo standard errors; 30 items, $`p_{i} \sim \mathrm{Beta}(0.7, 0.7)`$, 20,000 replicates). So with few labels it is not even weakly proper on this law. Small effect, one law; not a general theorem.
- **Real data** (`scripts/run_exp83_real.py`, [results/real_summary.md](results/real_summary.md)): 600 ChaosNLI-SNLI items, 100 ratings each split 1 / 49 / 50, five frozen frontier judges plus the 49-rating oracle. H1 PASS: relabeled forecasts have the same entropy correlation (max difference $`2.2 \times 10^{-16}`$). H2 PASS: all 24 relabeled-minus-base differences in panel Brier and panel log loss are positive with 95% intervals excluding 0 (Holm over 24). For example, the oracle's panel Brier rises from 0.358 to 1.440 under label reversal (+1.08 [+1.04, +1.12]) and its top-1 agreement with the reference majority falls from 0.927 to 0.003, at unchanged entropy correlation 0.850. Exploratory H3: across 18 forecasters, Kendall's tau-b between entropy correlation and (minus) panel Brier is 0.007 after a tolerance-based recount (the stored 0.027 mixed tie conventions; see the amendment), and 0.60 among the five honest judges. Descriptively, among the five honest judges entropy correlation ranks gpt-6-astra first (0.639), while panel Brier ranks claude-opus-5-5 first (0.400 vs 0.439); this ordering difference is not tested and is not a demonstrated reversal (see the amendment).

**Scope and wording.** "Improper" needs care. In the population setting (true human entropies), the truthful forecast attains the maximum entropy correlation of 1, so it is never beaten; the defect is that the maximum is not unique (not strictly proper; does not identify $`p`$), and with few labels per item the truthful forecast can be beaten (exploratory result above). Entropy correlation was proposed as a soft metric for whether a model's uncertainty tracks human uncertainty (Uma et al., 2020, Sec. 4), and it does measure that; it is not a score for the distribution.

**Definition variants.** Uma et al. (HCOMP 2020, Sec. 4) use *normalized* entropy ($`H / \log K`$), a positive rescaling that leaves Pearson correlation unchanged, and their text describes averaging the correlation across items; Plank (2022) describes a Pearson correlation between instance-level entropies, the form used here. Every variant that depends on the forecast only through per-item entropies inherits the permutation blindness (`entropy_comp_perm`).

**Reading guide:** [HOW_TO_READ_RESULTS.md](HOW_TO_READ_RESULTS.md). **Results file:** [results.md](results.md).

**Reproduce.**

```bash
python experiments/83_*/scripts/numeric_checks.py
python experiments/83_*/scripts/finite_d_exploratory.py
python experiments/83_*/scripts/run_exp83_real.py      # needs the frozen Experiment 39 bundle (Experiment 57 README)
python -m pytest -q experiments/83_*/tests/
cd experiments/83_*/lean && lake exe cache get && lake build && lake env lean Axioms.lean
```
