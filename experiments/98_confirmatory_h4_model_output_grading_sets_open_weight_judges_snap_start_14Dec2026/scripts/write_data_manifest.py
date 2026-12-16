#!/usr/bin/env python3
"""Write manifest/data_manifest.json: source files (URL, revision, size, sha256, license evidence), runner hashes, repo pointers.
Usage: write_data_manifest.py RAW_DIR EXP98_DIR   (RAW_DIR as for build_manifest.py)"""
import hashlib, json, sys
from pathlib import Path
RAW, EXP = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
HS = "https://huggingface.co/datasets/nvidia/HelpSteer2/resolve/990b2711a36180dd19d9c94b8627844866f8982a/"
MT = "https://huggingface.co/datasets/lmsys/mt_bench_human_judgments/resolve/f7d2896d2cc5d80f8b55c2bbc722613555233c25/"
CN = "https://huggingface.co/datasets/abisee/cnn_dailymail/resolve/96df5e686bee6baa90b8bee7c28b81fa3fa6223d/"
def f(rel, url, role, hub_sha=None):
    p = RAW / rel
    d = dict(file=rel, url=url, bytes=p.stat().st_size, sha256=sha(p), role=role)
    if hub_sha: d["hub_lfs_sha256"] = hub_sha; assert hub_sha == d["sha256"]
    return d
m = dict(
  built="2026-12-15", fetched="2026-12-15 (Hugging Face Hub, storage.googleapis.com, raw.githubusercontent.com; no authentication, no paid service)",
  note="Raw releases and text are NOT committed (size and upstream terms). The committed manifest holds per-task ids, groups, split, vote counts and text hashes; re-fetch from the pinned URLs and check sha256.",
  sources=dict(
    helpsteer2=dict(repo="nvidia/HelpSteer2", revision="990b2711a36180dd19d9c94b8627844866f8982a", license="CC-BY-4.0",
      license_evidence="Card front matter 'license: cc-by-4.0' and card text 'HelpSteer2 is an open-source Helpfulness Dataset (CC-BY-4.0)' at the pinned revision (README sha256 835effb9e7d9cd0e8b7b8c1816d1d97a8961a036543108e4a0b6a5e22712ff7b); Hub API cardData.license = cc-by-4.0, gated = false.",
      responses_from="Card: early versions of a mix of 10 in-house LLMs, none from proprietary providers; annotations by Scale AI.",
      files=[f("hs2/validation.jsonl.gz", HS + "validation.jsonl.gz", "task list: 1,038 responses / 519 prompts", "610eeb5289494d613c4c0f70aade2df8df0b499f3a24e76d232f74e6909d010a"),
             f("hs2/disagreements.jsonl.gz", HS + "disagreements/disagreements.jsonl.gz", "raw per-annotator helpfulness votes (joined by prompt+response)", "53435e0e2926620bf08ce91f278d7368ee6903f416a47764fe8839f3b71b3ab4"),
             f("hs2/train.jsonl.gz", HS + "train.jsonl.gz", "fetched for hash check only; not used by Exp 98 (prompt-disjoint from validation per Exp 24)", "c0d7e91d738d42e8a08070db26c4c09a9c7631308e1f0fd380ff43d130c9f713")]),
    mtbench_human=dict(repo="lmsys/mt_bench_human_judgments", revision="f7d2896d2cc5d80f8b55c2bbc722613555233c25", license="CC-BY-4.0 (card); upstream terms of the answering models not stated",
      license_evidence="Card front matter 'license: cc-by-4.0' (README sha256 4ef7507ea4d9b7b9e85db9c31742e5295c2f6d1b8c712d392705fd641c348fc4); Hub API gated = false. The card says nothing about the terms of the six answering models (GPT-4, GPT-3.5, Claude-v1, Vicuna-13B, Alpaca-13B, LLaMA-13B).",
      files=[f("mtb/human.parquet", MT + "data/human-00000-of-00001-25f4910818759289.parquet", "3,355 human votes with full question, turn history and both answers", "4877bc46a40929f4082c3c79593700fb897b1d6c7f4c473032694a01322f5769"),
             f("mtb/gpt4_pair.parquet", MT + "data/gpt4_pair-00000-of-00001-c0b431264a82ddc0.parquet", "fetched for hash check only; GPT-4 judgments are not used", "57068327ffb5f8fddb15fedbbfe40b26fe862da2326331e5cf64a42320a00e71")]),
    summeval_annotations=dict(repo="Yale-LILY/SummEval", file_url="https://storage.googleapis.com/sfr-summarization-repo-research/model_annotations.aligned.jsonl",
      license="NONE STATED for the annotation file; repository code is MIT (GitHub API license.spdx_id = MIT, LICENSE copyright 2021 Fabbri et al.)",
      license_evidence="README Data section: models' outputs and annotations 'are shared WITHOUT the source articles'; no license or terms are stated for the annotation file. MIT covers the repository software; it is not evidence that the annotations are MIT.",
      files=[f("sum/model_annotations.aligned.jsonl", "https://storage.googleapis.com/sfr-summarization-repo-research/model_annotations.aligned.jsonl", "1,600 summaries, 3 expert + 5 crowd annotations each (only expert consistency used)", "f0d4166e0cdeb439b387c4449634b067b7e9f721b9ef4c2b722f6b7550d3d6ab")]),
    cnn_dailymail=dict(repo="abisee/cnn_dailymail", revision="96df5e686bee6baa90b8bee7c28b81fa3fa6223d", license="Apache-2.0 (dataset card); article text is originally CNN and Daily Mail news content",
      license_evidence="Card front matter license apache-2.0; card section 'Licensing Information': 'released under the Apache-2.0 License'. The card does not address the copyright of the underlying news articles.",
      files=[f("sum/cnndm_3.0.0_test.parquet", CN + "3.0.0/test-00000-of-00001.parquet", "source articles for the 100 SummEval articles (matched by id; 100 of 100 found)", "04e322d2634a96dba76bf9a6294fbbe48e0b36abeae43f13d86ba2c3bebffe4e")]),
  ),
  pin_check_only=dict(note="Fetched only to confirm the Exp 23 adapter pins still resolve (sha256 matched); never opened or parsed; not used in Exp 98 (protocol forbids G-Eval forecasts and BARTScore features in the primary analysis). Not committed.",
    files={"bart_metrics.pkl (neulab/BARTScore 248f511c, Apache-2.0)": "b5a19921636e95719b076bd067543409256b7fffd426e9b16fd4db4d0a4f632a",
           "gpt4_con_detailed.json (nlpyang/geval 6f84404c, MIT)": "e09609ab249fc6aa2e4f11b7c16d7531b7036b163c8251e54a04ce4c3efa76ed",
           "con_detailed.txt (nlpyang/geval 6f84404c, MIT)": "ce74a0de8f19f2f0d31c77d1df76eece9b29fd14fee1f2bb82b462846eac62fa"}),
  task_manifest=dict(file="manifest/task_manifest.jsonl.gz", sha256=sha(EXP / "manifest/task_manifest.jsonl.gz"), summary="manifest/split_summary.json",
                     full_with_summeval_counts_sha256=json.loads((EXP / "manifest/split_summary.json").read_text())["task_manifest_full_with_summeval_counts_sha256"],
                     note="Committed file holds a sha256 of each SummEval task's expert vote counts instead of the counts (no data license for the annotation file); rebuild the full file locally with build_manifest.py RAW OUT FULL_DIR and compare."),
  frozen_code=dict(run_exp94_py=dict(path="experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/scripts/run_exp94.py", sha256=sha(next(EXP.parent.glob("94_*/scripts/run_exp94.py")))),
                   run_judges_py=dict(path="experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/scripts/run_judges.py", sha256=sha(next(EXP.parent.glob("94_*/scripts/run_judges.py")))),
                   exp98_lib_py=dict(path="experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/scripts/exp98_lib.py", sha256=sha(EXP / "scripts/exp98_lib.py"))),
  repo_pointers=dict(main_at_start="b6eb2345d32de6d317bd2d27ed30079ba4862a0d", protocol_draft_v0="76ae6ea", review="d9779ae", paper_draft_v2_1="b6eb234"),
)
(EXP / "manifest/data_manifest.json").write_text(json.dumps(m, indent=2) + "\n")
print("ok", m["task_manifest"]["sha256"])
