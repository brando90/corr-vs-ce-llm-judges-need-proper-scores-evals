# Experiment 65: recomputing Elangovan et al.'s Table 6 and worked example (11-28-2026)

**TLDR:** A script now in the repository recomputes the toy-example numbers of Elangovan et al. (ICLR 2025, arXiv:2410.03775v3, Appendices A.7 and A.8) that the paper's supplement and the notes quote. Kendall's tau-b (0.00 and 0.82), Spearman's rho (0.00 and 0.87) and the printed binned values (0.56 and 0.65) reproduce, but the binned values are the natural-log square-root distance that SciPy returns, not the base-2 divergence of their Eq. 2, which gives 0.46 and 0.64 on the same inputs. The printed Krippendorff's alpha of -0.06 for both judges is reproduced by no nominal, ordinal or interval calculation on any of four data layouts. Twelve tests pass and the script's output is identical on two runs.

**Status:** results (CPU; $0; deterministic arithmetic on a published three-item table; no sampling, so no intervals). Not pre-registered: the values were known from an earlier script before this folder existed, so there is no `PROTOCOL.md`. How to read the numbers: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md). Reproduce from the repository root: `python3 -I experiments/65_*/scripts/recompute_elangovan_table6.py` (exit code 0 when every check passes) and `python3 -B -m pytest -v -p no:cacheprovider experiments/65_*/tests`. Saved outputs: [`results/recompute_output.txt`](results/recompute_output.txt) and [`results/pytest_output.txt`](results/pytest_output.txt) (the pytest timing line differs between runs; everything else is identical).

## Why this folder exists

The supplement (`paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/11-supplementary-related-work.tex`, the paragraph on App. A.8) and the note `docs/notes/elangovan_li_summary_27Nov2026.md` (the Table 6 item and the item on their Eq. 2) quote numbers from this recomputation. Until 11-28-2026 the only script that produced them sat outside the repository, in a deliverables folder. The second Fable 5.2 (max effort) review of the three papers found no committed script behind them and pointed to the repository rule that every number in the paper is printed by a script in `experiments/`. This is that script, with a pytest file.

## What is computed

Inputs are their Table 5 (three items; three human labels per item; human median; a "good" and a "poor" model with one label per item), their Table 4 (the worked example in App. A.7, where the model gives two labels per item) and the code printed in App. A.7. The binned quantity pools every human label and every model label among items that share a human median, computes the Jensen-Shannon quantity per bin and averages with weights (items in the bin) / (all items).

| Quantity (good judge, poor judge) | Printed in their Table 6 | Recomputed here |
|---|---|---|
| Kendall's tau-b between human medians and model labels | 0.00, 0.82 | 0.0000, 0.8165 |
| Spearman's rho | 0.00, 0.87 | 0.0000, 0.8660 |
| Binned JS, natural-log square-root distance (what `scipy.spatial.distance.jensenshannon` returns, as in their App. A.7 code) | 0.56, 0.65 | 0.5641, 0.6536 |
| Binned JS, Eq. 2 as written (base-2 divergence) | not printed | 0.4591, 0.6394 |
| Krippendorff's alpha, each judge paired with the human medians: nominal, ordinal, interval | -0.06 and -0.06 | good -0.3636, +0.0833, +0.1176; poor -0.1538, +0.5707, +0.5455 |

Other data layouts for alpha (three human labels plus the model in each item; each human label paired with the model; humans only) also give no -0.06 for both judges; the full grid is in the saved output. Only the humans-only layout gives the same alpha for both judges, as the printed value does, and it gives -0.0435 (nominal), +0.2407 (ordinal) and +0.2500 (interval). For the App. A.7 worked example (their Table 4), the bin values are 0.311335 and 0.564143 (printed 0.31 and 0.56), the weighted total of square-root distances is 0.395605 and the weighted total of base-2 divergences is 0.246276. They print 0.39, which is the weighted sum of the rounded bin values (0.3933); the unrounded total rounds to 0.40.

## What this does and does not show

- The magnitudes printed in Table 6 and in the A.7 example come from the natural-log square-root distance, while Eq. 2 is written with base-2 logarithms and no square root. The two orderings agree in the toy example (the good judge scores lower under both), so their qualitative point about that example is unaffected; only the magnitudes differ.
- The alpha statement is limited to the layouts tried. It shows that the printed -0.06 is not the nominal, ordinal or interval alpha of each judge paired with the human medians (the layout the supplement names) and is not reproduced by three other natural layouts. It does not show that no software or layout can print -0.06; other missing-data or weighting conventions were not tried.
- The authors’ released implementation also calls SciPy’s default Jensen–Shannon distance and uses ordinal alpha for the paired human and machine medians. These agree with the corresponding settings above. [Authors’ source at revision 9b15f25](https://github.com/amazon-science/BeyondCorrelation/blob/9b15f25fdcb922a9934acb919504f5bb74351e5f/beyond_correlation/correlation_utils.py#L189-L212)
- There is no theorem in this folder. These are arithmetic checks of a published table, labelled "numerically checked"; Lean does not apply and nothing is added to `docs/LEAN_TODO.md`.
- The Table 2 numbers that the note also mentions (0.49 to 0.60, and the 0.42 and 0.22 of the caption example) were read from the PDF and are not computed here.

## Checks behind the implementation

- The Jensen-Shannon functions are compared with `scipy.spatial.distance.jensenshannon` (natural log and `base=2`) to 1e-12 on three probability pairs.
- The alpha function reproduces Krippendorff's (2011) four-coder, twelve-unit example (nominal 0.743, ordinal 0.815, interval 0.849), the hand-derived value -1/2 for two disagreeing units, and 1 for perfect agreement. The second reviewer's independent implementation (validated on the same example; its scripts are not committed) gave the same values on the four layouts here and, in a wider search of 372 configurations (more layouts, transposed layouts, the ratio metric), found none that gives -0.06 for both judges. An independent check with `krippendorff` 0.9.0 matched all 24 coefficients (two judges, four layouts, three metrics) to a tolerance of 1e-12.
- The two statements the script finds false (the printed binned values being Eq. 2's base-2 divergence, and the printed alpha being reproduced) are tested as failing cases, and a test confirms that the script exits with code 1 when a check fails.

## Files

- `scripts/recompute_elangovan_table6.py` (standard library only), `tests/test_recompute_elangovan_table6.py`, `results/recompute_output.txt`, `results/pytest_output.txt`.
