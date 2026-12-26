"""Stage only pinned public model assets. Never load remote Python."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import time
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ALLOWED = {'config.json', 'vocab.json', 'merges.txt', 'tokenizer.json', 'tokenizer.model',
           'tokenizer_config.json','special_tokens_map.json','added_tokens.json',
           'chat_template.jinja','generation_config.json','model.safetensors.index.json'}

def fetch(model, root):
    prefix = 'https://huggingface.co/'
    name, rev = model['id'],model['revision']
    with urlopen(f'{prefix}api/models/{name}/revision/{rev}?blobs=true',timeout=45) as r:
        meta = json.load(r)
    assert meta['sha'] == rev and not meta['gated']
    records = {}
    for obj in meta['siblings']:
        n = obj['rfilename']
        if '/' in n or not (n in ALLOWED or (n.startswith('model') and n.endswith('.safetensors'))):
            continue
        file = root/n
        size = obj['size']
        def ok(f):
            if not f.exists() or f.stat().st_size != size:
                return False
            if 'lfs' in obj:
                h = hashlib.sha256()
                with f.open('rb') as stream:
                    for chunk in iter(lambda:stream.read(4194304), b''):
                        h.update(chunk)
                return h.hexdigest() == obj['lfs']['sha256']
            return hashlib.sha1(f'blob {size}\0'.encode()+f.read_bytes()).hexdigest() == obj['blobId']
        if not ok(file):
            tmp = root/(n+'.partial')
            for attempt in range(3):
                try:
                    with urlopen(f'{prefix}{name}/resolve/{rev}/{n}?download=true', timeout=90) as r, tmp.open('wb') as fp:
                        for block in iter(lambda:r.read(4194304), b''):
                            fp.write(block)
                    if not ok(tmp):
                        raise ValueError('file digest mismatch')
                    tmp.replace(file)
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    time.sleep(3)
        records[n] = obj.get('lfs',{}).get('sha256',obj['blobId'])
    assert 'config.json' in records and any(n.endswith('.safetensors') for n in records)
    (root/'verified.json').write_text(json.dumps(records,sort_keys=True)+'\n')

def stage(entry):
    i, model = entry
    root = Path(sys.argv[1])/f'{i:02d}'
    root.mkdir(parents=True,exist_ok=True)
    try:
        fetch(model,root)
        print('OK',i,model['id'],flush=True)
        return True
    except Exception as exc:
        print('FAILED',i,type(exc).__name__,getattr(exc,'code',None),flush=True)
        return False

if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(stage,enumerate(json.loads((HERE/'roster.json').read_text()))))
    sys.exit(0 if all(results) else 1)
