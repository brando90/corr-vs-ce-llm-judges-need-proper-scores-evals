#!/usr/bin/env python3
"""Experiment 80: semantic check of the rebuilt bundle against Experiment 29's archived scores.csv.

Recomputes Experiment 29's uniform / training_histogram / all_dev_histogram baselines (which depend on every draw's
train/val/cal order prefix, its sampled first votes, the held-out test histograms and the low/high-disagreement slices)
from the rebuilt bundle and compares them with the archived values. Writes results/bundle_semantics_check.json.
"""
import csv, glob, json, importlib.util, os, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
ex = glob.glob('experiments/29_four*/')[0]
s = importlib.util.spec_from_file_location('c29', ex + 'scripts/calibrate_and_score_exp29.py'); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
bundle = json.load(open('/lfs/skampere1/0/brando9/exp80_cache/exp29_bundle.json'))
rows = list(csv.DictReader(open(ex + 'results/scores.csv')))
maxd = 0.0; n = 0
for study, sname in [('chaos3_qwen','chaos3'),('alpha2_qwen','alpha2'),('dices3_qwen','dices3'),('hs2_qwen','hs2'),('chaos3_llama','chaos3'),('dices3_llama','dices3')]:
    suite = bundle['suites'][sname]; gt = c.load_suite_gt(suite); K = suite['K']
    for r in rows:
        if r['study'] != study or r['depth'] != '1' or r['method'] not in ('training_histogram','all_dev_histogram','uniform'): continue
        B = int(r['b_total']); vals = []; lo = []; hi = []
        for d in range(len(suite['draws'])):
            ds = suite['draws'][d]; ntr, nva = B//2, B//4
            p_tr = c._emp_targets(sname, ds, ds['train_order'][:ntr], 1, K); p_va = c._emp_targets(sname, ds, ds['val_order'][:nva], 1, K); p_ca = c._emp_targets(sname, ds, ds['cal_order'][:nva], 1, K)
            if r['method']=='training_histogram': q = (p_tr.sum(0)+0.5)/(p_tr.sum()+0.5*K)
            elif r['method']=='uniform': q = np.full(K, 1/K)
            else:
                t = p_tr.sum(0)+p_va.sum(0)+p_ca.sum(0); q = (t+0.5)/(t.sum()+0.5*K)
            Q = np.broadcast_to(q, gt['h_test'].shape)
            l = c.rps_per_item(Q, gt['h_test']); vals.append(l.mean()); lo.append(l[gt['mask_low_dis']].mean()); hi.append(l[gt['mask_high_dis']].mean())
        for a, b in ((np.mean(vals), r['rps']), (np.std(vals, ddof=1), r['rps_draw_sd']), (np.mean(hi), r['rps_high_dis'])):
            maxd = max(maxd, abs(a - float(b))); n += 1
res = {'n_values_compared': n, 'max_abs_diff': maxd, 'pass': maxd == 0.0}
print(res)
json.dump(res, open(glob.glob('experiments/80_model_size*/results')[0] + '/bundle_semantics_check.json', 'w'), indent=2)
