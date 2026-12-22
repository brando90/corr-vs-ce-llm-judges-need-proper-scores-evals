#!/usr/bin/env python3
"""Reproducible algebraic audit of the 79/1,250 FRANK CNN/DM Factuality discrepancies.

Explains why build_manifest109.py's binary per-sentence majority-NoE reconstruction
matches human_annotations.json's Factuality column on 1,171/1,250 CNN/DM summaries
and differs on 79/1,250:
  - 61/79 (77.2%): exact 3-way 1-1-1 sentence ties where annotator_0 == ['NoE']
    and annotators 1 & 2 mark two distinct non-NoE error categories. Under
    collections.Counter(tags).most_common(1) insertion-order tie-breaking,
    annotator_0 ('NoE') wins the tie (factual=1.0), whereas binary NoE >= 2/3
    marks the sentence non-factual (0.0).
  - 18/79 (22.8%, 1.44% of 1,250 across 12 articles): upstream discrepancies
    between human_annotations.json (including its per-category columns such as
    CorefE/Other) and unweighted 3-annotator counts in human_annotations_sentence.json.

Exp 109's canonical summary-level per-annotator vote rule reads
human_annotations_sentence.json directly and never uses human_annotations.json's
Factuality column, so it is unaffected by Counter.most_common(1) tie-breaking.
"""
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

        # Binary per-sentence majority: >= 2 of 3 annotators mark all tags == 'NoE'
        s_bin = []
        # Counter(tags).most_common(1)[0][0] == 'NoE' in annotator_0/1/2 insertion order
        s_mc1 = []
        for sa in sents:
            n_noe = sum(
                1
                for labs in sa.values()
                if all(str(x) == "NoE" for x in (labs if isinstance(labs, list) else [labs]))
            )
            s_bin.append(1.0 if n_noe >= 2 else 0.0)

            tags = []
            for ak in ("annotator_0", "annotator_1", "annotator_2"):
                labs = sa[ak] if isinstance(sa[ak], list) else [sa[ak]]
                tags.extend(str(x) for x in labs)
            top_tag, _ = collections.Counter(tags).most_common(1)[0]
            s_mc1.append(1.0 if top_tag == "NoE" else 0.0)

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
