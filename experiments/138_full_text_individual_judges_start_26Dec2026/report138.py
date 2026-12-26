"""Render the registered comparisons from the fixed outputs only."""
import json
from pathlib import Path
from hashlib import sha256
from statistics import median

here=Path(__file__).resolve().parent
def read(name):
    return json.loads((here/name).read_bytes())


def render():
    s=read('scores.json')
    l=read('lock.json')
    r=read('replay_receipt.json')
    assert s['lock_sha256']==sha256((here/'lock.json').read_bytes()).hexdigest()
    assert r['status']=='PASS' and r['test_items']==s['test_items']
    rows=[]
    a=rows.append
    names=dict(rps='Proper score',spearman='Spearman',pearson='Pearson',mse='Mean squared error',constant='Constant')
    arm=s['budgets']['100x1']['raw']
    a(f"""# Relative gains and absolute losses on individual HelpSteer2 prompts

**Status** Complete on 12-26-2026 · [Dated document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

**TLDR** Using individual human votes to choose the smaller ranked probability score (RPS) reduced test loss relative to both correlations and mean squared error. Every selected judge still had higher observed loss than a constant. The registered deployment criterion failed.

We collected 7,200 full-context forecasts from 12 small public checkpoints on 600 distinct prompts from the public HelpSteer2 training partition. We excluded previously identified prompts and responses. The corpus was used before. No claim about pretraining exposure, unseen corpora or frontier judges follows. The six fixed pairs share {s['test_items']} held-out prompts with {r['test_votes']:,} human helpfulness votes. One ballot per prompt on 100 other prompts determined the choices, with no model fitting. A further 100 disjoint calibration prompts enter only the secondary analysis.

## Four registered comparisons

RPS is mean squared cumulative probability error at the four nonterminal grade cutoffs against individual votes, from zero to one, lower better. Equal weight per prompt and per pair. The last two effect columns use comparator loss minus RPS-selected loss. A point is 1% of constant risk. Positive favors selection by RPS. Pointwise percentile 95% intervals use 10,000 paired test-prompt resamples conditional on validation, shared across pairs. Two-sided tails with Holm adjustment across the four comparisons.

| Choice on validation | Held-out RPS | Loss difference [95% interval] | Points [95% interval] | Adjusted p |
|---|---:|---:|---:|---:|""")
    for k,name in names.items():
        risk=arm['all_pairs']['policies'][k]['rps']['value']
        if k=='rps':
            a(f'| {name} | {risk:.5f} | reference | reference | — |')
        else:
            v=s['primary'][k+'_minus_rps']
            def fmt(key,d):
                m=v[key]
                lo,hi=m['ci95']
                return f"{m['value']:+.{d}f} [{lo:+.{d}f}, {hi:+.{d}f}]"
            a(f"| {name} | {risk:.5f} | {fmt('rps',5)} | {fmt('rps_points',2)} | {v['holm_p']:.5f} |")
    a("""
## Which models changed the choice?

Entries name the chosen model in each exhaustive two-judge search. The last two columns give observed test loss for that pair. No individual pair carries a separate inferential verdict.

| Pair | RPS | Spearman | Pearson | Mean squared error | RPS-selected loss | Constant loss |
|---|---|---|---|---|---:|---:|""")
    for i,pair in l['budgets']['100x1']['pairs'].items():
        pol=arm['pairs'][i]['policies']
        assert pol['rps']['rps']['value']>pol['constant']['rps']['value']
        a('| '+' / '.join(pair['roster'])+' | '+' | '.join(pair['selected'][k] for k in list(names)[:-1])+f" | {pol['rps']['rps']['value']:.5f} | {pol['constant']['rps']['value']:.5f} |")
    a("""
The single forward pass predicts a rating digit, conditional on the next token being one of five bare digits. A low total probability on those tokens makes this interpretation fragile. All rows and models stayed in the comparisons, including low-mass predictions. One launcher failed before any prediction due to an import path. Retrying the unchanged model worked. The five GPU and seven CPU jobs used different hardware and two PyTorch versions. See the [run log](CKPT_corr-individual-judges.md).

| ID | Checkpoint | Minimum digit mass | Median | Below half out of 600 | Longest context, tokens |
|---|---|---:|---:|---:|---:|""")
    for i in range(12):
        m=read(f'predictions/{i:02d}.json')
        blob=(here/f'predictions/{i:02d}.jsonl').read_bytes()
        assert sha256(blob).hexdigest()==m['output_sha256']
        pred=list(map(json.loads,blob.splitlines()))
        assert len(pred)==600 and m['pin']==read('roster.json')[i]
        mass=[p['mass'] for p in pred]
        a(f"| {i:02d} | {m['pin']['id']} | {min(mass):.4g} | {median(mass):.5g} | {sum(x<.5 for x in mass)} | {max(p['tokens'] for p in pred)} |")
    a("""
## Secondary diagnostics

The first budget uses 100 prompts with one vote each. The other uses two different ballots on each of 50 prompts. For recalibration we fit one of nine cumulative-logit transformations on 100 additional votes and use all 200 votes for the constant. For each rule the table gives test RPS, then mean cross-entropy in nats, total variation from sparse item vote histograms and absolute error in the predicted fraction of votes at least three in percentage points. Lower is better throughout. These are descriptive.

| Budget | Deployment | Rule | RPS | Nats | Total variation | Rate error |
|---|---|---|---:|---:|---:|---:|""")
    for budget,b in s['budgets'].items():
        for mode in ['raw','recalibrated']:
            for k,name in names.items():
                p=b[mode]['all_pairs']['policies'][k]
                a(f"| {budget} | {mode} | {name} | {p['rps']['value']:.5f} | {p['ce_nats']['value']:.3f} | {p['tvd']['value']:.3f} | {100*p['abs_pass_bias']['value']:.2f} |")
    for k in ('spearman','pearson'):
        d=s['budgets']['100x1']['triage_diagnostic_raw'][k]
        a(f"\nAgainst {names[k]}, the validation rule predicted whether switching would save more than one point correctly for {d['correct']}/{d['pairs']} pairs. Always predicting no material gain got {d['always_no_correct']}/{d['pairs']}.")
    a("""
## Audit

[Registration](PROTOCOL.md) at 6cdb300 preceded inference. The [validation decisions](lock.json) were committed at 1a4aad6 before test scoring. Both steps reproduced exactly. The [independent replay](replay.py) recalculated all 48 selections, 12 maps, 168 losses and four paired intervals from individual votes twice. See the [receipt](replay_receipt.json), [full results](scores.json) and [reading guide](HOW_TO_READ_RESULTS.md). No new human labels or metered calls were purchased.

**TLDR-end:** [HelpSteer2 selection] Choosing the less costly judge in a pair did not justify deploying it.""")
    return '\n'.join(rows)+'\n'


if __name__=='__main__':
    print(render(),end='')
