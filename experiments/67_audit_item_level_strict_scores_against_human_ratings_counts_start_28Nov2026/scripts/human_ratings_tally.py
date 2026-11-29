"""Experiment 67: which of the audit's 49 papers score a judge item by item against HUMAN ratings with a strictly proper score?

Why: the introduction and the supplement of the paper, and docs/STATE_OF_EVIDENCE.md, say that 43 of 49 papers meet no broad
distributional-comparison code, that 44 report no item-level strictly proper score, and that 45 (frozen preprint coding) or 44
(with the Li et al. proceedings paper) report none against human ratings. Experiments 43 and 54 print the first two counts; no
script printed the last two (reviewer A, Fable 5.2 max, 11-28-2026, finding M2). This script prints all of them.

Inputs, both read-only:
  * Experiment 43 papers.R (49 coded papers) through Experiment 54's strict_tally module, which also holds RECODE
    (the item-level strictly proper recode of the six broad-P papers, with evidence lines read on 11-27-2026).
  * The per-paper flag AGAINST_HUMAN below: is the item-level score computed against HUMAN ratings? One flag for the frozen preprint
    coding (the coding Experiment 54 used) and one for the coding that adds the proceedings version of Li et al.
    (Findings of EMNLP 2026, Appendix D.5, Table 9: squared error to human vote fractions, 50 prompts, five annotators).
    The flags are hand-coded, one coder; they restate what Experiment 54's evidence lines say about each paper's targets.

Deterministic: python3 -I -B human_ratings_tally.py   (no randomness; exit code 0 when every check passes, 1 otherwise).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "54_exp43_audit_strictly_proper_item_level_recode_start_27Nov2026"))
import strict_tally  # noqa: E402  (Experiment 54; also puts Experiment 43's papers.py on sys.path)

R = strict_tally.R
RECODE = strict_tally.RECODE

# arXiv id -> (against human ratings in the frozen preprint coding, against human ratings with the proceedings version, note)
AGAINST_HUMAN = {
    "2503.05965": (True, True, "Guerdan et al.: per-item KL and cross-entropy between human and judge response distributions (Experiment 54 evidence)."),
    "2505.12301": (True, True, "Chen et al.: per-item KL from the human rating distribution on SNLI/MNLI and SummEval (Experiment 54 evidence)."),
    "2503.03064": (True, True, "Wang, Zhang and Choi: squared error to mean encoded human preference on MT-Bench (ties scored 0.5; Section 4, Appendix D). This targets win probability with ties split evenly, not the three-way win/tie/loss distribution."),
    "2510.00263": (False, True, "Li et al.: preprint targets are Gemini-2.5-Flash persona votes, not human (Sec. 4; Experiment 54 evidence); the proceedings "
                                "version adds a human evaluation, App. D.5, Table 9 (50 prompts, five annotators, squared error to human vote fractions)."),
    "2610.37868": (True, True, "Lyu, Do and Pergola: annotation-level ranked probability score on ordinal labels (Experiment 54 evidence)."),
}


def pct(k, n):
    return f"{round(100 * k / n)}%"


def main(out=print):
    fails = []

    def check(name, ok):
        out(("PASS " if ok else "FAIL ") + name)
        if not ok:
            fails.append(name)

    n = len(R)
    broad = [r for r in R if "P" in r[5].split(",")]
    strict = [r for r in broad if RECODE[r[6]][0] == "P_strict"]
    ids_strict = {r[6] for r in strict}
    if set(AGAINST_HUMAN) != ids_strict:
        raise ValueError("Experiment 54's strict set changed; update AGAINST_HUMAN")
    human_preprint = [r for r in strict if AGAINST_HUMAN[r[6]][0]]
    human_proceedings = [r for r in strict if AGAINST_HUMAN[r[6]][1]]

    out(f"Papers coded (Experiment 43): {n}")
    out(f"Broad distributional-comparison code P (Experiment 43/54): {len(broad)}/{n}; none: {n - len(broad)}/{n} ({pct(n - len(broad), n)})")
    out(f"Item-level strictly proper score (Experiment 54 recode): {len(strict)}/{n}; none: {n - len(strict)}/{n} ({pct(n - len(strict), n)})")
    out(f"... against human ratings, frozen preprint coding: {len(human_preprint)}/{n}; none: {n - len(human_preprint)}/{n} ({pct(n - len(human_preprint), n)})")
    out(f"... against human ratings, with the Li et al. proceedings version (App. D.5, Table 9): {len(human_proceedings)}/{n}; none: {n - len(human_proceedings)}/{n} ({pct(n - len(human_proceedings), n)})")
    out("Per paper (strict item-level papers):")
    for r in strict:
        pre, post, note = AGAINST_HUMAN[r[6]]
        out(f"  - {r[0]} ({r[6]}): against human ratings, preprint coding: {'yes' if pre else 'no'}; with proceedings: {'yes' if post else 'no'}. {note}")
    differing = sorted(r[6] for r in strict if AGAINST_HUMAN[r[6]][0] != AGAINST_HUMAN[r[6]][1])
    out(f"Papers whose flag differs between the two codings: {differing}")
    out("")

    check("43 of 49 report no broad distributional comparison", n - len(broad) == 43)
    check("5 of 49 report an item-level strictly proper score, so 44 of 49 report none", len(strict) == 5 and n - len(strict) == 44)
    check("frozen preprint coding: 4 of 49 score against human ratings, so 45 of 49 report none",
          len(human_preprint) == 4 and n - len(human_preprint) == 45)
    check("with the proceedings version of Li et al.: 5 of 49 score against human ratings, so 44 of 49 report none",
          len(human_proceedings) == 5 and n - len(human_proceedings) == 44)
    check("the two codings differ in exactly one paper, Li et al. (2510.00263)", differing == ["2510.00263"])
    check("claimed-false: 'four of the five against human ratings' holds under the proceedings coding; it does not (five of five)",
          len(human_proceedings) != 4)
    check("claimed-false: '45 report none' holds under the proceedings coding; it does not (44)", n - len(human_proceedings) != 45)
    check("rounded percentages quoted in the supplement: 88%, 90%, 92%",
          (pct(43, n), pct(44, n), pct(45, n)) == ("88%", "90%", "92%"))
    if fails:
        out("FAILED: " + "; ".join(fails))
        return 1
    out("ALL CHECKS PASS (every check ran)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
