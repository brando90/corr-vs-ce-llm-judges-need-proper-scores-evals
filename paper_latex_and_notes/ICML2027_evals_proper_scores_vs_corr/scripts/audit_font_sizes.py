#!/usr/bin/env python3
"""Rendered font-size audit of the main body (optional tool; needs pdfplumber).

ICML asks for legible tables and figures. This script reads the built PDF and reports, for each page of the
main body, how many characters are rendered below 7 pt. The size is measured after any scaling (for example
by \\resizebox) and is correct for rotated text. Subscripts and superscripts of 7-8 pt text are 5-6 pt and are
expected (a few characters per page); a float that was scaled down shows up as hundreds of characters.

Usage:  python3 scripts/audit_font_sizes.py [main.pdf] [last_body_page]     (defaults: main.pdf, 8)
Exit status 1 if a page has more than MAX_SMALL characters below 7 pt.
"""
import collections
import sys
from pathlib import Path

import pdfplumber

MAX_SMALL = 40      # characters below MIN_PT allowed per page (subscripts and superscripts)
MIN_PT = 6.95

pdf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "main.pdf"
last = int(sys.argv[2]) if len(sys.argv) > 2 else 8
failed = False
total_small = 0
with pdfplumber.open(pdf_path) as pdf:
    for pno, page in enumerate(pdf.pages[:last], 1):
        hist = collections.Counter()
        small = []
        for c in page.chars:
            if not c["text"].strip():
                continue
            # pdfplumber's "size" is the height of the glyph box, which is the rendered font size for upright
            # text; for text rotated by 90 degrees (axis labels) the font size is the width of the box.
            size = float(c["size"]) if c.get("upright", True) else float(c["x1"] - c["x0"])
            hist[round(size, 1)] += 1
            if size < MIN_PT:
                small.append((round(size, 1), c["text"]))
        total_small += len(small)
        sizes = ", ".join(f"{s:g} pt: {n}" for s, n in sorted(hist.items()) if n >= 15)
        status = "ok" if len(small) <= MAX_SMALL else "FAIL"
        failed |= status == "FAIL"
        print(f"page {pno}: {sum(hist.values())} characters; below 7 pt: {len(small)} [{status}]; sizes: {sizes}")
        if small:
            by = collections.defaultdict(str)
            for s, ch in small:
                by[s] += ch
            print("        below 7 pt: " + "; ".join(f"{s:g} pt {t[:40]!r}" for s, t in sorted(by.items())))
print(f"TOTAL characters below 7 pt on pages 1-{last}: {total_small}")
print("FAIL: a body float is set below 7 pt" if failed else "PASS: no body float is set below 7 pt")
sys.exit(1 if failed else 0)
