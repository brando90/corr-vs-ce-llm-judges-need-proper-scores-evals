"""Forecast-only numerical QA, even-spaced rows and longest context. No labels."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

import torch
import transformers as hf
from predict142 import digit_ids, render


def check(root, index):
    key=f'{index:02d}'
    fn=root/'predictions'/(key+'.jsonl')
    meta=json.loads(fn.with_suffix('.json').read_bytes())
    assert meta['output_sha256']==sha256(fn.read_bytes()).hexdigest()
    assert meta['prompt_sha256']==sha256((root/'items.jsonl').read_bytes()).hexdigest()
    assert meta['torch']==torch.__version__ and meta['transformers']==hf.__version__
    assert meta['accelerator']==torch.cuda.get_device_name()
    torch.set_num_threads(4)
    torch.manual_seed(142)
    items=list(map(json.loads,(root/'items.jsonl').read_bytes().splitlines()))
    saved=list(map(json.loads,fn.read_bytes().splitlines()))
    assert len(saved)==len(items)==900
    weights=root.parent/'weights'/key
    assert sha256((weights/'verified.json').read_bytes()).hexdigest()==meta['weights_manifest_sha256']
    t=hf.AutoTokenizer.from_pretrained(weights,local_files_only=True,trust_remote_code=False)
    digits=digit_ids(t)
    assert digits==meta['digit_ids']
    model=hf.AutoModelForCausalLM.from_pretrained(weights,local_files_only=True,trust_remote_code=False,
                dtype=torch.bfloat16,attn_implementation='sdpa').eval().to('cuda')
    def single(i):
        ids=render(t,items[i])
        assert items[i]['id']==saved[i]['id'] and len(ids)==saved[i]['tokens']
        x=torch.tensor([ids],device='cuda')
        with torch.inference_mode():
            # Let the model assign positions automatically, without padding or masks.
            raw=model(input_ids=x,use_cache=False,logits_to_keep=1).logits[0,-1].double().cpu()
        assert torch.isfinite(raw).all()
        q=raw[digits].softmax(-1)
        p=torch.tensor(saved[i]['p'],dtype=torch.double)
        return dict(row=i, argmax_change=bool(p.argmax()!=q.argmax()),
                    tvd=float((p-q).abs().sum()/2),max_abs=float((p-q).abs().max()),
                    mass_abs=abs(float(raw.softmax(-1)[digits].sum())-saved[i]['mass']))
    ii=sorted(set(range(0,900,45))|{max(range(900),key=lambda i:saved[i]['tokens'])})
    rows=[single(i) for i in ii]
    print(json.dumps(dict(model=key,n=len(rows),saved_batch=meta['batch'],
                    argmax_changes=sum(x['argmax_change'] for x in rows),
                    median_tvd=median(x['tvd'] for x in rows),max_tvd=max(x['tvd'] for x in rows),
                    max_abs=max(x['max_abs'] for x in rows),input_digest=meta['output_sha256'],rows=rows),
                    sort_keys=True,allow_nan=False))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('index',type=int,choices=[0,6,7,9])
    check(Path.cwd(),ap.parse_args().index)
