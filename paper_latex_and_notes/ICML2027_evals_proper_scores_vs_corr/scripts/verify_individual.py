"""Check the reported individual-context comparisons. All inputs are public aggregates."""
from pathlib import Path
import hashlib
import json

P = Path(__file__).resolve().parents[1]
EX = P.parents[1] / 'experiments'


def folder(n):
    path, = EX.glob(f'{n}_*')
    return path


def data(n, name='scores.json'):
    return json.loads((folder(n)/name).read_bytes())


def audit(tex, body, tables, docs):
    checks = 0
    def require(cond, message):
        nonlocal checks
        if not cond:
            raise ValueError(message)
        checks += 1

    def has(text, pattern):
        require(pattern in text, pattern)

    def interval(summary, signed=True):
        lo, hi = summary['ci95']
        sign = '+' if signed else ''
        return f"{summary['value']:{sign}.2f}"+r"\;["+f"{lo:.2f},{hi:.2f}]"

    for n,s in tables.items():
        require(hashlib.sha256((folder(n)/'lock.json').read_bytes()).hexdigest()==s['lock_sha256'], 'lock')
        p = s['primary']
        ordered = sorted(p, key=lambda k:p[k]['p'])
        high = 0
        for i,k in enumerate(ordered):
            r = p[k]
            high = min(1,max(high,(len(p)-i)*r['p']))
            require(abs(high-r['holm_p'])<1e-12, (n,k,'Holm'))
            for key,flag in [('positive_support',1),('negative_support',-1)]:
                require(r[key] == (high < .05 and flag*r['rps']['value']>0), (n,k,key))
        require(len(p)=={138:4,140:6,142:4}[n], (n,'multiplicity'))

    a,b,c=[tables[n] for n in (138,140,142)]
    one = a['budgets']['100x1']['raw']
    policies=one['all_pairs']['policies']
    def risk(p,k):
        return p[k]['rps']['value']
    for k,label in [('spearman','Spearman correlation'),('pearson','Pearson correlation'),
                    ('mse','Mean squared error'),('constant','Constant')]:
        r=a['primary'][k+'_minus_rps']
        diff=risk(policies,k)-risk(policies,'rps')
        require(abs(diff-r['rps']['value'])<1e-12 and abs(100*diff/risk(policies,'constant')-r['rps_points']['value'])<1e-10, k)
        has(tex,f"{label} & {risk(policies,k):.5f} & ${diff:+.5f}$ & ${interval(r['rps_points'])}$")
        require(round(r['holm_p'],4)==.0008, 'adjusted 138 test')
        if k in ('constant','mse'):
            has(body,f"{abs(r['rps_points']['value']):.2f}~sp")
    has(tex,f"Proper score & {risk(policies,'rps'):.5f}")
    require(len(one['pairs'])==6 and all(risk(v['policies'],'rps')>risk(v['policies'],'constant') for v in one['pairs'].values()),'138 pair count')
    pairs=data(138,'lock.json')['budgets']['100x1']['pairs']
    require(sum(v['selected']['rps']!=v['selected']['mse'] for v in pairs.values())==2,'138 disagreements')
    has(tex,f"{data(138,'replay_receipt.json')['test_votes']:,} individual votes on {a['test_items']}")
    for k in ('rps','constant'):
        has(tex,f"{risk(a['budgets']['100x1']['recalibrated']['all_pairs']['policies'],k):.5f}")
    pv=b['conditional']['policies']
    for k in ['rps','constant']:
        has(tex,f"{risk(pv,k):.5f}")
    x=b['primary']['constant_minus_rps']['rps']
    has(tex,f"{x['value']:.5f}"+r"$ $["+','.join(f'{v:.5f}' for v in x['ci95'])+']')
    for k in ['spearman','pearson','mse']:
        r=b['primary'][k+'_minus_rps']
        require(r['positive_support'] and r['holm_p']<=.0036, '140 support')
        has(tex,f"{r['rps']['value']:.5f}")
    require(b['fixed_draw_descriptive']['choices']['rps']['fallback_fraction']==1,'140 fallback')
    j=b['joint_stability']
    has(tex,f"{j['draws']*j['paired']['constant_minus_rps']['rps_fraction']['second_harmed']:,.0f} of {j['draws']:,}")
    require(c['digit_mass_gate_pass'] and c['test_items']==500,'142 elicitation')
    has(tex,f"{c['test_votes']:,} individual votes on {c['test_items']}")
    for name,chosen in [('A','07'),('B','00')]:
        arm=c['arms'][name]
        require(set(arm['selected'].values())=={chosen},'142 model ID')
        row=[name]
        for model in ('00','06','07','09'):
            s=f"{risk(arm['judges'],model):.5f}"
            row.append(r'\textbf{'+s+'}' if model==chosen else s)
            has(docs,s)
        r=arm['paired']['constant_minus_rps']['rps_points']
        row.extend([f"{risk(arm['policies'],'constant'):.5f}",'$'+interval(r)+'$'])
        has(tex,' & '.join(row))
    for k in ['rps','constant']:
        p=c['policies'][k]
        for key,d in [('rps',5),('abs_pass_error_pp',2)]:
            for text in (tex,docs):
                has(text,f"{p[key]['value']:.{d}f}")
        for key in ['ce_nats','tvd']:
            has(docs,f"{p[key]['value']:.3f}")
    for k,r in c['primary'].items():
        selector=k.split('_')[0]
        require(abs(risk(c['policies'],selector)-risk(c['policies'],'rps')-r['rps']['value'])<1e-12,'142 contrast')
        if k!='constant_minus_rps':
            require(r['rps']['ci95']==[0.,0.] and r['holm_p']==1. and r['rps']['value']==0, k)
        else:
            require(r['positive_support'] and not r['material_advantage'] and r['rps_points']['ci95'][0]<1,'142 threshold')
            has(tex,interval(r['rps_points']).replace(r'\;', '$ $'))
            has(tex,f"p={r['holm_p']:.4f}")
            has(body,f"{r['rps_points']['value']:.2f}~sp")
        d=c['stability']['contrasts'][k]
        rates=' & '.join(f'{100*d[sign]:.2f}'+r'\%' for sign in ['positive','zero','negative'])
        lo,hi=d['rps_points']['central95']
        has(tex,rates+f' & $[{lo:.2f},{hi:.2f}]$')
        for quant in d['rps_points']['central95']:
            has(docs,f'{quant:.2f}'.replace('-','−'))
        for sign in ['positive','negative','zero']:
            if d[sign]>0:
                has(docs,f"{100*d[sign]:.2f}%")
    for t in (tex,body):
        has(t,f"{100*c['stability']['contrasts']['constant_minus_rps']['positive']:.1f}"+r'\%')
    z=data(142,'batch_one/comparison.json')
    require(z['same_choices'] and z['registered']['choices']==z['batch_one']['choices'],'unchanged choices')
    has(tex,f"{z['modal_changes']} modal grades")
    has(tex,interval(z['batch_one']['primary']['constant_minus_rps']['rps_points']).replace(r'\;', '$ $'))
    has(tex,f"{100*z['batch_one']['stable_fraction']:.2f}"+r'\%')
    return checks


def check(paper=P):
    return audit((paper/'sections/D_individual.tex').read_text(), (paper/'sections/04b_stress_tests.tex').read_text(),
                 {n:data(n) for n in (138,140,142)}, (folder(142)/'results.md').read_text())


if __name__=='__main__':
    print('PASS',check(),'individual-context numerical and directional checks.')
