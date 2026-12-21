# DRAFT registration, Exp 109 (12-21-2026): NOT frozen, NOT registered, nothing run

Project "corr vs ce". Third independent confirmatory study after Exp 99 (Arena, CONFIRMED) and Exp 100 (XSumFaith, CONFIRMED); Exp 98 stays INCONCLUSIVE. Nothing is pooled across studies.
Provenance: drafted 12-21-2026 by the plan-rr router (round robin, included plan `stanford-claude`, no paid keys) with Claude Code running claude-opus-5-5 (80-turn limit; the earlier 8-turn run ended before writing a file). Router job log: skampere1 `~/.agent-jobs/job-d6648b40`. Numbers copied from Exp 98-100 files (2.9 and 0.44 GPU-hours, 34.7/32.8, 53.0/30.8, 18.8/16.0, 61-62%, 89% not factual, 2,250/671/1,575, 106,134, MIT) were checked against those files on 12-21-2026; the sums 3.34, 2.66, 0.6, 4.84 and the 0.32 x k x m example are arithmetic; k, m, the 1,250-summary example and seeds 20261490/20261491 are illustrative or proposed, not recorded; every UNVERIFIED mark stays unverified.
Written by claude-opus-5-5 (Claude Code), 12-21-2026, read-only on `ctx/`. Sources read: `ctx/exp99/*`, `ctx/exp100/*`, `ctx/DRAFT_REGISTRATION_99.md`, `ctx/REVIEW_PRIMARY.md`. No network lookup was made for this draft.
Every figure marked VERIFIED was verified in `ctx/DRAFT_REGISTRATION_99.md` (source pages read 12-19-2026) and **was not re-checked here**. UNVERIFIED means from memory or not known.
**Go:** Brando's 12-19 go ("sure do them, make progress, go!") named Exp 99 and "a second summary set". **It does not cover Exp 109.** A new go is needed before any run.

## 1. Candidates (at most 3)

| | A. FRANK (`artidoro/frank`), CNN/DM half only | B. AlpacaFarm human cross-annotations (`tatsu-lab/alpaca_eval`) | C. Arena 100k (`lmarena-ai/arena-human-preference-100k`), groups not in Exp 99 |
|---|---|---|---|
| Size in groups | VERIFIED: 2,250 annotated outputs, 9 systems, CNN/DM + XSum; validation 671 summaries / 149 articles, test 1,575 / 350. CNN/DM share of articles: UNVERIFIED. Group = article. | About 650 instructions (UNVERIFIED, from memory). Group = instruction. | VERIFIED: 106,134 rows. Groups left after removing Exp 99's 140k prompts: UNVERIFIED (overlap may be large). |
| Votes per item | 3 annotators (UNVERIFIED), labels per **sentence** in an error typology (UNVERIFIED); whether per-annotator labels are released: UNVERIFIED | About 4 per pair (UNVERIFIED); ties allowed: UNVERIFIED | 1 per battle (Exp 99 found 1 vote per battle in the 140k release; 100k: UNVERIFIED) |
| Licence | VERIFIED: MIT (repo). CNN/DM article rights: UNVERIFIED | UNVERIFIED (code and data licences may differ) | VERIFIED: prompts CC-BY-4.0, outputs under provider terms |
| Fit to frozen encoding | Good if per-annotator labels exist: K = 2 (not factual / factual), Exp 100's binary prompt reused byte for byte, article grouping as in Exp 100 | Medium: pairwise, so Exp 99's `MTB_INSTR` with K = 3 if ties exist, else K = 2 and a new suffix | Exact (Exp 99 pipeline), but **not independent**: same platform, voter population and label type as Exp 99 |

**Excluded:** C fails the "not Arena" requirement and would repeat Exp 99. B repeats the pairwise-preference construct of Exp 99 and its size and licence are unverified.
**Pick: A, FRANK restricted to CNN/DM articles.** Why: (1) it is a new source (CNN/DailyMail articles, other summarizers, other raters); (2) Exp 100's prompt, label encoding, grouping, launcher and analysis code carry over unchanged; (3) it has several votes per summary, so a leave-one-vote-out reference exists. **The XSum half is dropped**, because its articles (and perhaps its systems) may overlap XSumFaith's 500 articles (UNVERIFIED). Dropping it before any output keeps Exp 109 independent of Exp 100.

## 2. Hypotheses
- **H4-FRANK (as-is):** on FRANK CNN/DM, choosing a judge by minimum raw RPS on n = 100 singly rated pool tasks gives positive expected held-out RPS regret reduction relative to (a) maximum Spearman and (b) maximum Pearson. Null: zero; the opposite sign favors correlation.
- **H4-FRANK-recal (calibration-controlled, newly confirmatory):** the same comparison after each judge receives a one-parameter logit-intercept shift d_j. d_j is fitted by maximum likelihood on the same 100 labeled votes, clipped to [-10, 10], and applied to the labeled and test forecasts. This is the Exp 100 section 6.6 procedure, promoted from descriptive to confirmatory.
- Practical-absence margin: +1 RPS skill point (inherited convention).

## 3. The design choice that lets correlation win (refutability)
In Exp 99 and Exp 100 every judge was worse than the base rate. RPS selection won by picking the judge nearest the base rate (Qwen2.5-1.5B in 61-62% of splits). Meanwhile held-out AUC and Spearman regret favored correlation selection by 2.7 to 3.8 points (descriptive). A critic can therefore say: "RPS wins only because the judges' constant bias makes calibration dominate."
**H4-FRANK-recal removes that bias before selection**, using only the 100 labels the selector already has, which a practitioner could also do. After the shift, judges differ mainly in discrimination, which is what correlation measures. If their ranking skill is what matters, correlation selection should then tie or win on held-out RPS. The thesis says RPS selection still wins, because the RPS rewards discrimination and residual calibration together.
Exp 100 recorded 18.8 / 16.0 points (p 0.002) for this secondary. That is descriptive, from one set, and gives no guarantee here.
A second route to refutation (expected, UNVERIFIED): CNN/DM summaries may have a less extreme factual share than XSumFaith's 11%, so the base-rate effect is weaker. The base rate is fixed by the derivation rule in section 4, which is frozen before any vote count is opened.

## 4. Data, encoding, split (to freeze)
- Release: `artidoro/frank` at a pinned git commit (to look up), plus CNN/DM article text from a pinned source (the FRANK repo if it holds the text, else `abisee/cnn_dailymail` 3.0.0 at a pinned Hub revision; UNVERIFIED which).
- Filter (metadata only): CNN/DM articles; at least 2 valid annotator labels; non-empty summary; article text found and non-empty.
- **Per-annotator vote (binary):** annotator a votes 1 = not factual if a marks any sentence of the summary with any error category other than "no error". Otherwise a votes 2 = factual. Whether grammar errors count is decided before freeze from the typology's exact names (UNVERIFIED). If per-annotator labels are not released, **stop: do not substitute majority labels; write a new draft.**
- Task = (article, system, summary); group = article; pilot = first floor(20%) of articles by SHA-256 of `exp109-pilot|frank_cnndm|<article id>`, the rest analysis.
- Judge input: article and summary only; system names and labels rejected (`assert_judge_input_clean`).

## 5. Holm family and decision rule
- **One Holm family of four:** {Spearman, Pearson} x {as-is, recalibrated}, alpha 0.05, two-sided sign-tail bootstrap p with the +1 floor. With 1,000 replicates the smallest raw p is 2/1001 ≈ 0.002, so the smallest Holm p is about 0.008 (not limiting).
- **REFUTED (applied first):** any of the four effects is negative and Holm-significant, or any of the four upper 95% bounds is below +1 point. The REFUTED-but-dominated rule of Exp 100 section 6.4 applies (a DOMINATED full analysis split turns REFUTED into INCONCLUSIVE).
- **CONFIRMED:** all four effects positive and Holm < 0.05.
- **INCONCLUSIVE:** anything else: failed readiness, dominated pilot, cap reached, fewer than 100 distinct pool tasks in any split. If only the as-is pair passes, the headline is INCONCLUSIVE with the descriptive label `as-is-only`. No rerun, no new set, no changed margin.
- Descriptive only (cannot change the verdict): CE and TVD regrets, each in its own Holm family of four; held-out AUC and Spearman regret; pick shares; label-bias and base-rate report, with the fixed qualifier that a win where every judge is at or below the base rate only means picking the least-bad judge; leave-one-vote-out human reference; unanimous-raters subset.

## 6. Sample-size rationale
- n = 100 labeled tasks stays fixed (it is the deployment budget studied). The group count is fixed by the release, not chosen.
- Feasibility floor: every split's pool half needs at least 100 distinct tasks. A bootstrap replicate keeps about 63% distinct articles, and each article is split in half. With k analysis articles of about m summaries each, the pool half holds about 0.32 x k x m tasks. Example (illustrative): k = 200, m = 5 gives about 320. **Freeze only if the computed 0.32 x k x m is at least 150** (a safety factor of 1.5); else write a new draft.
- Power: unknown, roughly 0 to 1, as in Exp 100. The as-is pair has had large effects twice (Exp 99: 34.7 / 32.8, Exp 100: 53.0 / 30.8), but with wide intervals in Exp 100. The recalibrated pair is the hard test; Exp 100's descriptive 18.8 / 16.0 is one point estimate. Optional CPU-only planning step before freeze: rerun Exp 100's `power_planning.py` synthetic scenarios at FRANK's k and m (no human votes are read).

## 7. Pins and settings reused (no edits)
- `pilot/model_pins.json` byte-identical to Exp 98/99/100: Llama-3.1-8B-Instruct, gemma-3-12b-it, Qwen2.5-7B-Instruct, Qwen2.5-1.5B-Instruct, Phi-3.5-mini-instruct, Mistral-7B-Instruct-v0.3, gemma-3-27b-it at the Exp 98 revisions.
- Exp 100 `SUM_INSTR` and `render_user_message` byte for byte (binary; new version string `exp109-prompts-v1`, template hash over a rendered dummy item); label tokens "1", "2"; bf16, one forward pass, 1e-6 floor applied once; elicitation gate (median candidate mass at least 0.5); 16,384-token cap with no truncation; OOM batch halving.
- Pilot dominance gate (2,000 article-bootstrap draws, 90%); 1,000 replicates x 50 article-disjoint splits; one random vote per labeled task; test RPS over all votes; skill points against the pool-half base rate.
- Exp 100 code paths (`run_exp100.py` analyze, including the calibration-controlled routine; `verify_freeze`; `pilot/launch100.sh` constants, ledger, hard timeout, throughput stop rule; `recover_partial_tail`), copied as `exp109_*` with set constants changed only.
- Proposed new seeds: pilot gate 20261490, primary 20261491 (any unused values; fixed at freeze).

## 8. GPU-hour estimate (UNVERIFIED until the pilot)
- Recorded: Exp 99 about 2.9 GPU-hours (42,000 forecasts, Arena lengths); Exp 100 about 0.44 GPU-hours (13,006 forecasts incl. loads), so about 0.12 s per forecast at XSum lengths. 3.34 of the 6 GPU-hour cap used; 2.66 left.
- Exp 109 (illustrative, k x m unknown): about 1,250 summaries x 7 = 8,750 forecasts. Assuming CNN/DM articles are about twice as long as XSum articles (UNVERIFIED): 0.44 x 8,750 / 13,006 x 2 ≈ 0.6 GPU-hours plus loads.
- **Proposed cap: 1.5 GPU-hours**, launcher-enforced, no overage. That gives 4.84 of 6 in total; the operator checks the real Exp 99/100 ledgers first. Throughput stop rule: pilot seconds x (analysis/pilot items) x 1.10 must fit in the remaining cap. Recalibration and analysis run on CPU only. No paid API, $0.

## 9. What could go wrong
1. FRANK releases only aggregated or sentence-majority labels, not per-annotator labels. The one-vote draw and leave-one-vote-out reference are then impossible, so stop (section 4).
2. With multi-sentence summaries, "any sentence has an error" may make almost every summary not factual. The base rate becomes extreme again and the result repeats Exp 100's least-bad-judge pattern.
3. The CNN/DM half is too small for the 150-task floor (section 6).
4. The XSum exclusion is not enough: FRANK CNN/DM systems or annotators overlap other sets already used (SummEval also uses CNN/DM articles; article overlap with SummEval's 100: UNVERIFIED, so check and exclude overlapping articles before freeze).
5. Recalibration with 100 votes and an extreme base rate is unstable (d_j hits the clip). Report the clip count; no rescue.
6. Pilot DOMINATED, so INCONCLUSIVE with no primary.
7. Pretraining exposure: CNN/DM and FRANK (2021) are older than every judge; not ruled out.
8. Crossed unresampled factors (systems, annotators), so intervals may be anti-conservative, as in Exp 100.
9. Construct overlap: FRANK is again summary factuality (like Exp 100), so a CONFIRMED widens sources, not tasks.

## 10. Facts a person must verify before the freeze
1. FRANK licence (MIT, VERIFIED 12-19-2026, re-check) and the rights and terms of the CNN/DM article text source; save both licence files in `manifest/`.
2. The exact download link and a pinned 40-character git commit of `artidoro/frank`; sha256 of every raw annotation file used.
3. Whether FRANK releases **per-annotator** labels (file name and field names), and the number of annotators per summary (expected 3, UNVERIFIED).
4. The exact error-category names (including the "no error" and grammar categories) and the unit labelled (sentence or summary).
5. The number of CNN/DM articles and summaries after the filters, and the systems per article (k and m for section 6; at least 150 expected pool tasks).
6. Article id overlap of FRANK CNN/DM with SummEval's 100 CNN/DM articles, and of FRANK XSum with XSumFaith's 500 articles (to confirm the exclusion).
7. Source and pinned revision of the CNN/DM article text (FRANK repo or `abisee/cnn_dailymail` 3.0.0), and that every FRANK article id resolves to non-empty text.
8. Tokenizer preflight: longest prompt per judge under 16,384 tokens; every label has a candidate token.
9. The real GPU-hour ledgers of Exp 99 and Exp 100 (the files give rounded 2.9 and 0.44), so that 1.5 more fits under 6.
10. Hub creation dates of the judges versus FRANK's release (exposure note).
11. A new go from Brando naming Exp 109 and the freeze commit; an independent review (opposite model family) before freeze.
