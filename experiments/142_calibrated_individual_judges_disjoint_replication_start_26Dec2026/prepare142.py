"""Construct the disjoint extension. Do not move human texts or ballots into Git."""
from pathlib import Path
import argparse
from collections import defaultdict
import json
import sys
from hashlib import sha256

HERE = Path(__file__).resolve().parent
base = HERE.parent/'exp138'
if not base.exists():
    base, = HERE.parent.glob('138_*')
sys.path.insert(0, str(base))
import prepare as prior


def build(raw):
    data, manifest = prior.build(raw)
    assert manifest == (base/'prep_manifest.json').read_bytes()
    previous = list(map(json.loads, data['items.jsonl'].splitlines()))
    train, val = [[(r['prompt'],r['response']) for r in prior.source(raw,k)] for k in ('train','validation')]
    blocked, answers, _ = prior.exposures(train,val)
    blocked.update(prior.normalize(r['prompt']) for r in previous)
    answers.update(prior.normalize(r['response']) for r in previous)
    votes = {(r['prompt'],r['response']): r['helpfulness'] for r in prior.source(raw,'disagreements')}
    choices = defaultdict(list)
    for p,a in train:
        q,b = prior.normalize(p),prior.normalize(a)
        if (q and b and q not in blocked and b not in answers
                and len(p.encode())+len(a.encode()) <= 3000 and len(votes[p,a]) >= 2):
            assert '\0' not in p+a
            choices[q].append((prior.digest('exp142-pair|'+p+'\0'+a),b,p,a))
    items, labels, seen = [], [], set()
    for q in sorted(choices,key=lambda x:prior.digest('exp142-prompt|'+x)):
        for key,b,p,a in sorted(choices[q]):
            if b not in seen:
                seen.add(b)
                items.append(dict(id=key,prompt=p,response=a))
                labels.append(dict(id=key,votes=votes[p,a]))
                break
        if len(items)==900:
            break
    assert len(items)==len(seen)==len({prior.normalize(r['prompt']) for r in items})==900
    assert not answers.intersection(seen) and not blocked.intersection(prior.normalize(r['prompt']) for r in items)
    blobs = {k+'.jsonl':prior.encode(v) for k,v in [('items',items),('dev',labels[:400]),('test',labels[400:])]}
    summary = dict(experiment=142, earlier_manifest_sha256=sha256(manifest).hexdigest(),
                   output_sha256={k:sha256(v).hexdigest() for k,v in blobs.items()},
                   eligible=len(choices),unique_prompts=900,unique_responses=900,
                   prior_prompt_overlap=0,prior_answer_overlap=0,limit_bytes=3000)
    return blobs,(json.dumps(summary,indent=2)+'\n').encode()


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    assert not a.out.resolve().is_relative_to(HERE.parents[1])
    a.out.mkdir(mode=0o700,exist_ok=True)
    data,report=build(a.source)
    for p,blob in [(a.out/k,v) for k,v in data.items()]+[(HERE/'prep_manifest.json',report)]:
        if p.exists():
            assert p.read_bytes()==blob
        else:
            with p.open('xb') as f:
                f.write(blob)
    print(report.decode())
