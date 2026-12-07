"""Experiment 87: fetch the Exp 86 public raw sets and check each SHA-256 against experiments/86_*/manifest.json.
Usage: python3 fetch87.py REPO_ROOT OUT_DIR   (needs internet; prints True when a hash matches; figshare may answer 202 first: rerun)"""
import hashlib, json, sys, urllib.request, glob, os
from pathlib import Path
root = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
man = json.load(open(glob.glob(str(root / "experiments/86_*/manifest.json"))[0]))["source_sha256"]
def get(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while (b := r.read(1 << 20)): f.write(b)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def j(url): return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))
cands = {}
cands["mhs.parquet"] = ["https://huggingface.co/datasets/ucberkeley-dlab/measuring-hate-speech/resolve/main/measuring-hate-speech.parquet"]
fs = j("https://api.figshare.com/v2/articles/4563973")["files"]
for f in fs: print("figshare", f["name"], f["download_url"], f["size"])
for f in fs:
    if f["name"] == "toxicity_annotations.tsv": cands["wiki_tox_ann.tsv"] = [f["download_url"]]
    if f["name"] == "toxicity_annotated_comments.tsv": cands["wiki_tox_comments.tsv"] = [f["download_url"]]
for sp in ("train", "validation", "test"):
    cands[f"lewidi_md_agreement_{sp}.parquet"] = [f"https://huggingface.co/datasets/tasksource/lewidi/resolve/main/md_agreement/{sp}-00000-of-00001.parquet",
        f"https://huggingface.co/datasets/tasksource/lewidi/resolve/refs%2Fconvert%2Fparquet/md_agreement/{sp}/0000.parquet"]
tree = j("https://api.github.com/repos/Jiaxin-Pei/potato-prolific-dataset/git/trees/HEAD?recursive=1")["tree"]
for t in tree: 
    if "offens" in t["path"].lower() or t["path"].endswith(".csv"): print("gh", t["path"], t.get("size"))
cands["popquorn_off.csv"] = ["https://raw.githubusercontent.com/Jiaxin-Pei/potato-prolific-dataset/HEAD/dataset/offensiveness/raw_data.csv"]   # added after QA (12-07-2026): the first version listed it but did not download it
bad = []
for name, urls in cands.items():
    dest = out / name
    for u in urls:
        try:
            get(u, dest); ok = sha(dest) == man[name]; print(name, ok, sha(dest)[:12], u); (None if ok else bad.append(name)); break
        except Exception as e: print(name, "fail", u, repr(e)[:150])
if bad: sys.exit("hash mismatch: " + ", ".join(bad))
