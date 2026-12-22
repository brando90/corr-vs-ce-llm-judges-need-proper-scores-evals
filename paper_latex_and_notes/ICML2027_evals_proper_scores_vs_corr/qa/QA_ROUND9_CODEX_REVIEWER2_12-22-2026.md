# Mock ICML 2027 Review — Adversarial Audit

**Verdict: GO-AFTER-FIXES**  
**Score: 6/10 — Weak Accept**  
**Confidence: 4/5**

The paper has a defensible scientific contribution, unusually extensive empirical evidence, and a genuinely informative negative result. I would support acceptance after targeted corrections. The principal risks are overinterpreting the pool-dependence evidence, overstating downstream generalization, and presenting too many results without a clear hierarchy.

**Exp 114c passes numerical reproduction. Figure 2 has correct underlying point estimates but contains two plotting defects. The current anonymous supplementary archive is stale.**

I reviewed the requested working-tree files, compiled 17-page PDF, supplementary archive, underlying experiment records, and official ICML 2027 policies. No files were edited.

---

## A. Mock ICML 2027 Review

### Summary

The paper studies whether correlation with human ratings is sufficient to validate a large language model (LLM) judge as a probabilistic forecaster, and whether selecting judges by a strictly proper scoring rule improves their subsequent performance.

The authors separate a theoretical identification question from an empirical model-selection question. They establish limitations of correlation, characterize its relationship to affine recalibration, and evaluate judge selection across heterogeneous human-rating datasets, including preregistered frontier-model studies.

The central empirical finding is that proper-score selection frequently improves as-is deployment performance. The magnitude depends substantially on the candidate pool and can approach zero when correlation and proper-score rankings align.

### Strengths

1. **The distinction between certification and selection is excellent.** `sections/01_intro.tex:5–14` correctly separates a general mathematical limitation from a contingent empirical advantage. This is the paper's strongest conceptual feature.

2. **The paper reports unfavorable evidence unusually transparently.** The inconclusive experiments, Humicroedit concentration, recalibration results, hard-label baselines, and Exp 114 refutation materially improve credibility.

3. **The frontier experiments address a serious objection to the earlier evidence.** FRANK is particularly compelling. All six judges outperform the base rate, yet proper-score selection improves held-out performance by 4.42 and 2.77 skill points against Spearman and Pearson selection, respectively.

4. **The ordinal distribution result strengthens the contribution.** Mean-equivalent forecasts illustrate a limitation that persists even when scalar prediction is excellent. This directly connects human disagreement to the choice of evaluation criterion.

5. **The empirical evaluation is substantially more rigorous than a simple comparison of correlation coefficients.** The judge-selection task, paired resampling, preregistered decision rules, recalibration controls, and alternative targets are meaningful strengths.

### Weaknesses and strongest Reviewer 2 attacks

| Reviewer 2 objection | Already addressed? | Assessment |
|---|---|---|
| “Correlation is invariant to rescaling. This is textbook material.” | Partially | The empirical selection problem and ordinal distribution results carry the novelty. Emphasize those contributions earlier. |
| “You select using the same metric on which you evaluate. Of course you win.” | Mostly | Held-out selection makes this a legitimate comparison. Alternative targets help, but the paper should foreground their mixed outcomes. |
| “Your gains come from terrible judges and one pathological dataset.” | Substantially | Humicroedit exclusions, validation-filtered pools, HelpSteer2 and especially FRANK provide credible responses. |
| “Accuracy performs just as well. Why do I need distributions?” | Partially | Exp 115 helps, but the sharp-collapse comparator is deliberately restrictive. The maximum-entropy comparison deserves main-text coverage. |
| “Calibration eliminates the contribution.” | Mostly | The paper correctly distinguishes as-is deployment from recalibrated deployment. The conclusion currently blurs this distinction. |
| “The claimed phase boundary is post hoc and circular.” | Insufficiently | Pool alignment and observed regret share underlying judge performance information. A descriptive association does not establish a prospective decision rule. |
| “The meta-analysis counts dependent datasets as independent evidence.” | Partially | Family-clustered and deduplicated sensitivities exist, but the strongest qualification is buried in the appendix. |
| “The paper reads like an experiment ledger.” | No | The abstract and final results paragraph are excessively compressed. This is a substantial presentation risk. |

### Most consequential scientific concern

**The paper currently overstates what it establishes about pool dominance and calibration.**

I found a concrete inconsistency in the dominance statistics used to explain the frontier results.

- Exp 112, `scripts/run_exp112.py:246–254`, reports the maximum joint-winning frequency of any single judge.
- Exp 113A, `scripts/run_exp113.py:338–341`, uses the same maximum-per-judge definition.
- Exp 114, `scripts/run_exp114.py:433–447`, reports the frequency with which *any* judge wins all three criteria simultaneously.

These are different statistics. I reconstructed both definitions from the existing 2,000 bootstrap draws using the registered seeds.

| Frontier pool | Any judge jointly wins | Largest individual joint-winning share |
|---|---:|---:|
| HelpSteer2 F5 | 7.30% | 7.25% |
| FRANK F6 | 7.60% | 7.40% |
| Arena F4 | 70.25% | **48.95%** |
| Arena F5 | 55.70% | **22.55%** |
| Arena F6 | 55.70% | **22.55%** |

The qualitative difference survives. However, comparing 7.25%, 7.4% and 70.25% as measurements of a common quantity is misleading.

Additionally, positive skill against the base rate does not establish calibration. For instance, the human Arena tie frequency is 24.63%, while the Frontier-6 Sonnet forecast averages 11.92%.

I would retain the registered statistics, explicitly distinguish their definitions, and describe Exp 114 as evidence consistent with a pool-alignment explanation.

### What would raise my score?

A prospective diagnostic that predicts selection advantage from an independent characterization of the candidate pool would substantially strengthen the paper. The existing evidence supports a descriptive relationship. A successful independent prediction would support a more general methodological recommendation.

I would **not require another expensive frontier experiment for acceptance** if the current claims are appropriately narrowed.

---

## B. Numerical fidelity audit

### Exp 114c — PASS

I independently replayed the primary scoring computation from the stored forecasts and verified label cache. I used NumPy with equivalent in-memory rank calculations because SciPy was unavailable in the accessible Python installations.

The replay covered all four budgets, 1,000 bootstrap replicates and 50 splits per replicate, preserving the registered random seed. No model calls were made.

| Check | Reproduced result | Status |
|---|---:|---|
| Valid forecasts | 3,240/3,240 | PASS |
| Distinct prompt groups | 540/540 | PASS |
| Companies | 3 | PASS |
| Judges above base rate | 6/6 | PASS |
| Base-rate normalized ranked probability score | 0.234730796 | PASS |
| Sonnet normalized ranked probability score | 0.231308053 | PASS |
| Sonnet skill | +1.458157 points | PASS |
| Joint-winning frequency | 55.70% | PASS |
| Registered verdict at 100 ratings | REFUTED | PASS |

The maximum absolute discrepancy across the reproduced primary results was approximately \(1.16\times10^{-14}\). Selection frequencies matched exactly.

**Primary Frontier-6 comparison.** The following values are held-out regret of the correlation-selected judge minus regret of the normalized ranked probability score (nRPS)-selected judge, measured in skill points. Positive values favor proper-score selection. Intervals are paired 95% prompt-cluster bootstrap intervals.

| Comparator | Exact mean | 95% interval | Holm-adjusted p |
|---|---:|---:|---:|
| Spearman | +0.145278 | [−0.695164, +1.370173] | 1.0000 |
| Pearson | +0.042182 | [−0.641785, +0.968090] | 1.0000 |

These match `sections/B_overnight_appendix.tex:238` and the rounded main-body values.

#### Important interpretation correction

The registered rule in `PROTOCOL.md:29` triggers REFUTED when **either** upper confidence limit falls below +1 skill point.

| Pool | Spearman upper limit | Pearson upper limit | Margin trigger |
|---|---:|---:|---|
| F4 | 0.998471 | 0.808356 | Both |
| F5 | 1.304416 | 0.927756 | Pearson only |
| F6 | 1.370173 | 0.968090 | Pearson only |

The reported verdicts are correct. The phrase **“practical equivalence”** in `sections/B_overnight_appendix.tex:225` is too strong for F5 and F6.

The Frontier-6 result still permits a Spearman-selection advantage exceeding one skill point. The study refutes the joint preregistered hypothesis under its specified decision rule.

#### Implementation robustness

`run_exp114c_frontier6_sensitivity.py:155–199` bypasses some of the original scorer's provenance checks, including the label digest and forecast-record validation of judge, batch and registration identifiers.

I checked those independently. All current records matched, and the frozen-file and label hashes passed. This is a reproducibility weakness in the wrapper, with no observed contamination in the present results.

### Figure 2 — CONDITIONAL PASS

I regenerated the TikZ content entirely in memory from the source JSONs using an independent rank-correlation implementation. The result matched all 99 lines of `figures/fig_phase_diagram.tex` exactly.

I also independently reconstructed all 20 Exp 106 background points from their underlying experiment tables.

#### Panel (a)

| Study | Pool rank alignment | Gain vs. Spearman | 95% interval |
|---|---:|---:|---:|
| 99 Arena OW | −0.357143 | +34.67 | [29.03, 40.82] |
| 100 XSumFaith OW | 0.000000 | +53.04 | [25.71, 93.18] |
| 112 HelpSteer2 F5 | +0.500000 | +7.14 | [3.52, 11.28] |
| 113A FRANK F6 | −0.485714 | +4.42 | [2.26, 6.88] |
| 114 Arena F4 | +0.800000 | +0.14 | [−0.50, 1.00] |

All five point estimates and alignment coordinates match the source data.

**Three defects remain.**

1. `scripts/make_phase_figure.py:140–141` clips the XSumFaith upper interval endpoint from **93.18 to 88.00** without indicating truncation. The incorrect rendered endpoint is in `figures/fig_phase_diagram.tex:44`.
2. `scripts/make_phase_figure.py:4–7` claims Exp 114c is plotted. The actual `prereg_pts` list at lines 72–78 excludes it. The plotted F4 point is correct for the preregistered study. Fix the documentation or add a separately identified post hoc marker.
3. `sections/04b_stress_tests.tex:46` reports \(\rho=0.496\) without identifying the variables. The actual correlation between the two quantities plotted for the 20 background cells is **−0.431538**. The value +0.495674 belongs to population selection gap versus observed regret. Both values are legitimate, but they answer different questions.

#### Panel (b)

All underlying dispersion values match Exp 115B.

| Dataset | Full forecast minus sharp-collapse skill | Raw / one-parameter / two-parameter recalibration gains |
|---|---:|---:|
| HelpSteer2 F6 | +25.851480 | +7.035 / +0.915 / +0.501 |
| FRANK F6 | Inapplicable, binary | +3.940 / +3.481 / −0.004 |
| Arena F4 | +24.925067 | +0.071 / +0.150 / −0.110 |
| CodeSpec | +5.628340 | — |

The recalibration entries are the post hoc Exp 115B estimates from 60 replicates × 5 cluster-disjoint splits. Their differences from the primary preregistered estimates are expected.

**Plotting defect:** `scripts/make_phase_figure.py:211–217` imposes a minimum bar width by increasing the right endpoint, even for negative values. Consequently, the FRANK and Arena two-parameter bars extend across zero. See `figures/fig_phase_diagram.tex:89,94`. The signed numerical labels retain the intended direction, although `−0.0` is unhelpful.

**Arena F4 is correctly labeled.** Despite the misleading JSON key `arena140k_frontier6`, the Exp 115B records explicitly contain `J=4`. Changing the plotted label to F6 would introduce an error.

---

## C. Submission compliance and blockers

### ICML 2027 compliance

| Requirement | Finding | Status |
|---|---|---|
| Main body ≤8 pages | Conclusion ends on page 8 | PASS |
| Impact Statement | Unnumbered, page 9, before references | PASS |
| AI Disclosure Statement | Unnumbered, page 9, before references | PASS on placement |
| Anonymous author metadata | `Anonymous Authors` | PASS |
| Anonymous manuscript | No identifying strings detected in PDF, manuscript or bibliography | PASS |
| References and appendices | Included in the 17-page PDF | PASS |
| Embedded fonts | 25 embedded Type 1 fonts | PASS |
| Unresolved references | None detected | PASS |
| Abstract | One paragraph, substantially exceeds recommended length | REVISE |
| Figure legibility | Small labels and overlapping legend elements on page 8 | REVISE |
| Supplementary archive | Contains an older paper and incomplete evidence | **BLOCKER if submitted** |

The repository's `scripts/verify_numbers.py` independently returned **266 checks, zero errors**. Its string-matching checks do not detect the figure geometry and statistical interpretation problems above.

The official [ICML 2027 author instructions](https://icml.cc/Conferences/2027/AuthorInstructions) confirm the eight-page limit and disclosure placement. The [official formatting template](https://media.icml.cc/Conferences/ICML2027/styles/example_paper.pdf) recommends a self-contained abstract of approximately four to six sentences and requires legible figures.

### Blocker 1 — Stale anonymous supplement [p 10/10]

`icml2027_anonymous_supplement.zip` predates the current manuscript.

I inspected its 98 entries. It contains:

- An older `main.pdf` and `main.tex`.
- No `fig_phase_diagram.tex`.
- No Exp 114c result JSON.
- Only 359 Opus forecasts and zero Sonnet forecasts for Exp 114.

The current builder includes the Exp 114c JSON at `scripts/build_anonymous_supplement.py:131`, but lines 258–268 collect only the original forecast directory. Rebuilding alone would still omit the completed Frontier-5 and Frontier-6 forecast files.

The archive also retains original registration commit hashes. These create an indirect linkability risk if the commits are publicly searchable. I found no direct author-name or institutional leak in the inspected archive.

### Blocker 2 — Correct Figure 2 geometry [p 9/10]

Fix the silently clipped confidence interval and minimum-width negative bars before submission. These are actual visualization errors, despite the underlying numerical results being correct.

### Blocker 3 — Correct the dominance comparison and equivalence language [p 9/10]

The distinction between maximum individual dominance and pooled joint-winning frequency must be explicit. Remove claims that Frontier-6 establishes practical equivalence against both correlation selectors.

### AI disclosure qualification

`main.tex:77–78` identifies script scaffolding, formatting and adversarial audits. It asserts author verification in general terms.

ICML 2027 requires disclosure of substantive AI contributions to experimental design, code, theoretical derivations, figures, analysis and manuscript drafting, wherever applicable, together with how those outputs were checked. See the [official generative AI policy](https://icml.cc/Conferences/2027/UseOfGenerativeAIByAuthors).

The statement's placement passes. Its completeness cannot be certified from the manuscript alone. Describe all substantive uses accurately and name the actual verification procedures.

---

## D. High-leverage minor polish edits

These are targeted recommendations. No source changes were made.

| Priority | Exact location | Recommended revision |
|---|---|---|
| 9/10 | `main.tex:63` | Rewrite the abstract around the two research questions, one pooled estimate, FRANK, and the Arena counterexample. Remove the experiment inventory, most abbreviations and the Lean declaration count. |
| 9/10 | `sections/06_limits.tex:5` | Replace “Correlation measures potential accuracy after optimal affine repair” with “For scalar squared error, squared Pearson correlation orders the risk attainable after optimal affine recalibration.” |
| 9/10 | `sections/04b_stress_tests.tex:47` | Distinguish maximum individual dominance from the frequency of agreement among all three selection criteria. |
| 9/10 | `sections/B_overnight_appendix.tex:221,225,233–238` | State the either-comparator margin rule. Report F4's Spearman upper endpoint as 0.9985. Remove the blanket equivalence characterization. |
| 8/10 | `sections/01_intro.tex:19` and `sections/06_limits.tex:3,5` | Replace “well-calibrated rank-aligned” with “above-base-rate and rank-aligned.” Replace “null boundary” with “observed low-gain setting.” |
| 8/10 | `sections/02_theory.tex:28` | Narrow “no ρ ... bounds deployed proper risk” to “even perfect correlation cannot guarantee positive deployed skill.” Bounded scores already possess trivial risk bounds. |
| 8/10 | `sections/02_theory.tex:36,51` | Scope consistency statements to the relevant signed-correlation assumptions, scalar squared error, and applicable sampling conditions. |
| 8/10 | `sections/04_results.tex:32` | Replace “Accuracy ties proper selection” with “Accuracy was not significantly distinguishable from proper selection on three of four sets.” |
| 8/10 | `sections/04_results.tex:56` | Replace “leaving zero regret” with “leaving little average regret.” The DynaSent R1 Spearman gap is +1.38 points. |
| 8/10 | `sections/04b_stress_tests.tex:9,47` | Present the deduplicated 19-set sensitivity alongside the 23-set estimate. The Pearson result becomes +5.03 points, 95% interval [−0.38, 10.43], p=0.0663. |
| 8/10 | `sections/04b_stress_tests.tex:47` | Include the maximum-entropy control. HelpSteer2 yields −2.93 points and Arena +1.17 points against that comparator. This materially qualifies the +25-point dispersion narrative. |
| 8/10 | `sections/04b_stress_tests.tex:54` | Define pool alignment, explain both background colors, identify the 95% intervals, and clarify that the band spans 0 to +1 skill point. |
| 7/10 | `sections/03_methods.tex:3,10,12` | Label the described resampling scheme as the primary design and identify study-specific exceptions, including repeated validation items and alternative cluster units. |
| 7/10 | `sections/01_intro.tex:22,49` | Table 1 claims to enumerate every analysis but omits 114c. Include it explicitly as post hoc. |
| 7/10 | `main.tex:75` | Replace the broad assertion about mitigating gaming with a concrete limitation concerning rater-pool bias and distribution shift. |

### One particularly important narrative correction

The abstract's downstream-transfer claim should acknowledge the FRANK counterexample already reported in `sections/B_overnight_appendix.tex:208`.

I checked the original Exp 113A JSON. Proper-score selection **increased held-out pass-rate absolute error** by 1.37 percentage points against Spearman selection and 0.81 against Pearson selection. Both comparisons have Holm-adjusted \(p=0.0320\).

This does not contradict Exp 102's zero significant reversals across its 40 tests. It does constrain the broader claim.

Suggested wording:

> Proper-score selection improved several downstream decisions, although gains depended on the decision target. On FRANK, it improved mean factuality estimation while increasing pass-rate error.

That concession would make the submission considerably harder to attack.

---

## E. Final Area Chair verdict

**GO-AFTER-FIXES.**

I would defend this paper in an area-chair discussion on the basis of its practical contribution to judge selection, its unusually extensive controlled evidence, and its willingness to report circumstances in which its preferred method offers little advantage.

The strongest defensible takeaway is:

> When the deployment objective is accurate forecasting of human rating distributions, select judges using a held-out proper score matched to that objective. Correlation remains informative about association, while the empirical advantage of proper-score selection depends on the candidate pool and available recalibration.

The paper already contains the evidence needed to support that position. Its main remaining challenge is presenting the evidence with appropriate precision and restraint.

**Verification scope:** I reproduced Exp 114c's primary, validation-filtered, agreement and downstream results, independently checked Figure 2 against its source data, and inspected the PDF and ZIP. I did not rerun the recalibration optimizers, recompile Lean, or rebuild the PDF. This was one independent mock-review stage. All existing files remain unchanged.

**TLDR-end:** [ICML 2027: mock review and audit] **GO-AFTER-FIXES, 6/10, confidence 4/5.** Frontier-6 reproduces correctly. Fix the dominance-definition mismatch, Figure 2 geometry, equivalence language and stale anonymous supplement before submission.