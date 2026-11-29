# Experiment 67: how many of the audit's 49 papers score a judge item by item against human ratings with a strictly proper score? (11-28-2026)

**TLDR:** A script now prints the counts that the introduction, the supplement and `docs/STATE_OF_EVIDENCE.md` quote about the 49-paper audit. Forty-three of 49 papers meet no broad distributional-comparison code (Experiments 43 and 54). Five of 49 report an item-level strictly proper score, so 44 report none (Experiment 54). Under the frozen preprint coding four of those five score against human ratings, so 45 of 49 report none against human ratings; with the proceedings version of Li et al. (Findings of EMNLP 2026, Appendix D.5, Table 9, a human evaluation) five of 49 do, so 44 report none. Before this folder, no script printed the 45 or the proceedings count. Eight tests pass and the script's output is identical on two runs.

**Status:** results (CPU; $0; counts over 49 hand-coded papers, no sampling, so no intervals). Not pre-registered: the numbers were already in the paper and the audit; this folder was written on 11-28-2026 after a Fable 5.2 (max effort; model and effort self-reported, unverified) review of commit 918245c found that no script printed two of them. How to read the numbers: [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md). Reproduce from the repository root: `python3 -I -B experiments/67_*/scripts/human_ratings_tally.py` (exit code 0 when every check passes) and `python3 -B -m pytest -v -p no:cacheprovider experiments/67_*/tests`. Saved outputs: [`results/tally_output.txt`](results/tally_output.txt) and [`results/pytest_output.txt`](results/pytest_output.txt) (the pytest timing line differs between runs; everything else is identical).

## What is computed

The script reads two frozen inputs without writing to them: Experiment 43's table of 49 coded papers (`papers.py`) and Experiment 54's recode of the six papers that carry the broad code P (`strict_tally.py`, dictionary `RECODE`). It adds one hand-coded flag per strict paper, "is the item-level score computed against human ratings", for two codings.

| Count | Value | Where it comes from |
|---|---|---|
| Papers coded | 49 | Experiment 43 |
| Broad distributional-comparison code P | 6 of 49; none 43 of 49 (88%) | Experiments 43 and 54 |
| Item-level strictly proper score | 5 of 49; none 44 of 49 (90%) | Experiment 54 recode |
| ... against human ratings, frozen preprint coding | 4 of 49; none 45 of 49 (92%) | this folder |
| ... against human ratings, with the Li et al. proceedings version | 5 of 49; none 44 of 49 (90%) | this folder |

The five strict papers are Guerdan et al., Chen et al., Wang, Zhang and Choi, Li et al. and Lyu, Do and Pergola. Wang, Zhang and Choi use squared error to the mean encoded MT-Bench preference. Scoring a tie as 0.5 targets win probability with ties split evenly. Different win/tie/loss distributions can share this target. [Section 4 and Appendix D](https://arxiv.org/html/2503.03064v1)

The flag is "yes" for all five except Li et al. under the frozen preprint coding, where the item-level targets are Gemini-2.5-Flash persona votes (Sec. 4 of the preprint, as Experiment 54 read it). The proceedings version adds Appendix D.5, a human evaluation (50 prompts, five annotators, Table 9: squared error 0.1029 for the Brier-reward model against human vote fractions), which turns Li et al.'s flag to "yes". The two codings therefore differ in exactly one paper, and 45 versus 44 is that one paper.

## What this does and does not show

- It makes the counts reproducible from committed code. It does not make the coding independent: the audit is a purposive convenience sample of 49 papers coded by one coder, and the per-paper flags restate what Experiment 54's evidence lines say about each paper's targets. The flags for Guerdan et al., Chen et al., Wang et al. and Lyu et al. were inherited from Experiment 54 when this folder was created; the Li et al. flags rest on Experiment 54's reading of the preprint and on Appendix D.5 of the proceedings PDF, which the first Fable 5.2 reviewer re-read on 11-28-2026 (five annotators, 50 prompts, Table 9).
- Experiment 54's frozen README and `strict_tally.py` still say that the Li et al. votes are "not human", which is right for the preprint. This folder carries the proceedings amendment instead of editing the frozen folder.
- No theorem is stated here; the checks are counts, and nothing is added to `docs/LEAN_TODO.md`.
- The statements "four of the five against human ratings" and "45 report none" are tested as failing cases under the proceedings coding.

## Files

- `scripts/human_ratings_tally.py` (standard library only; imports Experiments 43 and 54 read-only), `tests/test_human_ratings_tally.py`, `results/tally_output.txt`, `results/pytest_output.txt`, `HOW_TO_READ_RESULTS.md`.
