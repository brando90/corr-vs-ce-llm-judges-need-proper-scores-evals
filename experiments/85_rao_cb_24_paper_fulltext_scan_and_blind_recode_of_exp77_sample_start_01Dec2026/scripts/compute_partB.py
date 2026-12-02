"""Part B of Exp 85: join the 5 blind coders' JSON with Exp 77 rule codes; compute H85-1..3. Run: python3 compute_partB.py <repo> <qa_dir>"""
import sys,json,glob,csv,os
repo,qa=sys.argv[1],sys.argv[2]
sys.path.insert(0,glob.glob(repo+'/experiments/77*/scripts')[0])
from stats_utils import wilson,cohen_kappa
codes={r['key']:r for r in csv.DictReader(open(glob.glob(repo+'/experiments/77*/results/rule_codes.csv')[0]))}
P=[]
for f in sorted(glob.glob(qa+'/coded_slots_*.json')):
    d=json.load(open(f)); P+=d['papers'] if isinstance(d,dict) else d
P.sort(key=lambda p:p['slot'])
n=len(P); elig=[p for p in P if p['eligible']=='yes']
print('n',n,'eligible',len(elig),'wilson',wilson(len(elig),n))
def hasproper(p): return any('proper' in m for m in p['metrics_reported'])
print('proper vs human among eligible',sum(map(hasproper,elig)),'/',len(elig),wilson(sum(map(hasproper,elig)),len(elig)))
print('proper vs human among all 20',sum(map(hasproper,P)))
print('metric labels used:',sorted({m for p in P for m in p['metrics_reported']}))
rows=[]
for p in P:
    c=codes[p['key']]
    rows.append(dict(slot=p['slot'],key=p['key'],blind_eligible=p['eligible'],level=p['level'],scale=p['judge_output_scale'],blind_metrics=';'.join(p['metrics_reported']),**{'rule_'+k:c[k] for k in ['CORR','AGREE','F1','KAPPA','ALPHA_ICC','ERR','PROPER']},rule_output_type=c['output_type'],rule_level=c['level']))
w=csv.DictWriter(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/results/blind_vs_rule.csv','w',newline=''),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def blind_has(p,k):
    ms=p['metrics_reported']
    return {'CORR':'correlation' in ms,'KAPPA':'kappa_alpha_icc' in ms,'ALPHA_ICC':'kappa_alpha_icc' in ms,'PROPER':hasproper(p),'F1':'f1_precision_recall' in ms,'AGREE':'agreement_or_accuracy' in ms}[k]
for k in ['CORR','KAPPA','ALPHA_ICC','F1','AGREE','PROPER']:
    a=[blind_has(p,k) for p in elig]; b=[codes[p['key']][k]=='1' for p in elig]
    agree=sum(x==y for x,y in zip(a,b))
    print(k,'n',len(a),'agree',agree,'blind+',sum(a),'rule+',sum(b),'kappa',cohen_kappa(a,b) if len(set(a))>1 and len(set(b))>1 else 'undefined')
print('level blind vs rule', [(p['slot'],p['level'],codes[p['key']]['level']) for p in elig])
print('ineligible:',[(p['slot'],p['key'],p['eligible_reason'][:90]) for p in P if p['eligible']!='yes'])
