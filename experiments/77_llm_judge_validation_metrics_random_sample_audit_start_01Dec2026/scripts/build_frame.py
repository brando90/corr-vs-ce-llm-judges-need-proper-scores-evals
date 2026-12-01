"""Build the Exp 77 sampling frame (arXiv API + ACL Anthology), dedupe, and shuffle with the pre-registered seed."""
import gzip, json, re, sys, time, csv, pathlib, xml.etree.ElementTree as ET
import numpy as np, requests
HERE = pathlib.Path(__file__).resolve().parent.parent
RAW = HERE / "data"; RAW.mkdir(exist_ok=True)
Q = ('(abs:"LLM-as-a-judge" OR abs:"LLM-as-judge" OR abs:"LLM judge" OR abs:"LLM judges" OR abs:"agent-as-a-judge" '
     'OR abs:"autorater" OR abs:"autoraters" OR abs:"LLM evaluator" OR abs:"LLM evaluators") '
     'AND submittedDate:[202501010000 TO 202611302359]')
NS = {'a': 'http://www.w3.org/2005/Atom'}
ACL_RE = re.compile(r'LLM[- ]as[- ]a?[- ]?judge|LLM judges?|agent[- ]as[- ]a[- ]judge|autoraters?|LLM evaluators?', re.I)

# Repo policy: withdrawn records are not listed in repo files. They stay in the permutation (ranks unchanged) but
# their rows are withheld from frame.csv. Identified by SHA-256 of the key so the ID itself is not written here.
WITHHELD_SHA256 = {"8b01e3691f8d8cf16e9914203ef6f07066df7b571df828ee5337d80dca885ca3"}
import hashlib

def norm(t): return re.sub(r'[^a-z0-9]', '', t.lower())

def fetch_arxiv():
    out, start = [], 0
    while True:
        cache = RAW / f"arxiv_page_{start}.xml"
        if not cache.exists():
            for attempt in range(5):
                r = requests.get("https://export.arxiv.org/api/query", params={"search_query": Q, "start": start,
                    "max_results": 1000, "sortBy": "submittedDate", "sortOrder": "ascending"}, timeout=120)
                if r.ok and '<feed' in r.text: break
                time.sleep(10)
            cache.write_text(r.text); time.sleep(3)
        root = ET.fromstring(cache.read_text())
        ents = root.findall('a:entry', NS)
        for e in ents:
            aid = e.find('a:id', NS).text.split('/abs/')[-1]
            aid = re.sub(r'v\d+$', '', aid)
            out.append(dict(source='arxiv', key=aid, title=' '.join(e.find('a:title', NS).text.split()),
                            year=e.find('a:published', NS).text[:4], url=f"https://arxiv.org/pdf/{aid}"))
        total = int(re.search(r'totalResults>(\d+)', cache.read_text()).group(1))
        start += 1000
        if start >= total or not ents: break
    return out, total

def fetch_acl():
    p = RAW / "anthology+abstracts.bib.gz"
    if not p.exists():
        r = requests.get("https://aclanthology.org/anthology+abstracts.bib.gz", timeout=600); p.write_bytes(r.content)
    txt = gzip.open(p, 'rt', encoding='utf-8', errors='ignore').read()
    out = []
    for ent in re.split(r'\n@', txt):
        m_key = re.match(r'\w+\{([^,]+),', ent)
        if not m_key: continue
        def fld(n):
            m = re.search(r'\n\s*' + n + r'\s*=\s*"(.*?)",?\n', ent, re.S) or re.search(r'\n\s*' + n + r'\s*=\s*\{(.*?)\},?\n', ent, re.S)
            return ' '.join(m.group(1).split()) if m else ''
        year = fld('year')
        if year not in ('2025', '2026'): continue
        title, abstract, url = fld('title'), fld('abstract'), fld('url')
        if not url or not ACL_RE.search(title + ' ' + abstract): continue
        if ent.lower().startswith('proceedings'): continue
        aid = url.rstrip('/').split('/')[-1]
        out.append(dict(source='acl', key=aid, title=re.sub(r'[{}]', '', title), year=year, url=f"https://aclanthology.org/{aid}.pdf"))
    return out

def main():
    ax, total = fetch_arxiv(); acl = fetch_acl()
    print(f"arXiv totalResults={total} fetched={len(ax)}; ACL matches={len(acl)}")
    by = {}
    for r in acl: by.setdefault(norm(r['title']), r)  # ACL preferred
    n_dup = 0
    for r in ax:
        k = norm(r['title'])
        if k in by: n_dup += 1; by[k].setdefault('arxiv_id', r['key']); continue
        by[k] = r
    frame = sorted(by.values(), key=lambda r: (r['source'], r['key']))
    rng = np.random.default_rng(20261201)
    perm = rng.permutation(len(frame))
    rows = [dict(frame_rank=i + 1, **{k: frame[j].get(k, '') for k in ('source', 'key', 'arxiv_id', 'title', 'year', 'url')}) for i, j in enumerate(perm)]
    kept = [r for r in rows if hashlib.sha256(r['key'].encode()).hexdigest() not in WITHHELD_SHA256]
    with open(HERE / "results" / "frame.csv", 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(kept)
    print(f"withheld rows={len(rows) - len(kept)} (policy; ranks unchanged)")
    print(f"dedup overlaps={n_dup}; frame size={len(rows)}")
    json.dump(dict(arxiv_total=total, arxiv_fetched=len(ax), acl=len(acl), overlap=n_dup, frame=len(rows), withheld_rows=len(rows) - len(kept), query=Q,
                   query_date='2026-12-01', seed=20261201), open(HERE / "results" / "frame_summary.json", 'w'), indent=1)
main()
