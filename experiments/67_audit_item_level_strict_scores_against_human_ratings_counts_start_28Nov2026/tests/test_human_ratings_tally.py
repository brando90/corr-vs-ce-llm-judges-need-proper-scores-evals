"""Deterministic pytest checks for scripts/human_ratings_tally.py (Experiment 67).

Run from the repository root:  python3 -B -m pytest -q -p no:cacheprovider experiments/67_*/tests
Every statement that the script finds false is tested as a failing case (the assertion is that the claim fails).
"""
import hashlib
import importlib.util
import pathlib

import pytest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "human_ratings_tally.py"
_spec = importlib.util.spec_from_file_location("human_ratings_tally", SCRIPT)
t = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t)

EXP_DIR = SCRIPT.parents[2]
READ_ONLY_INPUTS = [
    next(EXP_DIR.glob("43_*/papers.py")),
    next(EXP_DIR.glob("54_*/strict_tally.py")),
]


def run_main():
    lines = []
    code = t.main(out=lines.append)
    return code, lines


def counts():
    strict = [r for r in t.R if "P" in r[5].split(",") and t.RECODE[r[6]][0] == "P_strict"]
    pre = [r for r in strict if t.AGAINST_HUMAN[r[6]][0]]
    post = [r for r in strict if t.AGAINST_HUMAN[r[6]][1]]
    return len(t.R), len(strict), len(pre), len(post)


def test_counts_match_the_paper_statements():
    n, strict, pre, post = counts()
    assert (n, strict, pre, post) == (49, 5, 4, 5)
    assert (n - strict, n - pre, n - post) == (44, 45, 44)


def test_claimed_false_statements_fail():
    n, strict, pre, post = counts()
    assert not (post == 4)  # "four of the five against human ratings" is the frozen preprint coding only
    assert not (n - post == 45)  # "45 report none" is the frozen preprint coding only
    assert not (pre == 5)  # the preprint coding does not count Li et al.


def test_the_two_codings_differ_only_in_li_et_al():
    differing = [p for p, (pre, post, _) in t.AGAINST_HUMAN.items() if pre != post]
    assert differing == ["2510.00263"]
    assert t.AGAINST_HUMAN["2510.00263"][:2] == (False, True)


def test_percentages():
    assert (t.pct(43, 49), t.pct(44, 49), t.pct(45, 49)) == ("88%", "90%", "92%")


def test_output_is_deterministic_and_exit_code_zero():
    code1, lines1 = run_main()
    code2, lines2 = run_main()
    assert code1 == 0 and code2 == 0
    assert lines1 == lines2
    assert lines1[-1] == "ALL CHECKS PASS (every check ran)"


def test_script_exits_one_when_a_flag_changes(monkeypatch):
    flags = dict(t.AGAINST_HUMAN)
    pre, post, note = flags["2503.05965"]
    flags["2503.05965"] = (False, post, note)  # pretend Guerdan et al. is not against human ratings under the preprint coding
    monkeypatch.setattr(t, "AGAINST_HUMAN", flags)
    code, lines = run_main()
    assert code == 1
    assert any(line.startswith("FAIL ") for line in lines)


def test_script_refuses_when_the_strict_set_changes(monkeypatch):
    recode = dict(t.RECODE)
    arxiv_id = "2503.03064"
    recode[arxiv_id] = ("P_div",) + tuple(recode[arxiv_id][1:])
    monkeypatch.setattr(t, "RECODE", recode)
    with pytest.raises(ValueError, match="strict set changed"):
        run_main()


def test_inputs_are_read_only():
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    before = [digest(p) for p in READ_ONLY_INPUTS]
    run_main()
    assert [digest(p) for p in READ_ONLY_INPUTS] == before
