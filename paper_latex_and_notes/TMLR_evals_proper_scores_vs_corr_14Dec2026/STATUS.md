# STATUS: TMLR evals draft (updated 14 Dec 2026, 4:21 AM PST)

DONE
- Draft v1: 14 pages (about 11 pages of main text, then references and appendix). Built with pdflatex/latexmk: 0 overfull boxes, 0 undefined references or citations.
- Every number in the tables comes from scripts/make_tables.py, which reads committed results. The prose numbers were spot-checked against the experiment READMEs and results files.
- QA (raw reviews in qa/): Cursor CLI GO-AFTER-FIXES; Gemini (agy) GO-AFTER-FIXES.
- Consensus fixes applied:
  - Title and abstract scoped to as-is selection in miscalibrated pools. The abstract now states the 76-84% Humicroedit share, the accuracy tie and the Exp 96 INCONCLUSIVE.
  - "Design informed by Exp 92/93" now appears next to CONFIRMED (intro and results). Table 1 marks the Exp 94 amendments.
  - Lean labels corrected:
    - contribution 1 says the pairwise bound is [L] and the average is [P];
    - Prop. 1 label-noise scaling is now [P] (population only), with label_corr_same_order [L] for order preservation;
    - Prop. 3 (toy) states the three orders, with the monotone step [P];
    - Prop. 4 conditions added (N>=1, w>0, ties counted as wrong; Delta>0 and delta in (0,1) for the sample-size bound);
    - the appendix Lean table has a caption, a label and file pointers.
  - H3 and conclusion reworded: non-significance is not equivalence. Equivalence is shown only on POPQUORN (Exp 93) and Humicroedit vs Spearman (Exp 94). The unadjusted Pearson intervals exclude 0 on SBIC and DynaSent R1.
  - Exp 96 at n=25 now reports Pearson (2 of 4) alongside Spearman (4 of 4).
  - Numeric and table notes:
    - the incompatible TVD/nRPS ratio was dropped;
    - SBIC 99.996% note;
    - the Table 4 column 4 and column 5 bolding is explained;
    - the MHS realized budget (88.7 mean, 81 min) is noted;
    - the Exp 97 random-stream note (+6.68 vs Exp 94's +6.78) is in the caption.
  - Specs added: the frontier judge list, the H2 agreement statistic (a_i = max_k h_ik, terciles), and H5. The unreported B2 selector was removed. The appendix smoothing formula was fixed.
  - Related work:
    - added Li et al. 2025 (arXiv 2510.00263), Bavaresco et al. 2025 (JUDGE-BENCH, ACL), Baan et al. 2022 (EMNLP), and Murphy 1973 and 1988;
    - the Guo (ECE is not proper) and Cronbach-Meehl (criterion vs construct validity) wording was corrected.

OPEN (not done)
- No second QA round on v1.
- Gemini's minor items not applied:
  - the Exp 93 p-values use k/1000 with no +1 floor. Holm decisions are unchanged, per the Exp 93 README. The methods text states the floor convention, which holds for Exp 94/96/97.
  - the full prompts/rubrics are not reproduced in the paper. They are in the experiment folders.
- Not a submission: the venue formatting is the TMLR preprint style.
