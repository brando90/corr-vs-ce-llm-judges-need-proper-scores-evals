# Experiment 90: selection sample complexity of correlation, raw proper score, and correlation-then-recalibrate

**Status:** complete 12-07-2026 (America/Los_Angeles). Pre-registered ([`PROTOCOL.md`](PROTOCOL.md), commit `e8fec4f`, pushed before any empirical run). Box CPU only; frozen forecasts; no model calls; **API spend $0** (nothing added to the shared $2,000 ceiling). Claimed in `brando90/agent-sync` `assistants/experiment-claims.md` (commit `0b40f4e`). Results: [`results.md`](results.md). Reading guide: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md).

**TLDR:** Correlation, a raw proper score, and correlation-then-recalibrate are three rulers for choosing a judge, and each is consistent for a different deployment target. A new toy example (Lean-checked, exact fractions) has three judges that the three rulers rank in three different orders. In the same toy, correlation needs about four times more labels than the proper score to find its own best judge. On five public multi-annotator sets and on VeriBench `R_v1` with 59 cert-judge configurations, the proper-score ruler (and especially CE) reaches low regret with far fewer labeled items than correlation when the judge is deployed as is; on DICES, correlation's regret stays above 2 points even with the whole pool labeled. When judges are recalibrated after selection, correlation-then-recalibrate is never significantly better than proper-then-recalibrate and is significantly worse on DICES-990; Experiment 59's 20/20 result does not recur against this comparator. Regret versus N looks like exponential approach on these five-judge pools, not a scaling law; the $N^{-1}$ regime predicted for many near-tied judges could not be tested on R_v1's 72 items.

## The note this experiment answers

Brando's 11-27-2026 notebook, Day 5: "Corr vs CE: +1 ex. to the synthetic/toy examples; → theoretical derivation; → empirics & sample complexity, N; ≈ scaling laws."

**Plain-language reading.** Add one more small worked example where correlation and cross-entropy (or any proper score) disagree about which judge is better. Then derive when and by how much they disagree, and how many labeled items each needs before it reliably picks the right judge. Then measure that number of items on real human-rating data, and check whether the error falls off with N like a scaling law. The repository already measures how many labels a judge needs to be trained or calibrated (Experiments 28, 31, 79, 80, 87). This experiment measures how many labels are needed to choose between judges, which only Experiment 59 (and 81) had touched, at up to 200 single ratings with five judges and one target.

## What is here

| Path | What |
|---|---|
| `lean/SelectionSC/Basic.lean` | Brier decomposition and gap, affine-recalibration optimum $V_p(1-\rho^2)$ (finite-sample moment identity, completing the square, OLS attains it), Pearson orders judges as affine-recalibrated risk, the toy example in exact rationals |
| `lean/SelectionSC/Hoeffding.lean` | wrong-pick probability of the raw-proper-score ruler $\le \exp(-2N\Delta^2/w^2)$ (Mathlib Hoeffding), closed form, and the N needed for error $\delta$ |
| `scripts/toy_exact.py`, `scripts/theory_numerics.py` | exact-fraction toy, numeric checks of every theorem, toy sample complexity, scaling-heuristic integrals |
| `scripts/data90.py`, `scripts/lib90.py`, `scripts/run_sweep.py` | data, rulers, targets, recalibrators; the N x k sweep with item-clustered bootstrap |
| `scripts/pairwise_theory.py` | H4: Hoeffding bound and normal approximation against simulation for every judge pair |
| `scripts/summarize.py`, `scripts/make_figures.py`, `scripts/qa_recompute.py` | tables, decisions, scaling fits, figures, independent recomputation |
| `results/` | `tables.md`, `summary.json`, `sweep_reps.npz` (per-replicate cell means), pairwise and theory JSON, toy JSON, QA JSON |

## Theorem statements and Lean status

All Lean 4.36.0 with Mathlib (`lake build` clean; `#print axioms` lists only `propext`, `Classical.choice`, `Quot.sound` for all 16; logs in `lean/`).

| Statement | Lean name | Status |
|---|---|---|
| $E_{Y\sim\mathrm{Bern}(p)}(q-Y)^2 = p(1-p) + (q-p)^2$; the Brier gap between two judges is the gap in squared distance to $p^*$ | `ebrier_decomp`, `ebrier_gap` | Lean-checked |
| average of $(a + bq_i - p_i)^2$ equals $(a+b\bar q-\bar p)^2 + b^2V_q - 2bC + V_p$ | `affRisk_eq_avg` | Lean-checked |
| for every $a, b$ this is $\ge V_p - C^2/V_q = V_p(1-\rho^2)$, with equality at least squares | `affRisk_ge`, `affRisk_ols`, `recal_excess_rho` | Lean-checked |
| larger $\rho^2$ with $p^*$ means strictly smaller best-affine excess; a common positive factor (label noise) does not change the order | `pearson_orders_recal`, `label_corr_same_order` | Lean-checked |
| toy values and the three disagreeing orders; `qMono` and `p*` strictly increasing (so monotone recalibration makes `qMono` Bayes); `qCal` is calibrated | `toy_raw`, `toy_rho2`, `toy_aff`, `toy_mono_recal`, `toy_orders` | Lean-checked |
| independent bounded per-item loss gaps with mean $\Delta \ge 0$: $P(\sum_i D_i \le 0) \le \exp(-(N\Delta)^2/(2N((b-a)/2)^2)) = \exp(-2N\Delta^2/w^2)$ | `wrong_pick_hoeffding`, `hoeffding_closed_form` | Lean-checked |
| $N \ge w^2\log(1/\delta)/(2\Delta^2) \Rightarrow$ bound $\le \delta$ | `n_for_delta` | Lean-checked |
| pairwise regret $\approx f(0)\sigma^2/(4N)$, $P(\text{wrong}) \approx f(0)\sigma/\sqrt{2\pi N}$ for gap densities positive at 0 | — | numerically checked, Lean pending |
| the same ordering result for non-affine recalibrators (multinomial logit, ordinal logit) | — | not claimed; measured empirically |

## Relation to other experiments

- Extends Experiment 59 (Pearson-then-calibrate vs cross-validated proper selection, five judges, $n \le 200$) to a second target (raw deployment), CE as a ruler, a ratings-per-item axis, a 59-judge pool, and a Lean explanation of why correlation is the right ruler for the affine-recalibrated target. Consistent with Experiment 59's sensitivity arm (raw proper selection best or tied) and with Experiment 81.
- Complements Experiments 28, 31, 79, 80 and 87, which measure fitting curves, not selection curves.
- `brando90/correlation-is-not-trust` Experiment 09 compares argmax human correlation with formal-property selection on the same cert-judge Experiment 39 configurations. That experiment's target is formal properties; this one's is human proper risk, so there is no duplication. Nothing here is a downstream-regret experiment of the kind that repository plans.

## Proposed paragraph for the ICML memo (not inserted; for Brando to decide)

> *Choosing a judge needs fewer labels with a proper score.* Correlation, a raw proper score and correlation-then-recalibrate are each consistent for a different deployment target. Pearson orders judges exactly by their best-affine-recalibrated Brier risk, $V_p(1-\rho^2)$ (Lean-checked), while the raw score orders them by their risk as deployed. A three-judge toy example shows all three orders disagreeing. In that toy, correlation needs about 256 labels to find its own best judge with 97.5% reliability, against about 64 for the Brier score (Hoeffding guarantees 5% error at about 206). On five public multi-annotator sets and VeriBench, selecting by the raw proper score cuts deployed-as-is regret relative to correlation, by 6 to 11 points of skill at 64 labeled items on DICES. After recalibration the two rulers are statistically tied, except on DICES-990, where proper-score selection is better by 0.48 to 0.75 points. One rating on each of more items beats several ratings on fewer items at a fixed budget. (Experiment 90.)

## Rerun

```
export RV1_ITEMS=/path/to/veribench/experiments/100_karpathy_recipe_tc_judge_search_human_train_val_test/inputs/items.jsonl  # private repo; SHA-256 checked
export CERTJUDGE_ROOT=/path/to/cert-judge   # public, commit 11ab48e4
# frozen bundle: experiments/39_*/data/processed (see Experiment 57 README)
python scripts/toy_exact.py && python scripts/theory_numerics.py
python scripts/run_sweep.py --workers 6        # about 9 minutes on 6 cores
python scripts/pairwise_theory.py
python scripts/summarize.py && python scripts/make_figures.py && python scripts/qa_recompute.py
python -m pytest tests -q
cd lean && lake build && lake env lean Axioms.lean
```

The `R_v1` ratings file is in a private repository and is not copied here; only aggregate results are.
