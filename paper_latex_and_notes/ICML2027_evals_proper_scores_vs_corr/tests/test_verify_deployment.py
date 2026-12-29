"""Mutations of deployment prose, tables and aggregate receipts only."""

import copy
import importlib.util
from pathlib import Path
import re
import subprocess
import sys

import pytest

PAPER = Path(__file__).resolve().parents[1]
SCRIPT = PAPER / "scripts/verify_deployment.py"
spec = importlib.util.spec_from_file_location("verify_deployment", SCRIPT)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
TEXT = (PAPER / "sections/C_deployment.tex").read_text(encoding="utf-8")
DATA = check.load()


def test_clean_manuscript_and_receipts():
    check.verify(TEXT, DATA)
    # Newlines and unrelated prose may contain the same numbers.
    check.verify(
        "A separate section has 0.1980.\n" + TEXT.replace("RPS selector", "RPS\nselector"), DATA
    )


def test_each_numeric_entry_in_every_row_is_checked_locally():
    count = 0
    # Ignore unrelated tables (e.g. Exp 145, checked by verify_numbers.py) elsewhere in the deployment appendix.
    scoped_tex = TEXT.split(r"\paragraph{Margin-corrected abstention across multiple splits (145).}")[0]
    body = "\n".join(re.findall(r"\\begin\{tabular\}\{[^{}]*\}(.*?)\\end\{tabular\}", scoped_tex, re.S))
    for match in re.finditer(r"(?m)^([^&\n]+?) & (.+?) \\\\$", body):
        if match[1] not in {v for labels in check.PANELS.values() for v in labels.values()}:
            continue
        for number in re.finditer(r"[-+]?\d+(?:,\d{3})*(?:\.\d+)?", match[2]):
            start = TEXT.index(match[0]) + match.start(2) - match.start() + number.start()
            stop = start + len(number[0])
            altered = TEXT[:start] + "77777" + TEXT[stop:]
            with pytest.raises(ValueError, match="table"):
                check.verify(altered, DATA)
            count += 1
    assert count == 7 * 6 + 6 * 5


@pytest.mark.parametrize(
    "old,new",
    [
        ("Groups & Deployments", "Deployments & Groups"),
        ("Gain over reuse", "Gain over constant"),
        ("Frontier FRANK &", "Open-weight FRANK &"),
        ("0.17716 & 0.25810", "0.25810 & 0.17716"),
        ("2,000 draws from the validation", "3,000 draws from the validation"),
        ("100 distinct items", "50 distinct items"),
        ("nine cumulative-logit maps", "six cumulative-logit maps"),
        ("lower than the constant's", "higher than the constant's"),
        ("10^{-12}", "10^{-6}"),
        ("over 20 comparisons", "over 19 comparisons"),
        ("Only ten test blocks", "Only nine test blocks"),
        ("cost 45.69 points more", "saved 45.69 points more"),
        ("[41.96,49.60]", "[41.96,49.06]"),
        ("p=0.0040", "p=0.0068"),
        ("saved 16.19", "saved 32.17"),
        ("32.17 on HelpSteer3", "32.17 on HelpSteer2"),
        ("[27.23,41.73]", "[27.23,41.37]"),
        ("p<0.01", "p>0.01"),
        ("None of 12 comparisons", "One of 12 comparisons"),
        ("All four selectors fell back", "Three selectors fell back"),
        ("from 0.548 to 0.500", "from 0.500 to 0.548"),
        ("4.09 percentage points", "5.58 percentage points"),
        ("5.58 and 4.05", "4.05 and 5.58"),
        ("1,339 of 1,364", "1,364 of 1,339"),
        ("$-8.17$", "$+8.17$"),
        ("[-16.92,-0.67]", "[-16.92,0.67]"),
        ("p=0.1980", "p=0.0330"),
        ("ten multi-vote tests", "five multi-vote tests"),
        ("all 55 FRANK draws", "all 54 FRANK draws"),
        ("increased loss by 0.23", "decreased loss by 0.23"),
        ("[0.07,0.38]", "[-0.38,-0.07]"),
        ("p=0.0368", "p=0.0462"),
        ("11.84 and 10.15", "10.15 and 11.84"),
        ("both $p=0.0020$", "both $p=0.0010$"),
        ("RPS picked the same judges", "RPS picked different judges"),
        ("15.57 percentage points", "7.89 percentage points"),
        ("one vote per battle", "two votes per battle"),
        ("but still cost 0.84", "and saved 0.84"),
        ("0.55 and 0.49", "0.49 and 0.55"),
        ("separate five-test family", "joint five-test family"),
        ("same six multi-vote panels", "same seven multi-vote panels"),
        ("sampling 60 and 40", "sampling 40 and 60"),
        ("100-vote constant", "60-vote constant"),
        ("18 comparisons", "6 comparisons"),
        ("the only gain over reuse", "the only loss over reuse"),
        ("869 of 900", "900 of 900"),
        ("just one rejection", "just two rejections"),
        ("0.016-point cost", "0.016-point gain"),
        ("omit variation", "include variation"),
        ("cannot isolate the effect", "can isolate the effect"),
    ],
)
def test_claims_need_their_own_evidence(old, new):
    assert old in TEXT
    # Correct values in a comment or another experiment cannot rescue the claim.
    mutated = TEXT.replace(old, new, 1) + "\n% " + old + "\n"
    with pytest.raises(ValueError):
        check.verify(mutated, DATA)


def test_hiding_claims_and_duplicating_rows_fails():
    line = next(line for line in TEXT.splitlines() if line.startswith("XSumFaith &"))
    for replacement in ("% " + line, line + "\n" + line):
        with pytest.raises(ValueError):
            check.verify(TEXT.replace(line, replacement, 1), DATA)
    with pytest.raises(ValueError):
        check.verify(TEXT.replace("On all 55 FRANK", "%On all 55 FRANK"), DATA)


def test_no_claim_can_be_satisfied_by_another_experiment():
    line = next(line for line in TEXT.splitlines() if line.startswith("On all 55 FRANK"))
    with pytest.raises(ValueError):
        check.verify(TEXT.replace(line, "") + "\n" + line, DATA)


@pytest.mark.parametrize(
    "n,parts,bad",
    [
        (137, "bootstrap", 2000),
        (137, "folds", 4),
        (137, "panels.humicroedit.policies.calibrated_pearson_fallback.fallback", 1999),
        (137, "panels.helpsteer3.target_gain_sp.constant.positive", False),
        (137, "panels.frank.target_gain_sp.calibrated_spearman_fallback.p_holm", 0.01),
        (137, "panels.helpsteer2.threshold", 2),
        (139, "holm_families.multi_vote", ["xsumfaith", "arena"]),
        (139, "panels.arena.single_vote_diagnostic", False),
        (139, "panels.xsumfaith.target_gain_sp.constant.p", 0.0001999800019998),
        (139, "panels.frank.policies.calibrated_proper_fallback.rejected_better_than_constant", 54),
        (139, "panels.frank.policies.calibrated_mean_error.selected_judge_differs_from_proper", 1),
        (141, "config.acceptance_votes", 50),
        (141, "panels.frank_open.inputs_sha256.validation_mask", "wrong"),
        (141, "panels.helpsteer3.policies.always60.target_harms", 0),
        (141, "panels.xsumfaith.policies.reuse100.loss.estimate", 0.1),
        (141, "panels.frank_frontier.target_gain_sp.always60.p_holm", 1.0),
    ],
)
def test_corrupt_aggregate_cannot_pass(n, parts, bad):
    data = copy.deepcopy(DATA)
    ref = data[n]
    *keys, key = parts.split(".")
    for k in keys:
        ref = ref[k]
    assert ref[key] != bad
    ref[key] = bad
    with pytest.raises(ValueError):
        check.verify(TEXT, data)


def test_missing_study_and_cli(tmp_path):
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), "--repo", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode and "results137.json" in result.stderr
