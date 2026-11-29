#!/usr/bin/env python3
"""Fetch pre-registered Stratum A (LLM-as-a-Judge), Stratum B (Agent-as-a-Judge),
and Stratum C (Named Late-2026 Anchor & Trilogy Cohort) metadata from arXiv API.

Writes a new metadata receipt. The checked-in receipt fixes the original API order.
Follows arXiv API etiquette (explicit User-Agent, >=3s between requests).
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

ARXIV_API = "https://export.arxiv.org/api/query"
UA = "correlation-not-trust-judges-audit/1.0 (mailto:research-audit@example.org)"

STRATUM_A_QUERY = '(ti:"LLM-as-a-Judge" OR ti:"LLM-as-Judge" OR ti:"LLM judge" OR ti:"LLM judges")'
STRATUM_B_QUERY = '(ti:"Agent-as-a-Judge" OR ti:"Agent-as-Judge" OR (ti:"agent" AND ti:"judge") OR (ti:"agents" AND ti:"judge") OR abs:"Agent-as-a-Judge")'

NAMED_IDS = [
    "2211.02570",  # Plank (check ID; also EMNLP 2022)
    "2410.03775",  # Elangovan et al. (ICLR 2025)
    "2510.00263",  # Li et al. (Judging with Confidence)
    "2610.37868",  # Lyu, Do & Pergola
    "2606.00093",  # Rao & Callison-Burch
    "2608.29517",  # Sunkavalli
    "2610.02877",  # Cong et al.
    "2610.19992",  # Nagl (Legal grading SoK)
    "2611.26073",  # Omar et al. (AltRA-Test)
    "2611.25146",  # Huang et al. (EverydayBench)
    "2410.10934",  # Zhuge et al. (Agent-as-a-Judge)
    "2506.22316",  # Li et al. (Evaluating Scoring Bias in LLM-as-a-Judge)
    "2503.05965",  # Guerdan et al.
    "2505.12301",  # Chen et al.
    "2503.03064",  # Wang, Zhang & Choi
]

NAMED_SEARCHES = {
    "auto_arena": 'ti:"Auto-Arena"',
    "dr_arena": 'ti:"DR-Arena"',
    "prophet_arena": 'ti:"Prophet Arena" OR ti:"LLM-as-a-Prophet"',
    "prompt_lottery": 'ti:"Prompt Lottery"',
    "search_query_parsing_judge": 'ti:"Search Query" AND abs:"LLM" AND abs:"judge"',
    "drozdov_legal_2026": 'au:"Drozdov" AND abs:"kappa"',
    "judgebench_position_swap": 'abs:"JudgeBench" AND abs:"position"',
    "plank_2022_hlv": 'ti:"Problem of Human Label Variation"',
}


def fetch_xml(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_entries(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    ns = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    rows = []
    for entry in root.findall("a:entry", ns):
        raw_id = entry.find("a:id", ns).text or ""
        arxiv_id_ver = raw_id.split("/abs/")[-1].strip()
        arxiv_id = arxiv_id_ver.split("v")[0]
        title = " ".join((entry.find("a:title", ns).text or "").split())
        if title == "Error":
            raise ValueError(f"arXiv returned an error entry: {entry.findtext('a:summary', namespaces=ns)}")
        published = (entry.find("a:published", ns).text or "")[:10]
        updated = (entry.find("a:updated", ns).text or "")[:10]
        summary = " ".join((entry.find("a:summary", ns).text or "").split())
        authors = [a.find("a:name", ns).text for a in entry.findall("a:author", ns) if a.find("a:name", ns) is not None]
        comment_el = entry.find("arxiv:comment", ns)
        comment = " ".join(comment_el.text.split()) if (comment_el is not None and comment_el.text) else ""
        cats = [c.attrib.get("term", "") for c in entry.findall("a:category", ns)]
        rows.append(
            {
                "arxiv_id": arxiv_id,
                "arxiv_id_ver": arxiv_id_ver,
                "title": title,
                "published": published,
                "updated": updated,
                "authors": authors,
                "comment": comment,
                "categories": cats,
                "abstract": summary,
            }
        )
    return rows


def query_arxiv(search_query: str, max_results: int = 50, sort_by: str = "submittedDate", sort_order: str = "descending") -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "search_query": search_query,
            "start": 0,
            "max_results": max_results,
            "sortBy": sort_by,
            "sortOrder": sort_order,
        }
    )
    xml_text = fetch_xml(f"{ARXIV_API}?{params}")
    return parse_entries(xml_text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS / "arxiv_raw_queries.json",
                        help="new receipt path; an existing receipt is never overwritten")
    dest = parser.parse_args().output
    if dest.exists():
        parser.error(f"{dest} already exists; pass --output with a new path for a fresh query")
    out: dict[str, object] = {
        "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "queries": {},
    }

    print("Fetching Stratum A (LLM-as-a-Judge 2025-2026)...", flush=True)
    stratum_a_all = query_arxiv(STRATUM_A_QUERY, max_results=200)
    stratum_a_window = [r for r in stratum_a_all if "2025-01-01" <= r["published"] <= "2026-11-28"]
    out["queries"]["stratum_a"] = {
        "search_query": STRATUM_A_QUERY,
        "total_returned": len(stratum_a_all),
        "in_window_2025_01_01_to_2026_11_28": len(stratum_a_window),
        "entries": stratum_a_window,
    }
    time.sleep(3.2)

    print("Fetching Stratum B (Agent-as-a-Judge 2024-10 to 2026-11)...", flush=True)
    stratum_b_all = query_arxiv(STRATUM_B_QUERY, max_results=150)
    stratum_b_window = [r for r in stratum_b_all if "2024-10-01" <= r["published"] <= "2026-11-28"]
    out["queries"]["stratum_b"] = {
        "search_query": STRATUM_B_QUERY,
        "total_returned": len(stratum_b_all),
        "in_window_2024_10_01_to_2026_11_28": len(stratum_b_window),
        "entries": stratum_b_window,
    }
    time.sleep(3.2)

    print("Fetching Named IDs...", flush=True)
    id_url = f"{ARXIV_API}?id_list={','.join(NAMED_IDS)}&max_results={len(NAMED_IDS)}"
    named_entries = parse_entries(fetch_xml(id_url))
    out["queries"]["named_ids"] = {"ids": NAMED_IDS, "entries": named_entries}
    time.sleep(3.2)

    named_searches_out = {}
    for key, q in NAMED_SEARCHES.items():
        print(f"Fetching named search: {key}...", flush=True)
        named_searches_out[key] = {
            "search_query": q,
            "entries": query_arxiv(q, max_results=10, sort_by="relevance", sort_order="descending"),
        }
        time.sleep(3.2)
    out["queries"]["named_searches"] = named_searches_out

    with dest.open("x") as receipt:
        receipt.write(json.dumps(out, indent=2) + "\n")
    print(
        f"Saved {dest} | Stratum A in window: {len(stratum_a_window)} | Stratum B in window: {len(stratum_b_window)} | Named IDs: {len(named_entries)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
