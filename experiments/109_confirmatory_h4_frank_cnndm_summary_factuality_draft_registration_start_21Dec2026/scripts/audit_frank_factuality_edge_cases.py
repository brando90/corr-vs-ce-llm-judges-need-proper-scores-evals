#!/usr/bin/env python3
"""Reproducible algebraic audit of the 79/1,250 FRANK CNN/DM Factuality discrepancies."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def audit_frank_factuality(raw_dir: Path) -> dict:
    ann_path = raw_dir / "human_annotations_sentence.json"
    ha_path = raw_dir / "human_annotations.json"
    ann = json.loads(ann_path.read_text(encoding="utf-8"))
    ha = json.loads(ha_path.read_text(encoding="utf-8"))
    ha_map = {(str(r["hash"]), str(r["model_name"])): r for r in ha}

    total_cnndm = 0
    exact_binary_maj = 0
    exact_mc1 = 0
    explained_by_mc1_tie = 0
    explained_single_tag_111 = 0
    explained_multi_tag = 0
    upstream_disagreements = []

    for r in ann:
        h = str(r.get("hash", ""))
        if len(h) != 40:
            continue
        key = (h, str(r["model_name"]))
        if key not in ha_map:
            continue
        total_cnndm += 1
        hr = ha_map[key]
        target = float(hr["Factuality"])
        sents = r.get("summary_sentences_annotations", [])
        n = len(sents)

        s_bin = []
        s_mc1 = []
        has_multitag_diff_sent = False
        for sa in sents:
            n_noe = sum(
                1
                for labs in sa.values()
                if all(str(x) == "NoE" for x in (labs if isinstance(labs, list) else [labs]))
            )
            b_val = 1.0 if n_noe >= 2 else 0.0
            s_bin.append(b_val)

            tags = []
            lens = []
            for ak in ("annotator_0", "annotator_1", "annotator_2"):
                labs = sa[ak] if isinstance(sa[ak], list) else [sa[ak]]
                lens.append(len(labs))
                tags.extend(str(x) for x in labs)
            top_tag, _ = collections.Counter(tags).most_common(1)[0]
            m_val = 1.0 if top_tag == "NoE" else 0.0
            s_mc1.append(m_val)
            if abs(b_val - m_val) > 1e-6 and any(l > 1 for l in lens):
                has_multitag_diff_sent = True

        m_bin = sum(s_bin) / n
        m_mc1 = sum(s_mc1) / n
        bin_ok = abs(m_bin - target) < 1e-6
        mc1_ok = abs(m_mc1 - target) < 1e-6

        if bin_ok:
            exact_binary_maj += 1
        if mc1_ok:
            exact_mc1 += 1
        if (not bin_ok) and mc1_ok:
            explained_by_mc1_tie += 1
            if has_multitag_diff_sent:
                explained_multi_tag += 1
            else:
                explained_single_tag_111 += 1
        if not mc1_ok:
            upstream_disagreements.append({
                "hash": h,
                "model_name": key[1],
                "n_sents": n,
                "published_factuality": target,
                "binary_maj_noe": round(m_bin, 6),
                "mc1_insertion_order": round(m_mc1, 6),
            })

    return {
        "source": "artidoro/frank @ 80a88fb12cc0bfc17ff6ee2c5ebb0c4f4dd8a5f4",
        "sha256_human_annotations_sentence": sha_file(ann_path),
        "sha256_human_annotations": sha_file(ha_path),
        "total_cnndm_summaries": total_cnndm,
        "exact_binary_majority_noe": exact_binary_maj,
        "total_discrepancies_vs_binary_majority": total_cnndm - exact_binary_maj,
        "exact_counter_most_common_1": exact_mc1,
        "explained_by_counter_mc1_annotator0_tie_break": explained_by_mc1_tie,
        "explained_single_tag_111_ties": explained_single_tag_111,
        "explained_multi_tag_ties": explained_multi_tag,
        "remaining_upstream_file_disagreements": len(upstream_disagreements),
        "remaining_unique_articles": len({d["hash"] for d in upstream_disagreements}),
        "exp109_impact": "NONE: Exp 109 canonical binary per-annotator vote rule reads human_annotations_sentence.json directly and never uses human_annotations.json Factuality.",
        "upstream_disagreement_rows": upstream_disagreements,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    res = audit_frank_factuality(Path(args.raw_dir))
    Path(args.out).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "upstream_disagreement_rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
