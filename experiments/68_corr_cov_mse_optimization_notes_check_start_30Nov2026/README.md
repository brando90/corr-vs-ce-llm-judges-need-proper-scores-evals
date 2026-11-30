# Experiment 68: what optimizing correlation, covariance and MSE identifies (claim check)

**TLDR:** This folder checks Brando's three handwritten pages (11-30-2026) and the five claims C1 to C5 made in reply to them. The question is what optimizing correlation, covariance or mean squared error (MSE) identifies when the target is the conditional rating distribution p*(r | x). All five claims hold, with precision fixes: a nonconstant conditional mean is needed, covariance has no maximizer only on a scale-closed class, the standardized identity uses population standard deviations, and raw sample MSE has floor E Var(Y|x), reached by a degenerate judge. Brando's conclusion is correct, and four of his intermediate steps are wrong. Checks: 45 Lean theorems (zero `sorry`, standard axioms only) and 35 of 35 numerical checks pass. Read [`analysis.md`](analysis.md).

Status: complete 11-30-2026. CPU only, \$0. This is mathematics, not an empirical claim, and it uses no human-rating data.

| Path | Content |
|---|---|
| [`transcription.md`](transcription.md) | Transcription of the three pages (uncertain words marked `[?]`) |
| [`analysis.md`](analysis.md) | Per-claim verdicts, corrections, Lean theorem names, status labels |
| [`numerics/check_claims.py`](numerics/check_claims.py) | Deterministic checks (seed 20261130, exact fractions where rational, tolerance 1e-9 otherwise); [`output_run1.txt`](numerics/output_run1.txt) and [`output_run2.txt`](numerics/output_run2.txt) are identical |
| [`tests/test_check_claims.py`](tests/test_check_claims.py) | pytest: all checks pass, output identical over two runs |
| [`lean/`](lean/) | `CorrCovMse/Basic.lean` (C1, C2), `CorrCov.lean` (C3, C4), `Scores.lean` (Brier, RPS, C5), `Pages.lean` (steps from the pages); `Axioms.lean`; build and `#print axioms` outputs. Lean 4.36.0, Mathlib `fc4f59e5` (`lake-manifest.json`), build command `lake exe cache get && lake build && lake env lean Axioms.lean` |

**Pending:** the page images are not on the box yet. Once they are re-uploaded, they go here as `page1.jpg`, `page2.jpg` and `page3.jpg`. The transcription and the line-by-line table in `analysis.md` were made from the photos before then.
