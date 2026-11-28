"""Amendment of 11-28-2026 to Experiment 43's coding.

papers.py and tally.py are NOT edited, because Experiments 45 (compare_with_exp43.py) and 54 (strict_tally.py) read papers.py and their saved
outputs quote its codes. This script applies the amended codes on top of papers.R and prints the amended tally with tally.py's own printer.

Amended codes (second mega QA, 11-28-2026; each checked against the paper itself on 11-28-2026):
  2410.03775 Elangovan et al., "Beyond Correlation": P,C,K -> P,A,C,K. The paper reports percentage agreement (Section 3, "% Agreement" columns of Tables 1 and 3).
  2510.00263 Li et al., "Judging with Confidence": P -> P,A. The paper reports agreement, precision, recall and F1 against human labels on PandaLM (Section 5.3, Table 3).
Amended venue label (arXiv v1 of 2610.37868 was submitted 2026-10-29, not 2026-10-27):
  2610.37868 Lyu, Do and Pergola: "arXiv (27 Oct 2026)" -> "arXiv (29 Oct 2026)".

Run: python3 amendment_11-28-2026.py     Deterministic; prints the amended tally and table, then the self-check; exits 1 if the self-check fails.
"""
import contextlib
import io
import sys

import papers
import tally

AMEND_CODES = {"2410.03775": "P,A,C,K", "2510.00263": "P,A"}
AMEND_VENUE = {"2610.37868": "arXiv (29 Oct 2026)"}


def amended_rows():
    rows = []
    for name, year, venue, group, metrics, codes, pid in papers.R:
        rows.append((name, year, AMEND_VENUE.get(pid, venue), group, metrics, AMEND_CODES.get(pid, codes), pid))
    return rows


def run(rows):
    buf = io.StringIO()
    old = tally.R
    tally.R = rows
    try:
        with contextlib.redirect_stdout(buf):
            tally.main()
    finally:
        tally.R = old
    return buf.getvalue()


def main():
    before = run(papers.R).splitlines()
    after_text = run(amended_rows())
    after = after_text.splitlines()
    print(after_text, end="")
    diff = [(i, a, b) for i, (a, b) in enumerate(zip(before, after)) if a != b]
    ok = len(before) == len(after)
    kinds = []
    for i, a, b in diff:
        if a.startswith("  raw agreement/accuracy (A): 24/49 = 49%") and b.startswith("  raw agreement/accuracy (A): 26/49 = 53%"):
            kinds.append("A count")
        elif a.startswith("  group X") and "A=3" in a and "A=5" in b:
            kinds.append("group X row")
        elif a.startswith("| ") and b.startswith("| ") and a.split(" | ")[1] == b.split(" | ")[1]:
            kinds.append("table row " + a.split(" | ")[0].strip("| "))
        else:
            ok = False
    expected = ["A count", "group X row", "table row 43", "table row 47", "table row 48"]
    ok = ok and kinds == expected
    print()
    print("SELF-CHECK", "PASS" if ok else "FAIL",
          "- lines that differ from the original tally:", ", ".join(kinds) if kinds else "none",
          "(expected: " + ", ".join(expected) + "); the 43 of 49, 29 of 30 and 13 of 13 counts are unchanged")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
