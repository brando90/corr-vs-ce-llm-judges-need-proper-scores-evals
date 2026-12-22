# Independent Round 9 Cross-Family QA & Mock ICML 2027 Submission Review (Google Gemini Neon High)

- **Executive Verdict:** `GO-AFTER-FIXES`
- **Mock ICML 2027 Score:** **7 / 10 (Accept)** (rising to **7.5–8 / 10** after resolving the 3 blockers and minor fixes below).
- **Blockers:**
  1. `scripts/make_phase_figure.py` & `figures/fig_phase_diagram.tex`: `99 Arena (OW)` overlaps y-axis `50` tick; top-right legend touches right frame; Panel (b) tiny-bar clamp `xb = xa + 0.02` flips tiny negative values (`FRANK 2p = -0.004`, `Arena 2p = -0.11`) rightward across `x0` and prints `-0.0`.
  2. `experiments/114_.../RESULTS.md:21`: 5 columns of `claude-sonnet-5-5` row disagreed with `exp114c_results.json` (verified ground truth: `CE=1.109`, `TVD=59.92`, `3-Way Acc=46.5%`, `Linear kappa=0.166`, `Mean [L, T, R]=[0.405, 0.119, 0.476]`).
  3. `icml2027_anonymous_supplement.zip`: stale (`13:36` build predating `Exp 114c` and `Figure 2`; rebuild after fixes).
- **High-Leverage Minor Fixes:**
  1. Raise `y_max_s = symlog(105.0)` in `make_phase_figure.py` to avoid clipping `Exp 100` upper CI (`93.18`); disclose Exp 106 gray/blue dot colors and `0 to +1 sp` shaded band in Figure 2 caption; rename `CodeSpec` to `CodeSpec (All-11)`.
  2. Update Table 1 (`sections/01_intro.tex:49`) to include `114c` (`114b/c: 5--6/3 cos.`).
  3. Add 4 benchmark citations (`HelpSteer2`, `SummEval`, `XSumFaith`, `FRANK`) to `refs.bib` if space allows, and expand key acronyms (`LODO`, `ECE`, `SBIC`) where space permits.
- **Verified Passing:** Frozen `Exp 114` `verify_freeze()` + `0` Git diffs; `Exp 114c` `540/540` valid simplexes & `100%` `.tex` number match (`266/266` `verify_numbers.py`); `20/20` Exp 106 cells, `5/5` preregistered points, `3/3` dispersion bars, and `9/9` CV5 bars exact; `<= 8`p main body (`0` lines on p. 9); `0` double-blind leaks.
