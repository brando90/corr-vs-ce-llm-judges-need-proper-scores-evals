# Provenance of the three safety-judge citations, 11-28-2026

**Doc link:** <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/docs/notes/safety_judge_citations_provenance_28Nov2026.md>

**TLDR:** The paragraph "Rates computed from judge labels in safety evaluation" in `paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/11-supplementary-related-work.tex` (added in commit 809bb44) cites three papers. All three, and every number in the paragraph, were checked on 11-28-2026 against the publisher or arXiv landing page and abstract. The papers were not read in full; no body-level claim is made.

## What was read, where, and when (all 11-28-2026)

| Cited as | Source read | What the source says (abstract level) | Where the paragraph uses it |
|---|---|---|---|
| `mazeika2024harmbench`: Mazeika et al., HarmBench, ICML 2024 | <https://proceedings.mlr.press/v235/mazeika24a.html> (citation line only); arXiv:2402.04249 | Proceedings of the 41st International Conference on Machine Learning, PMLR 235:35181-35224, 2024. That HarmBench scores attacks with a classifier is also stated in the abstract of Gao (below), which uses "the HarmBench classifier". | The bib entry (volume 235, pages 35181 to 35224) and the sentence "HarmBench computes an attack success rate with a classifier judge". The second claim rests on Gao's abstract and on this repository's earlier reading of HarmBench, not on a fresh read of its body. |
| `schwinn2026coinflip`: Schwinn, Ladenburger, Beyer, Mofakhami, Gidel and Guennemann, "A Coin Flip for Safety", ICML 2026 | <https://proceedings.mlr.press/v306/schwinn26a.html>; <https://icml.cc/virtual/2026/poster/64013>; arXiv:2603.06594 | PMLR 306:108628-108645, 2026. The abstract states an audit "using 6642 human-verified labels", that the interaction of attack, model and data shifts often degrades judge performance to near random chance, and that many attacks inflate their success rates by exploiting judge insufficiencies. | `6{,}642` human-verified labels; "attack, model and data shifts together often degrade judge performance to near chance"; "many attacks inflate their reported success by exploiting judge errors". Bib volume 306, pages 108628 to 108645. |
| `gao2026jailbreakjudge`: Gao (Veyon Solutions), "How Reliable Is Your Jailbreak Judge?", arXiv:2606.25487 (submitted 2026-06-24, v2 2026-06-25) | <https://arxiv.org/abs/2606.25487> | The abstract states 596 human-labeled completions from the HarmBench classifier validation set; the dedicated classifier has precision 0.835 and recall 0.974; three LLM judges have precision 0.81 to 0.94 and recall 0.06 to 0.65; the same responses give very different attack success rates under different judges. | `596`; `0.835` and `0.974`; `0.81` to `0.94`; `0.06` to `0.65`; "very different attack success rates under different judges". |

The seven numbers in the paragraph are 6,642; 596; 0.835; 0.974; the range 0.81 to 0.94; the range 0.06 to 0.65; and the HarmBench volume and page span in the bibliography. Each one is in the table above and equals the abstract or citation line quoted there.

## What was not checked

- None of the three papers was read in full. The paragraph states only what the abstracts state. In particular it does not say what the audits leave open, and it does not claim that either audit scores judges against a rating distribution.
- The Schwinn et al. arXiv listing carries a v2 dated 15 Mar 2026; the PMLR abstract was read, not the arXiv text beyond the introduction snippets returned by search.
- The paper-level reading of HarmBench's classifier (a Llama-2-13B model) is from the HarmBench paper as read earlier in this project, not re-read on 11-28-2026.

## Where this is used

- `paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/11-supplementary-related-work.tex`, paragraph "Rates computed from judge labels in safety evaluation" (supplement only; the venue edition does not compile this file).
- `paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/00_main.bib`, keys `mazeika2024harmbench`, `schwinn2026coinflip`, `gao2026jailbreakjudge`.
