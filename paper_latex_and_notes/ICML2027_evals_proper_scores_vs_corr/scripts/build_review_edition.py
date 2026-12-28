#!/usr/bin/env python3
"""Build the blinded edition separately from the full analysis record.

Run python3 scripts/build_review_edition.py --outdir PATH with an empty or new
directory. Requires latexmk, pdfLaTeX, BibTeX and Poppler's pdftotext/pdfinfo.
The output contains only paper inputs and main.pdf. Build files stay temporary.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

PAPER = Path(__file__).resolve().parents[1]
NOTE = (
    r"\paragraph{Scope of this edition.} We omit an auxiliary human-rating study "
    "and analyses that use its ratings because we could not verify the applicable "
    "institutional review and permissions for public release. "
    "The thirteen preregistered tests and the 16-dataset synthesis use other data."
)
# Also catch mixed results that do not name the omitted study in the manuscript.
EXCLUDED = re.compile(
    r"code[\s_-]*spec|(?:exp(?:eriment)?[.~\s]*)111\b|\bS45\b|"
    r"\b(?:131[BC]|archive_oos_7|all_oos_8)\b|seven archive|8/8 agreement of averages|"
    r"\b17 families\b|(?:all|dedup)\\?_(?:2[1-5])\b|"
    r"\b(?:2[1-5])-set\b|(?:/Users|/home|/private/tmp|/tmp|/dfs|/lfs)/",
    re.I,
)


def once(text: str, pattern: str, replacement: str = "") -> str:
    """Refuse to silently produce an incomplete edition when a source changes."""
    result, count = re.subn(pattern, lambda _: replacement, text, flags=re.M)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern!r}, found {count}")
    return result


def literal(text: str, old: str, new: str = "") -> str:
    return once(text, re.escape(old), new)


def trim_ledger(text: str) -> str:
    text = literal(text, r"\paragraph{Status of every analysis.}",
                   NOTE + "\n\n" + r"\paragraph{Status of every analysis.}")
    text = literal(text, "(101b--h: +99--117)", "(+99--100)")
    text = literal(text, "16--25 sets", "16 and 18 sets")
    text = once(text, r"^111 & CodeSpec.*\n")
    text = literal(text, "7-set dispersion", "dispersion")
    text = literal(text, "119--123, 125--128 & Lean + 12p/7p/3p/8p",
                   "119--123, 125, 127 & Lean + 12p/7p")
    text = once(text, r", cohort RMSE .*?$", r" \\")
    text = literal(text, r"131 & Lean (131A), 8 OOS (131B), 17p (131C) & Lean + \posthoc\ exploratory",
                   r"131A & Simplex constraints & Lean")
    return once(text, r"; zero-refit Exp~116 diagnostic .*?$", r" \\")


def trim_appendix(text: str) -> str:
    text = literal(text, "Additional Stress Tests and Frontier Extensions (Exps~98--131)",
                   "Additional Stress Tests and Frontier Extensions")
    # Remove whole objects, including their labels. Anchor on environments and
    # identifiers rather than numbers assigned to lines, pages or tables.
    for tag in ("126", "128"):
        text = once(text, r"^\\begin\{table\}\[ht\]\n\\centering\n\\caption\{Exp~" + tag
                    + r" [^\n]+\n\\label\{tab:exp" + tag + r"\}\n(?:(?!^\\begin\{table\})[\s\S])*?^\\end\{table\}\n")
    text = once(text, r"^\\subsection\{Post Hoc Multi-Frontier .*?\(Exp~111\)\}\n"
                r"\\label\{app:exp111\}\n(?:(?!^\\subsection)[\s\S])*?^\\end\{table\}\n")
    # Drop sensitivities stored with mixed-source estimates. Retain the
    # 16/18-set syntheses and the separate preregistered individual results.
    for experiment in ("113A", "117", "109"):
        text = once(text, " Adding Exp~" + experiment + r" .+$")
    text = once(text, r" Adding Exp~114 .+?(?= In Exp~115B )")
    text = literal(text, " and 25-Set Sensitivity (Exp~101h)")
    text = once(text, r"^The 25 dataset--pool evaluations .*\nGrouping by family gives .*\n")
    text = once(text, r"^\\begin\{figure\}\[ht\]\n\\centering\n"
                r"\\input\{figures/fig_dispersion_recal.tex\}\n.*\n"
                r"\\label\{fig:dispersion\}\n\\end\{figure\}\n")
    text = once(text, r"^CodeSpec S45 \(Exp~111\).*\n")
    text = literal(text, r", Leaderboard Calibration, and Two-Stage Cascades (Exp~126)")
    text = literal(text, "app:exp125_126", "app:exp125")
    text = literal(text, r"\Cref{tab:exp125,tab:exp126} close additional Reviewer-2 and deployment questions. "
                   r"\emph{All empirical arms of Exps~125--126 are \posthoc\ exploratory}",
                   r"\Cref{tab:exp125} reports exploratory \posthoc\ analyses")
    text = once(text, r" Third, Exp~126A .+$")
    text = literal(text, r", Cost-Pareto Routing \& Preference (Exp~128)")
    text = literal(text, "app:exp124_127_128", "app:exp124_127")
    text = literal(text, r" \& Exp~128 (\posthoc, exploratory; \cref{tab:exp128})")
    text = once(text, r" In Exp~128A .+$")
    text = literal(text, "The original 8/8 agreement of averages does not establish a reliable switching rule.",
                   "Agreement on average gains does not establish a reliable switching rule for a single sample.")
    # Do not touch the 131A theorems, the single-budget study or later appendices.
    return once(text, r"^\\paragraph\{Scope of the diagnostic\.\}\n"
                r"(?:(?!^\\subsection)[\s\S])*?^\\label\{tab:exp131\}\n"
                r"(?:(?!^\\begin\{table\})[\s\S])*?^\\end\{table\}\n")


def transform(name: str, text: str) -> str:
    if name == "main.tex":
        # Avoid variable dates and an ID that depends on the build directory.
        text = literal(text, r"\documentclass{article}",
                       "\\ifdefined\\pdfinfoomitdate\\pdfinfoomitdate=1\\pdftrailerid{}\\fi\n"
                       r"\documentclass{article}")
    elif name == "sections/04b_stress_tests.tex":
        text = once(text, r"^Its predictions and held-out gains .* \(131B\)\.\n")
    elif name == "sections/06_limits.tex":
        text = once(text, r"^The diagnostic classified 13/13 train, .*seven archive.*$",
                    "The diagnostic classified the average gains in all 13 development pools "
                    "and the prospective pool (117), with no guarantee for one sample.")
        text = once(text, r"^Grouping the broader analysis into 17 families .*\n")
    elif name == "sections/A_appendix.tex":
        text = trim_ledger(text)
    elif name == "sections/B_overnight_appendix.tex":
        text = trim_appendix(text)
    check_scope(name, text)
    return text


def check_scope(name: str, text: str) -> None:
    match = EXCLUDED.search(text)
    if match:
        raise ValueError(f"Excluded marker {match[0]!r} in {name}")


def write_inputs(src: Path, dest: Path) -> None:
    """Follow only the retained TeX inputs. Never copy previous build products."""
    pending = ["main.tex", "refs.bib", "icml2027.bst", "icml2027.sty",
               "algorithm.sty", "algorithmic.sty", "fancyhdr.sty"]
    written = set()
    while pending:
        name = pending.pop()
        if name in written:
            continue
        source = src / name
        if Path(name).is_absolute() or source.resolve() != source or not source.is_file():
            raise ValueError(f"Invalid or missing paper input {name!r}")
        text = transform(name, source.read_text(encoding="utf-8"))
        if name.endswith(".tex"):
            active = re.sub(r"(?<!\\)%.*$", "", text, flags=re.M)
            for target in re.findall(r"\\(?:tabinput|input|include)\{([^{}]+)\}", active):
                pending.append(target if target.endswith(".tex") else target + ".tex")
        out = dest / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        written.add(name)
    if not {"sections/04b_stress_tests.tex", "sections/06_limits.tex",
            "sections/A_appendix.tex", "sections/B_overnight_appendix.tex"} <= written:
        raise ValueError("Expected manuscript sections missing from main.tex")


def compile_pdf(root: Path) -> dict:
    env = dict(os.environ, TZ="UTC", SOURCE_DATE_EPOCH="946684800", FORCE_SOURCE_DATE="1")
    proc = subprocess.run(["latexmk", "-norc", "-pdf", "-no-shell-escape", "-halt-on-error",
                           "-interaction=nonstopmode", "-outdir=_build", "main.tex"],
                          cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if proc.returncode:
        raise RuntimeError(proc.stdout[-3000:])
    build = root / "_build"
    log = (build / "main.log").read_text(errors="replace")
    blg = (build / "main.blg").read_text(errors="replace")
    diagnostics = log + "\n" + blg
    issue = re.search(r"^!|undefined|multiply defined|Overfull \\[hv]box|"
                      r"^Warning--|Rerun to get cross-references right", diagnostics, re.I | re.M)
    if issue:
        raise RuntimeError(f"Review edition compilation issue: {diagnostics[issue.start():issue.start()+150]}")
    pdf = build / "main.pdf"
    info = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
    if not re.search(r"^Author:\s+Anonymous Authors\s*$", info, re.M):
        raise ValueError("Missing anonymous PDF author")
    text = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True)
    check_scope("PDF", info + "\n" + text)
    if "??" in text or "Scope of this edition" not in text:
        raise ValueError("Check the edition note or unresolved PDF references")
    pages = [page for page in text.split("\f") if page.strip()]
    impact = next(i for i, page in enumerate(pages, 1) if "Impact Statement" in page)
    ai = next(i for i, page in enumerate(pages, 1) if "AI Disclosure Statement" in page)
    plain_pages = [p for p in subprocess.check_output(["pdftotext", str(pdf), "-"], text=True).split("\f") if p.strip()]
    end_page = next(i for i, page in enumerate(plain_pages, 1) if "intended downstream decision" in re.sub(r"\s+", " ", page))
    if end_page > 8 or impact > 9 or ai > 9:
        raise ValueError(f"Page limit exceeded: body {end_page}, impact {impact}, disclosure {ai}")
    if impact == 9:
        before = pages[8].split("Impact Statement")[0]
        if any(s.strip() and not s.strip().isdigit() and "Proper-Score Selection of LLM Judges" not in s
               for s in before.splitlines()):
            raise ValueError("Main text precedes the impact statement on page 9")
    shutil.copyfile(pdf, root / "main.pdf")
    return {"body_pages": end_page, "impact_page": impact, "disclosure_page": ai,
            "pages": len(pages), "pdf_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest()}


def build(outdir: Path) -> dict:
    dest = outdir.resolve()
    if dest == PAPER or (dest.exists() and (not dest.is_dir() or any(dest.iterdir()))):
        raise ValueError("Choose a new or empty directory for the review edition")
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        write_inputs(PAPER, root)
        stats = compile_pdf(root)
        dest.mkdir(exist_ok=True, parents=True)
        for entry in root.iterdir():
            if entry.name == "_build":
                continue
            if entry.is_dir():
                shutil.copytree(entry, dest / entry.name)
            else:
                shutil.copyfile(entry, dest / entry.name)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", "--out", type=Path, required=True)
    print(json.dumps(build(parser.parse_args().outdir), indent=2))
