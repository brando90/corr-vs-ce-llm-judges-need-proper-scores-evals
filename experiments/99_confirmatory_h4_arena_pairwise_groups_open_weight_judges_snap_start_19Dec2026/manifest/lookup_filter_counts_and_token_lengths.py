import sys, glob, json, hashlib, re, collections, ast
import pyarrow.parquet as pq
snap=sys.argv[1]
def txt(c):
    return c if isinstance(c,str) else ''.join((p.get('text') or '') for p in c if p.get('type')=='text')
def has_img(c):
    return (not isinstance(c,str)) and any(p.get('type')!='text' for p in c)
rows=[]; ts=[]; stats=collections.Counter()
for f in sorted(glob.glob(snap+'/data/*.parquet')):
    for b in pq.ParquetFile(f).iter_batches(batch_size=4000):
        for r in b.to_pylist():
            stats['all']+=1; ts.append(str(r['timestamp']))
            if r['evaluation_order']!=1: continue
            stats['order1']+=1
            if len(r['conversation_a'])!=2 or len(r['conversation_b'])!=2: continue
            stats['single_turn']+=1
            if r['language']!='en': continue
            stats['en']+=1
            if any(has_img(m['content']) for m in r['conversation_a']+r['conversation_b']): continue
            stats['text_only']+=1
            md=r['conv_metadata']; md=md if isinstance(md,dict) else ast.literal_eval(md)
            ta,tb,ctx=md['sum_assistant_a_tokens'],md['sum_assistant_b_tokens'],md['context_a_tokens']
            ua=txt(r['conversation_a'][0]['content']); 
            if not ua.strip() or not txt(r['conversation_a'][1]['content']).strip() or not txt(r['conversation_b'][1]['content']).strip(): continue
            stats['nonempty']+=1
            rows.append((r['winner'],ta,tb,ctx,hashlib.sha256(re.sub(r'\s+',' ',ua.strip().lower()).encode()).hexdigest(),r['model_a'],r['model_b']))
print(dict(stats)); print('timestamps',min(ts),max(ts))
import numpy as np
ta=np.array([max(r[1],r[2]) for r in rows]); 
for q in (50,75,90,95,99): print('max-side assistant tokens p%d'%q, int(np.percentile(ta,q)))
for cap in (1000,1500,2000,3000):
    sel=[r for r in rows if r[1]<=cap and r[2]<=cap]
    d=len({r[4] for r in sel}); w=collections.Counter(r['0'] if False else r[0] for r in sel)
    print('cap',cap,'rows',len(sel),'distinct prompts',d,dict(w))
ctxs=np.array([r[3] for r in rows]); print('ctx tokens p50/p95/p99',[int(np.percentile(ctxs,q)) for q in (50,95,99)])
print('distinct model pairs',len({tuple(sorted((r[5],r[6]))) for r in rows}))
