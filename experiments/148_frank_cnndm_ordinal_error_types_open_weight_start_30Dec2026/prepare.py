"""Build private, separate model inputs and human labels. No network or model calls."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {"human_annotations_sentence.json": "a17c6fb1f66b14e3f2d2c11fa9037839a34fa6c3f4ac3932c1da6a4771ec111f",
        "benchmark_data.json": "37b2871cf526cf7726f7cedf017f7abee0e826e709a91501ebbd7f9f644cdc05"}


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def validate_tags(tags):
    if not isinstance(tags, list) or not tags or not all(isinstance(x, str) and x for x in tags):
        raise ValueError("Malformed annotator tags")


def grade(tags):
    validate_tags(tags)
    return min(2, len(set(tags) - {"NoE"}))


def check_annotations(sentences, annotations):
    """Check all sentence slots before reading the preselected sentence's grades."""
    if not sentences or len(sentences) != len(annotations):
        raise ValueError("Empty summary or misaligned sentence annotations")
    for sentence, slots in zip(sentences, annotations):
        if not isinstance(sentence, str) or not sentence.strip():
            raise ValueError("Empty sentence")
        if not isinstance(slots, dict) or set(slots) != {"annotator_0", "annotator_1", "annotator_2"}:
            raise ValueError("Expected exactly three annotator slots")
        for tags in slots.values():
            validate_tags(tags)


def build(raw, manifest, out):
    for name, pin in PINS.items():
        if hashlib.sha256((raw/name).read_bytes()).hexdigest() != pin:
            raise ValueError(f"Source hash mismatch for {name}")
    with gzip.open(manifest, "rt") as f:
        tasks = [json.loads(line) for line in f]
    key = {r["task_id"]: r for r in tasks}
    group = {r["group_id"]: r["split"] for r in tasks}
    assert len(key) == len(tasks) == 1235 and len(group) == 247
    assert all(group[r["group_id"]] == r["split"] for r in tasks)
    analysis = sorted((h for h in group if group[h] == "analysis"), key=lambda h: sha("148split|" + h))
    assert len(analysis) == 198 and list(group.values()).count("pilot") == 49
    val = set(analysis[:100])
    articles = {r["hash"]: r["article"] for r in json.loads((raw/"benchmark_data.json").read_text())
                if r.get("article")}
    prompts, labels, documents = {}, {}, {}
    for r in json.loads((raw/"human_annotations_sentence.json").read_text()):
        h, summary = r["hash"], r["summary"]
        tid = "frk/" + sha(f"{h}|{r['model_name']}|{summary}")[:16]
        if tid not in key:
            continue
        assert tid not in prompts and h == key[tid]["group_id"]
        article = r.get("article") or articles[h]
        assert sha(article) == key[tid]["document_sha256"] and sha(summary) == key[tid]["summary_sha256"]
        split = "train" if group[h] == "pilot" else ("validation" if h in val else "test")
        assert documents.setdefault(sha(article), split) == split
        sentences, tags = r["summary_sentences"], r["summary_sentences_annotations"]
        check_annotations(sentences, tags)
        idx = int(sha("148sent|" + tid), 16) % len(sentences)
        prompts[tid] = dict(task_id=tid, article=article, summary=summary, sentence=sentences[idx])
        labels[tid] = dict(task_id=tid, group_id=h, split=split,
                           votes=[grade(tags[idx][f"annotator_{i}"]) for i in range(3)])
    assert key.keys() == prompts.keys() == labels.keys()
    assert set(collections.Counter(r["group_id"] for r in labels.values()).values()) == {5}
    order = sorted(key, key=lambda t: (("train","validation","test").index(labels[t]["split"]),
                                       labels[t]["group_id"], t))
    out.mkdir(parents=True, exist_ok=True)
    receipt = {"items": dict(collections.Counter(r["split"] for r in labels.values())),
               "groups": len(group), "distinct_documents": len(documents),
               "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest()}
    for name, data in [("prompts", prompts), ("labels", labels)]:
        text = "".join(json.dumps(data[k], sort_keys=True) + "\n" for k in order)
        (out/(name + ".jsonl")).write_text(text)
        receipt[name + "_sha256"] = sha(text)
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--raw", required=True, type=Path)
    cli.add_argument("--manifest", required=True, type=Path)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    build(args.raw, args.manifest, args.out)
