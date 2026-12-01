"""Select the pre-registered 20% subset (rng 77) and write human-context excerpts (no rule codes shown)."""
import csv, math, pathlib, re, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from code_papers import HUMAN, strip_refs, TXT
HERE = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(HERE / "results" / "rule_codes.csv")))
k = math.ceil(0.2 * len(rows))
idx = sorted(np.random.default_rng(77).choice(len(rows), size=k, replace=False).tolist())
out = HERE / "data" / "second_coding_packets"; out.mkdir(exist_ok=True, parents=True)
with open(HERE / "results" / "second_coding_subset.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["frame_rank", "source", "key", "title"])
    for i in idx:
        r = rows[i]; w.writerow([r["frame_rank"], r["source"], r["key"], r["title"]])
        t = strip_refs((TXT / f"{r['source']}_{r['key'].replace('/', '_')}.txt").read_text(errors="ignore"))
        t = re.sub(r"-\n", "", t); t = re.sub(r"\s+", " ", t)
        sents = re.split(r"(?<=[.!?])\s+", t)
        keep = [s[:300] for s in sents if HUMAN.search(s)]
        (out / f"{r['frame_rank']}.txt").write_text(f"TITLE: {r['title']}\n" + "\n".join(f"- {s}" for s in keep))
print(k, "papers in subset")
