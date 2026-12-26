"""Source-level regression tests. The builder checks the final PDF on every run."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import shutil

import pytest

PAPER = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("edition", PAPER / "scripts/build_review_edition.py")
edition = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(edition)


def test_retained_inputs_and_aggregates(tmp_path):
    edition.write_inputs(PAPER, tmp_path)
    text = "\n".join(p.read_text() for p in tmp_path.rglob("*.tex"))
    assert text.count(edition.NOTE) == 1
    assert not (tmp_path / "figures/fig_dispersion_recal.tex").exists()
    for excluded in ("CodeSpec", "S45", "8/8 agreement", "17 families", "seven archive",
                     "0.50/0.46", "tab:exp126", "tab:exp128", "tab:exp131", "meta-analysis (16--25",
                     "+12.78/+8.66", "+10.16/+8.08", "131B", "131C"):
        assert excluded.lower() not in text.lower()
    for retained in ("131A", "app:singlebudget", "tab:exp115", "tab:exp125", "tab:exp127",
                     "tab:exp129", "tab:exp130", "tab:prereg", "tab:meta16", "18-set sensitivity"):
        assert retained in text
    for same in ("refs.bib", "generated/tab_prereg.tex", "sections/02_theory.tex",
                 "figures/fig_phase_diagram.tex", "figures/fig_forest_h4.tex"):
        assert (tmp_path / same).read_bytes() == (PAPER / same).read_bytes()


def test_new_appendix_is_kept_without_stale_files(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    for folder in ("figures", "generated", "sections"):
        shutil.copytree(PAPER / folder, source / folder)
    for ext in (".bib", ".bst", ".sty", ".tex"):
        for path in PAPER.glob("*" + ext):
            shutil.copyfile(path, source / path.name)
    root = source / "main.tex"
    text = root.read_text().replace(r"\end{document}", "\\input{sections/new}\n\\end{document}")
    root.write_text(text)
    (source / "sections/new.tex").write_text(r"\section{New appendix}")
    (source / "sections/stale.tex").write_text("CodeSpec")
    (source / "main.pdf").write_bytes(b"preexisting")
    edition.write_inputs(source, tmp_path / "review")
    assert (tmp_path / "review/sections/new.tex").read_text() == r"\section{New appendix}"
    assert not (tmp_path / "review/sections/stale.tex").exists()
    assert not (tmp_path / "review/main.pdf").exists()
    assert root.read_text() == text
    assert (source / "main.pdf").read_bytes() == b"preexisting"
    (source / "sections/new.tex").write_text("17 families")
    with pytest.raises(ValueError, match="Excluded marker"):
        edition.write_inputs(source, tmp_path / "invalid")


def test_changed_anchor_cannot_silently_drop_material():
    text = (PAPER / "sections/A_appendix.tex").read_text()
    with pytest.raises(ValueError, match="Expected one match"):
        edition.trim_ledger(text.replace("111 & CodeSpec", "111 & Other"))
    with pytest.raises(ValueError, match="Expected one match"):
        edition.trim_ledger(text + text)


def test_nonempty_output_refused(tmp_path):
    existing = tmp_path / "main.pdf"
    existing.write_bytes(b"unrelated")
    with pytest.raises(ValueError, match="empty directory"):
        edition.build(tmp_path)
    assert existing.read_bytes() == b"unrelated"
