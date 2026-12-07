# Codex gpt-6.2-astra (ultra) mega QA of aafdfea, 28 Nov 2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/notes/qa_codex_vals_astra62_ultra_28Nov2026c.md>

**TLDR:** The third Codex review of the paper (model gpt-6.2-astra, reasoning effort ultra) ran on commit aafdfea and returned thirteen findings (three that block submission, nine to fix, one that blocks sharing the clone as an anonymous artifact). Twelve were applied or tested; finding 13 (names and private links in tracked files) is Brando's decision. The report text is saved below byte for byte.

## Provenance

- Run: 2026-11-28 19:20:59Z to 19:32:08Z (11:20 to 11:32 PST, 11 min 9 s). Requested by Brando at 11:07 PST ("fable 5.2 max and codexd vals astra 6.2 ultra for the mega qa").
- Command: `codex -m gpt-6.2-astra -c model_reasoning_effort=ultra -s workspace-write`, run on Brando's Mac against a single-commit clone of origin/main at aafdfea. The sandbox was `workspace-write`, a deliberate deviation from the `codexd` alias (full access): the review only had to write under `/tmp`. The clone was clean at the end of the run.
- Prompt: sha256 prefix `17ee87d6c1f5ff88` (kept on the Mac as `~/_codex_review_28Nov2026c/prompt.md`; not committed, because it contains the advisor's message).
- Report on the Mac: `~/_codex_review_28Nov2026c/report.md`, 21,226 bytes, 107 lines, sha256 `08a31e7c5f4fff2d48725d3111e94273340827f62775817148859a4bea6c5301`. The block at the end of this note is that file, byte for byte (the sha256 of the text between the two markers equals the value above).
- Supporting files (only on the Mac, in `/tmp/aafdfea-review.moE5oU/`, which the system may clear; first 16 hex digits of sha256, bytes): `sources.md` b5179f0760c67e99 (12,358; the 22-claim and sentence-by-sentence source ledger), `numbers.md` 97553a6df89e5979 (16,619), `math.md` 9b37761e2f6db010 (15,463), `editorial.md` 4c3811b054c21db8 (9,824), `abstract.txt` b0c63f83108d664b (1,418; the 202-word abstract edit), `check_inner_folds.py` 4ae4beed072b243e (1,613) with `inner_folds.txt` e91889dff39c8fd2 (403), `math-instances.py` fbc43a99807cb7ec (1,928) with `math-instances.txt` d2d33f35df4d6ba4 (353), `build.log` 2b5db220c931d6bc (143,744). The two results that matter most were reproduced independently in this repository: the SNLI inner-fold overlap (Experiment 62) and the two counterexamples (Experiment 63).
- Usage meter: the weekly Codex usage was not readable from the Mac, so the 80% weekly ceiling could not be checked for this run.
- Not machine-checked by Codex: it read the Lean statements but did not compile them. They were compiled in this session (29 of 30 files rc=0; Experiment 18's `CEvsCorr.lean`, written for Lean 4.22.0, fails under 4.36.0 and is frozen; see `lean_recompile_28Nov2026.md`).

## Disposition of the thirteen findings (this repository's decisions)

| # | Finding in one line | Disposition | Where |
|---|---|---|---|
| 1 | Elangovan and Li also report agreement, so 24 of 49 should be 26 of 49 | Applied | Experiment 43 amendment layer `amendment_11-28-2026.py` adds code A to both records (frozen `papers.py` untouched; tallies saved before and after); paper 11:54-55, 78, 80 and the Point 1 note (53%, five of the six distribution-aware papers) |
| 2 | "Item-level proper score against human ratings" overstates the six | Applied | Paper now says six of 49 met the broad code, five an item-level score, four against human ratings, and 43 did not meet the broad code. The frozen `strict_tally.py:21` still prints "Sec. 3.1"; the Experiment 54 README note carries the correction to Sec. 3.2 |
| 3 | Two ratings estimate the oracle risk through agreement only for Brier, not RPS | Applied | 4:33 states both pair identities and the one-rating non-identification; 4:30 qualifies "any number" with counts fixed independently of the test ratings. Lean: `MegaQA.pair_estimator_brier`, `pair_estimator_rps_three` (K=3), `no_unbiased_estimator_one_rating` (two categories), `rps_agreement_counterexample`; the general-K identity is numerics only (Experiment 63, N2). Lines 2:23 and 7:23 were checked and left as written, because they no longer mention agreement probability |
| 4 | Experiment 59 shares SNLI images across inner folds | Applied and tested | Disclosed in the supplement; Experiment 62 reran SNLI path B with image-grouped inner folds. Images were shared in 20, 69, 157 and 200 of 200 draws at 25, 50, 100 and 200 labels (the same counts as Codex's replay); path B regret rose to +0.0126 at 25 labels (interval -0.0002 to +0.0251) and stayed at or below 0.0006 elsewhere; the sign of path A minus path B is unchanged; paper statuses unchanged |
| 5 | "Not preregistered", "on the same judges", "significantly" for unadjusted intervals, regret undefined | Applied | Introduction (path C is a sensitivity path that the protocol specified without a preregistered decision; 80 transfers on the five judges and 2 on G-Eval GPT-4); Discussion 7:11-12 (intervals, not "significantly"); regret defined and reported times 100 in 13:66-69 |
| 6 | A smaller calibration gain is not "better calibrated"; held-out agreement is not "mechanical" | Applied | 9c and 13:45 reworded; 13:58 says the unpenalized intercept matches the label shares of the training folds at convergence and reports the held-out agreement (about 0.1 points) as an observation |
| 7 | Li et al. votes are from a teacher model; "median or majority"; their A.7 code uses another base | Applied | Abstract and introduction name the teacher votes; "median or modal" in 2:15 and 11:91; reading note edited on 11-28-2026 (clipped-log identification, 0.246276 against 0.395605, plain SFT, Fig. 3 values) |
| 8 | The affine-refit identity loses the sign; Lean labels exceed declarations | Applied | Squared correlation stated; 9b:17 reworded; hypothesis "item means differ and within-item variance is positive on average" in abstract and Conclusion; README and `LEAN_TODO.md` line 32 narrowed (finite mean-readout ties and per-item Brier/RPS propriety Lean-checked; averaging argued; log score cited) |
| 9 | Accuracy against a finite panel's majority need not favor the true mode | Applied | `MegaQA.panel_majority_counterexample` (two votes, P(1)=3/5, ties to 0: the panel picks 1 with probability 9/25); paper 11:176, README and `LEAN_TODO.md` row 18 distinguish an individual rating from a panel majority |
| 10 | Notes and READMEs still carry the circular head comparison and the novelty sentence | Applied | READMEs of Experiments 41, 47, 51; Point 1 note (dated note, line 21 and line 15); 9c:105; Experiment 36 `SANMI_PITCH.md` and `RESULTS_SUMMARY.md` ("We apply established scoring rules to judge validation") |
| 11 | "9 to 24%" hides the uniform replacement of invalid outputs; 13:99 includes Experiment 60 | Applied, one choice | Introduction and supplement give 8.6% to 24.0% with the uniform-forecast rule (invalid outputs 0, 2, 7, 0 and 21 of 350); the abstract keeps "at most 24%" and 33%, which are true under both conventions (23.9% over valid outputs only; 32.7%); 13:99 rewritten |
| 12 | Experiment 53 table: unescaped pipe shifts columns; "<0.001" overstated | Applied | `make_tables.py` and `skill_tables.md` (view "name K=#"; 21 of 32 Holm p-values print as 0* with a caption on the 2,000-draw floor of about 0.016). The same fix was made for Experiment 47. The same pipe defect remains in six other frozen generated tables (Experiments 41 three files, 47 `skill_terms_tables.md`, 50, 51): awaiting Brando's go |
| 13 | Coauthor line and private Google links in a package meant to be anonymous | Not applied: Brando's decision | Paper-folder `README.md:5,30`, `docs/prompts/claude_code_paper1_prompt_corrected_27Nov2026.md:47-59`, `experiments/04_*/SOURCES.md:11`. The 11-20-2026 deadline passed and nothing was submitted; the repository is public as it stands |

Also not adopted: the 202-word abstract edit (the abstract is 258 words by `python3 docs/notes/abstract_wordcount_28Nov2026.py`; length is Brando's call), and the 2.5 pt padding fix for the 5.33 pt overfull box in the arXiv audit table (cosmetic).

## Report text, verbatim

<!-- BEGIN VERBATIM REPORT -->
## TOP 10

1. Both advisor-named papers were miscoded. Correcting their agreement codes changes **24/49 to 26/49**. See **1**.
2. The audit calls six studies item-level human evaluations, although one pools items and another uses teacher votes. See **2**.
3. The checklist gives the wrong paired-rating estimator for ordinal scores and overstates what its Lean witness establishes. See **3**.
4. Experiment 59 shared SNLI images across inner validation folds in **200/200** draws at the largest budget. See **4**.
5. The introduction calls the favorable raw-proper-score comparator unregistered. It was specified in the protocol. See **5**.
6. The paper interprets a smaller fitted calibration gain as better calibration and training-fold balance as a held-out guarantee. See **6**.
7. The abstract obscures who voted in Li et al. The reading note also overstates what their clipped-log reward identifies. See **7**.
8. The introduction’s affine-error identity loses the sign of Pearson correlation. Several Lean labels exceed their declarations. See **8**.
9. Accuracy against a finite panel’s majority need not favor the true single-rater distribution. See **9**.
10. Both advisor warnings still surface in repository notes or READMEs, despite their removal from the manuscript headline. See **10**.

## PROBLEMS

Paper numbers below identify the corresponding `.tex` files in the workshop directory. `E59`, for example, means `experiments/59_*/`. `N` means `docs/notes/elangovan_li_summary_27Nov2026.md`. **NEW** means absent from the specified previous Codex report.

1. **Blocks submission · NEW.** `11:54–55,78,80` promises “every family it reports for judge-versus-human validation” and says “$24$ report agreement or accuracy.” `E43/papers.py:49,53` codes Elangovan `P,C,K` and Li `P`. Elangovan reports human–judge percentage agreement in Tables 1, 3 and 10. Li reports agreement with three human experts’ majority in §5.3, Table 3. I recounted the rows with only these two changes. **Fix:** “26 of 49 (53%) report agreement or accuracy, including five of the six distribution-aware papers.” Add `A` to both records and regenerate the tables.

2. **Blocks submission · previous finding 9 persists.** `2:21` and `11:54–56,60,67,172` still say “item-level proper score or divergence against human ratings.” The caveat at `11:56` contradicts the table heading. **Fix:** “Six of 49 records met our broad distributional-comparison code. Five used an item-level score, including Li’s teacher-vote evaluation. Four used an item-level score against human ratings under the remaining classifications.” Name the complement **43 without the broad code**. The latter two counts accept the repository’s coding of the four other works. `E54/strict_tally.py:21` also still prints “Sec. 3.1 Eq. 1-2.” Replace with “§3.2, Eqs. 1–2.”

3. **Blocks submission · previous finding 7, NEW estimator error.** `4:33` says two ratings estimate oracle risk “through their agreement probability.” This works for normalized Brier. On three ordered labels the equiprobable laws on `{0,1}` and `{0,2}` both give exact-label agreement ½, but their normalized ranked probability score (RPS) oracle risks are ⅛ and ¼. `E53/lean/UncertaintyTerm.lean:57–62` equates pooled label marginals, not the joint laws of the observed item and label. **Replace `4:33`, `2:23` and checklist `7:23` with:** “One rating per item estimates a fixed judge’s expected loss without bias. With unrestricted item laws, it gives no uniformly unbiased estimate of mean itemwise Brier or RPS oracle risk. Independent pairs on a representative sample of items suffice: use half the disagreement indicator for normalized Brier and half the normalized absolute label difference for RPS.” At `4:30` qualify “any number” with “positive counts fixed independently of the test ratings.”

4. **Should fix · NEW.** `13:65` says “three-fold cross-validated calibrated proper risk.” `E59/scripts/run_exp59.py:49–70` groups the outer split by image but assigns inner folds by item. I replayed the split indices against committed identifiers and matched every saved SNLI pool size. At budgets 25, 50, 100 and 200, an image appeared in multiple inner folds in **20, 69, 157 and 200 of 200 draws**, respectively. The outer test remained image-disjoint. **Fix:** “SNLI inner folds could share images between calibrator fitting and validation. The reported regret evaluates that selector on image-disjoint outer test sets.” The effect on regret requires a grouped-inner-fold sensitivity run. [Replay code](/tmp/aafdfea-review.moE5oU/check_inner_folds.py) · [Counts](/tmp/aafdfea-review.moE5oU/inner_folds.txt)

5. **Should fix · NEW registration and panel errors; interval issue partly known.** `2:24` says “a sensitivity run that was not preregistered.” `E59/PROTOCOL.md:28` explicitly specifies path C. **Fix:** “In a prespecified sensitivity analysis, selection by raw proper score had lower regret than Pearson selection in all eight DICES cells.” All eight paired intervals exclude zero. The same introduction sentence’s “On the same judges” also sweeps in two transfers on a sixth judge. Write “80 transfers on the five frontier judges and two rubric transfers on G-Eval GPT-4.” At `7:11–12`, replace “$17$ significantly” and “$9$ significantly” with “17 [respectively nine] unadjusted paired 95% intervals over repeated splits of these fixed datasets excluded zero.” Define regret as excess calibrated test loss over the best of the five candidates fitted on the same labels, divided by base-rate loss. `13:66–69` reports **100 times** that ratio.

6. **Should fix · previous finding 5 persists; NEW held-out claim.** `9c:111` and `13:45` say “a lower estimated calibration gain means a better-calibrated raw judge.” A restricted map can miss severe miscalibration. **Fix:** “A smaller gain means that this fitted map reduced held-out risk less.” `13:58` calls the held-out rate agreement “mechanical.” The intercept’s fitting equation applies to training observations (`src/judge_scores/judge_scores/calibration.py:42–47,65–68`). **Fix:** “The intercept matches count-weighted training shares at convergence. On these held-out folds, calibrated event rates were within about 0.1 percentage points of observed rates.” For `1:23` and `7:16,22`, say “Report base-rate loss, estimated calibration gain and calibrated skill, identifying the map used to estimate calibration error and resolution.”

7. **Should fix · NEW.** `1:9`, “squared error to per-item vote means,” immediately follows the definition of a human-pool target. **Fix:** “Li et al. score a pairwise preference probability against the fraction of ten persona-conditioned Gemini-2.5-Flash votes favoring one response.” Elangovan is credited accurately at the level of their equation. At `2:15` and `11:91`, change “median or majority” to “median or mode.” At `11:91` distinguish their bin-size-weighted base-2 divergence from their Appendix A.7 implementation, which averages square-root distances in natural-log units. Their worked data give **0.2463 versus 0.3956**. At `N:39`, replace “the maximizer reports” with “under realizability, Brier identifies the raw probability and clipped log identifies the clipped probability almost surely.” Distinct raw reports in a clipping tail earn identical rewards.

8. **Should fix · partly NEW.** `2:22`, “Correlation is a function of the error of the best affine refit,” is false: \(Y=S\) and \(Y=-S\) both have zero refit error and opposite correlations. **Fix:** “With positive variances, squared Pearson correlation equals one minus optimally affine-refitted mean squared error divided by rating variance.” At `9b:17`, “while inflating” should be “while potentially increasing or decreasing.” At `1:17` and `7:14`, replace “ratings vary between and within items” with “item means differ and within-item variance is positive on average.” Different distributions can share a mean, making the mean-readout correlation undefined. `README.md:7` and `docs/LEAN_TODO.md:32` also group “every strictly proper score” under formal verification. **Fix:** “Finite mean-readout ties and per-item Brier/RPS propriety are formalized. Population averaging is argued, and log-score propriety is cited.” [Declaration-by-declaration audit](/tmp/aafdfea-review.moE5oU/math.md)

9. **Should fix · NEW.** `11:176`, `README.md:11` and `docs/LEAN_TODO.md:18` say “accuracy against the majority label is proper but not strictly proper.” For two independent votes with \(P(1)=3/5\) and ties assigned to 0, the panel selects 1 with probability \(9/25\). Forecasting the opposite mode wins \(16/25\). `Point1Checks.lean:20–43` concerns a fixed label and a strict forecast mode. **Fix:** “Against an individual draw, accuracy of the forecast’s hard verdict is maximized by a population mode. Against an empirical majority, it targets the mode of the panel verdict, which depends on aggregation and tie handling.”

10. **Should fix · previous finding 2 persists; NEW locations.** `E41/README.md:8,55` says “supports the evaluation claim,” `E47/README.md:62` says “It supports the evaluation thesis,” and `E51/README.md:41` says “It supports the thesis.” The dated corrections conflict with those sentences. `docs/notes/point1_target_vs_ruler_27Nov2026.md:21` also introduces the heads as “evidence that the choice of ruler changes what you see.” **Replace those interpretations:** “These fitted-head comparisons measure the risk difference removed by recalibration. Experiments 46 and 58 supply the frozen-judge evidence.” At `9c:105`, replace “favors the cross-entropy-trained head by construction” with “compares training objectives under an already chosen evaluation score.” Cross-entropy and RPS can order two misspecified forecasts differently. For warning 1, `E36/SANMI_PITCH.md:614` and `RESULTS_SUMMARY.md:565` claim “What is new here is the application to an LLM-as-a-judge.” Replace with “We apply established scoring rules to judge validation.” Replace “practice did not act on the point” in the Point 1 note at line 15 with “Six of 49 met the broad code.” [Additional locations and exact edits](/tmp/aafdfea-review.moE5oU/editorial.md)

11. **Should fix · NEW.** `1:21` says “all five forecast unsafe rates of 9 to 24%.” Uniform replacements contribute to those means, including **21/350** outputs for the judge at the lower endpoint. **Fix:** “With uniform probabilities assigned to invalid outputs, mean forecast probabilities of unsafe ranged from 8.6% to 24.0%, against 32.7% of human ratings.” At `13:99`, “They show three things for these judges” wrongly includes Experiment 60. Write “Experiments 57–58 concern the five judges. Experiment 60 measures oracle readouts constructed from human ratings.”

12. **Should fix · NEW.** `E53/results/skill_tables.md:5,7–22` contains `popquorn_offensiveness|K2`. The unescaped pipe shifts every result one column in rendered Markdown. Format the view as `popquorn_offensiveness (K=2)` in `scripts/make_tables.py:18`. The same table’s “<0.001” is presented as Holm-adjusted despite zero crossings in only 2,000 draws. Report “0/2,000 crossed zero.” Under Experiment 46’s plus-one convention the minimum adjusted value in a family of 16 would be \(32/2001\), about 0.016.

13. **Blocks sharing this clone as an anonymous artifact · NEW.** The paper-folder `README.md:30` includes “Co-authors to confirm before final Submit” followed by both names and addresses. `docs/prompts/claude_code_paper1_prompt_corrected_27Nov2026.md:47–59` links seven Google documents, including “Nov 25 SK–BMG Meeting Transcript.” Omit the coauthor line from a blinded package and replace private links with “Internal working document omitted from the anonymous artifact.” Link permissions were not tested.

## VERIFIED

**Advisor verdict.** The **current abstract, introduction and Conclusion do not contradict either original warning**. The abstract credits both works, the introduction identifies Li’s teacher, and the introduction and Conclusion explicitly limit the head comparison. The abstract alone does not credit Li with sufficient precision. `N:3` identifies the advisor paragraph as Claude’s draft. It cannot establish Brando’s personal reading.

| Note | Grade | Deciding abstract text |
|---|---|---|
| S1 | MET | `1:5` “Large language model (LLM) judges are validated by correlation or agreement with human ratings.” |
| S2 | MET on the warning | `1:9` “Prior work compares judges with rating distributions.” Correct Li’s provenance under **7**. |
| S3 | MET across abstract and introduction | `1:7` “each item's rating distribution” and `1:15` “thresholds and mean-score comparisons.” `2:7` supplies actual uses. |
| S4 | PARTLY MET | `1:17` “one draw from \(p^*\), independent of the human rating given the item.” The final variance condition needs **8**. |
| S5 | MET | `1:15` “Squared correlation is one minus the best affine fit's mean squared error over the rating variance.” |
| S6 | MET | `1:11` “We adopt item-level strictly proper scores” and “on hard predictions equals normalized absolute error.” |
| S7 | MET | `1:13` “an unbiased estimate of each judge's expected score, which ranks judges up to sampling error.” |
| S8 | PARTLY MET | `1:19` “a preregistered test found no significant rank reversal.” The circular headline is gone. The requested audit breakdown is outside the abstract and still mislabeled there. |
| S9 | MET on the recommendation | `1:23` “beside correlation.” `1:19–21` reports a null ranking test and a level discrepancy without claiming an artifact. Distinguish estimated components under **6**. |

The [202-word abstract edit](/tmp/aafdfea-review.moE5oU/abstract.txt) supplies the teacher, sampling conditions, reversal denominator and missing-output convention. It shortens the affine identity to its practical consequence and leaves the Lyu attribution in the introduction, losing those two details from the abstract.

**Pinned claims.** E and L denote the supplied Elangovan and Li texts. “Keep” applies to the source attribution. Experiments, audit codes and novelty judgments belong to this repository. [Full 22-claim and sentence-by-sentence ledger, including the introduction and supplement](/tmp/aafdfea-review.moE5oU/sources.md)

| Claim · N line | Verdict | Source and minimal fix |
|---|---|---|
| 1 · 26 | SUPPORTED | E §3.1, Tables 1–3, pp. 4–7. Keep “can” for apparent agreement on split labels. |
| 2 · 27 | SUPPORTED | E §§3.1, 4.3, pp. 4, 10. Keep uncertainty stratification. |
| 3 · 28 | SUPPORTED | E §3.2, Eqs. 1–2, p. 7. Specify median/mode bins and item-count weights. |
| 4 · 29 | SUPPORTED | E §3.2, p. 7. Keep bin-level distributional comparison. |
| 5 · 30 | SUPPORTED | E §3.2, p. 7. They describe item-level use given sufficient labels and warn about pooling. |
| 6 · 31 | SUPPORTED | E §4.2, p. 10. Keep significance testing as future work. |
| 7 · 32 | SUPPORTED | E Tables 2–3, pp. 6–7, A.8 Tables 5–6, p. 21. Scope the Table 3 exception to its illustrated model pair. |
| 8 · 33 | SUPPORTED | E §3 and Tables 1–3. No item-level Brier, log score or RPS found. Attribute the coding to E54. |
| 9 · 34 | SUPPORTED | E Table 2, p. 6. The 0.49/0.60 comparison changes median versus mean aggregation. Keep. |
| 10 · 38 | SUPPORTED | L §2.1, pp. 2–3. Keep conditional Bernoulli pairwise target. |
| 11 · 39 | PARTLY | L §3, Eqs. 1–3 and Prop. 1, pp. 4–5. Identify the **clipped report** for log reward. |
| 12 · 40 | SUPPORTED | L §§4, 5.1, pp. 5, 7. MSE against ten teacher votes on each of 1,000 evaluation prompts. |
| 13 · 41 | SUPPORTED | L C.1, pp. 18–19. Brier/ECE use binarized references and exclude ties. Keep. |
| 14 · 42 | SUPPORTED | L §4, p. 5. Persona-conditioned Gemini-2.5-Flash at temperature 1. Keep. |
| 15 · 43 | SUPPORTED | L §5.3 Table 3 and D.1 Table 6. Keep PandaLM majority metrics and aggregate Arena win rate distinct. |
| 16 · 44 | SUPPORTED | L App. E, p. 21. Say “pointwise nominal and ordinal experiments deferred.” |
| 17 · 45 | SUPPORTED | L §5.1, pp. 6–7, D.2, pp. 20–21. Temperature uses held-out labels, contextual calibration a content-free probe, batch calibration unlabeled test inputs. |
| 18 · 49 | SUPPORTED | E A.12, Tables 9–10, pp. 25–26. DICES counts and all three human/judge comparisons match. |
| 19 · 50 | SUPPORTED | E §3, p. 4, Fig. 4, p. 8. Keep one reused GPT-4 judgment versus twenty labels sampled by the authors. |
| 20 · 51 | SUPPORTED | E Eq. 2 and A.7, pp. 19–20. Replace “from memory” with the worked-example calculation in **7**. |
| 21 · 52 | PARTLY | L Table 1, p. 7, Fig. 3, p. 21. Specify **plain SFT**. Dense/sparse Brier-RL agreement is .7913/.8575 and ECE .1321/.1015. Both dense values are searchable. |
| 22 · 53 | PARTLY | L App. E supports the deferred empirical study. Lyu **cannot check**. |

**Numbers.** The [line-by-line numerical ledger](/tmp/aafdfea-review.moE5oU/numbers.md) includes every requested section, table row, interval, denominator and source location.

| Paper | Result | Saved evidence |
|---|---|---|
| `1:21`, `2:24`, `7:13`, `13:54` | **ROUNDING** 8.6086–23.9534% versus 32.6690%, or 9–24% versus 33%. Human denominator 14,064/43,050. | E58 `results/rates_figure_values.csv:47–51`; E28 `catalog/catalog_checked.json:88–94` |
| `1:19`, `2:24`, `7:10` | **MATCH** 0/50 significant Pearson reversals, six point reversals, two Holm-significant Spearman reversals for one pair. | E46 `README.md:45–50` |
| `2:24`, `7:5` | **MATCH** 53/82 reopen, 33 worse than raw, including 21 NLI–DICES, and 78 worse than in-domain. **MISMATCH** for five-judge attribution. | E48 `results/shift_tables.md:3–8,14–31`, `README.md:55–63` |
| `2:24`, `12:43` | **MATCH** 100 is the first tested budget with all 25 mean skills positive. Eight remained below raw. Five cells were positive already at ten. | E56 `results/tables.md:13–17,31–37` |
| `2:24`, `7:11–12`, `13:65–73` | **MATCH** 20/20 lower mean regret, 17 intervals below zero. Post hoc, the calibrated-score selector exceeded random regret in 11/20, nine intervals above zero. Pearson beat random in 17/20 by interval. | E59 `results/paths_summary.md:5–50`; E61 `results/summary.md:58–85` |
| `2:24`, `7:15`, `9c:104–109` | **MATCH** CE lower raw RPS on 15/16 views. Maximum raw gap .1282. Largest calibrated five-seed mean gap .0024 RPS or .0098 skill, skill interval [.0081,.0114]. | E41 `results/k_sweep_summary_table.md:8,16`; E53 `results/skill_tables.md:10,26–29` |
| `2:21`, `11:54–60` | **MATCH** 49, six broad positives, 43 others comprising 30 direct/benchmark and 13 pairwise. **MISMATCH** for literal human item-level labels and agreement count. | E54 `strict_tally_output.txt:1–12`; problems **1–2** |
| `9c:111–114`, `13:18–28,78–86` | **MATCH** printed E57 skill ranges and rankings, and E60/E61 oracle values. Maximum E46/E57 skill discrepancy .005368, within .006. | E57 `results/split_summary.md:41–63`; E60 `results/summary.md:5–13`; E61 `results/summary.md:5–36` |

**Mathematics.** Writing \(H(p)=E_pS(p,Y)\) and \(p_Q=\mathcal L(Y\mid Q)\), conditioning gives \(R=EH(p_Q)+CAL\) and \(RES=H(\bar p)-EH(p_Q)\). Thus \(R=UNC-RES+CAL\) whenever the terms exist. Propriety gives nonnegativity. Finer conditioning adds the same nonnegative entropy difference to both terms. A map’s gain equals \(CAL-E\,d(g(Q),p_Q)\), attaining the bound at \(g(Q)=p_Q\). Least-squares orthogonality gives \(r^2\operatorname{Var}Y=\operatorname{Var}E[Y\mid S]-E(E[Y\mid S]-S')^2\). Exact checks gave resolution \(2/9\) with \(r=0\) for \(Y=S^2\), and \(r^2=4/7\) versus \(25/73\) after cubing the second example’s score. Conditionally independent truthful draws have covariance \(\operatorname{Var}E[Y\mid X]\), giving \(r=\rho\) for a draw and \(r=\sqrt\rho\) for the mean. [Derivations and theorem locations](/tmp/aafdfea-review.moE5oU/math.md)

**Execution.** The repository numerical script passed **28/28 twice**, seed `20261128`, with byte-identical output. Both editions rebuilt under `/tmp` at **15 and 31 pages**, with no final undefined references or citations. Full `pdftotext -layout` output matched both committed PDFs, including abstract and Conclusion. The arXiv audit table has a 5.33-point overfull box. Final Git status was clean.

## NOT CHECKED

Lean statements were read, **not compiled**. Lyu et al. **cannot check**. Credits to Pavlick–Kwiatkowski, Plank, Epstein, Murphy and Bröcker were located in the manuscript and bibliography; their original papers were outside the supplied source set. The single-commit clone cannot authenticate protocol-before-run chronology. The empirical model fits, effects of regrouping SNLI’s inner folds, private-link access and the author’s personal reading were not independently verified.<!-- END VERBATIM REPORT -->
