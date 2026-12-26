"""Enumerate the comparator hash offsets in the frozen Experiment 124 bootstrap.

Run with Python 3 and NumPy 2.2.6 from the repository. This uses only archived
paired differences, cluster assignments, registration and aggregate results.
It neither calls models nor reruns validation or selection.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import zlib

import numpy as np

HERE = Path(__file__).resolve().parent
OFFSETS = DRAWS = 1000
CHECK_ATOL = 1e-14


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bootstrap_means(seed, grouped, d):
    """Expand whole clusters in draw order, including unequal cluster sizes."""
    g = len(grouped)
    ids = np.random.default_rng(seed).integers(g, size=(DRAWS, g), dtype=np.int32)
    if grouped.shape[1] == 1:
        # Column-wise means keep the original contiguous reduction order.
        return np.stack([x[grouped[:, 0]][ids].mean(axis=1) for x in d])
    indices = grouped[ids].reshape(DRAWS, -1)
    valid = indices >= 0
    sizes = valid.sum(axis=1)
    means = np.empty((len(d), DRAWS))
    for size in np.unique(sizes):
        # Grouping by size keeps every row contiguous after removing padding.
        keep = sizes == size
        take = indices[keep][valid[keep]].reshape(-1, size)
        for i, x in enumerate(d):
            means[i, keep] = x[take].mean(axis=1)
    return means


def check_reference(seed, grouped, d, fast):
    """Check the optimization against the literal repeated choice and expansion."""
    rng = np.random.default_rng(seed)
    clusters = np.arange(len(grouped))
    for b in range(DRAWS):
        sampled = rng.choice(clusters, size=len(clusters), replace=True)
        ix = grouped[sampled].ravel()
        ix = ix[ix >= 0]
        means = [float(np.mean(x[ix])) for x in d]
        require(np.array_equal(fast[:, b], means), 'choice or reduction mismatch')


def sweep(name, cells, rows, seed, quick=False):
    by_item = [rows[name, c['comparator']] for c in cells]
    keys = [[(r['item_index'], r['cluster_id']) for r in rr] for rr in by_item]
    require(keys[0] == keys[1], 'unpaired item ordering')
    groups = defaultdict(list)
    for i, (_, cluster) in enumerate(keys[0]):
        groups[cluster].append(i)
    grouped = np.full((len(groups), max(map(len, groups.values()))), -1, np.int32)
    for i, cid in enumerate(sorted(groups)):
        grouped[i, :len(groups[cid])] = groups[cid]
    d = np.array([[float(r['d_nrps']) for r in rr] for rr in by_item])
    for c, x in zip(cells, d):
        require(c['n_clusters'] == len(groups) and c['n_items'] == len(x), 'size')
        require(abs(x.mean() - c['mean_d']) <= CHECK_ATOL, 'paired mean')
        require(c['bootstrap']['n_draws'] == DRAWS and c['bootstrap']['all_valid'], 'draws')
    base = seed + zlib.crc32(name.encode()) % 100000 + 777
    if quick:
        # Offsets independently recovered by the exhaustive default run.
        observed = {'spearman': 768, 'pearson': 477}
        for c, x in zip(cells, d):
            rng_seed = base + observed[c['comparator']]
            means = bootstrap_means(rng_seed, grouped, x[None, :])[0]
            target = [c['bootstrap'][k] for k in ('mean', 'lo', 'hi')]
            values = [means.mean(), *np.percentile(means, [2.5, 97.5])]
            require(np.array_equal(values, target), 'archived bootstrap mismatch')
        return
    all_tied = bool(np.all(d == 0))
    stats = np.zeros((OFFSETS, len(cells), 3))
    for offset in range(1 if all_tied else OFFSETS):
        means = bootstrap_means(base + offset, grouped, d)
        if offset == 0:
            check_reference(base, grouped, d, means)
        stats[offset, :, 0] = means.mean(axis=1)
        stats[offset, :, 1:] = np.percentile(means, [2.5, 97.5], axis=1).T
    require(np.isfinite(stats).all(), 'undefined bootstrap result')
    for c, s in zip(cells, stats.transpose(1, 0, 2)):
        target = np.array([c['bootstrap'][k] for k in ('mean', 'lo', 'hi')])
        match = np.flatnonzero(np.all(np.abs(s - target) <= CHECK_ATOL, axis=1))
        require(len(match), f"archived result missing: {name} {c['comparator']}")
        if c['ttest']['inconclusive_reason'] is not None:
            require(all_tied, 'unexpected inconclusive test')
            verdicts = Counter({'INCONCLUSIVE_TEST': OFFSETS})
        else:
            eligible = c['mean_d'] > 0 and c['p_holm'] < 0.05
            verdicts = Counter('SUPPORTED' if eligible and lo > 0 else 'NOT_SUPPORTED'
                               for lo in s[:, 1])
        yield dict(pool=name, comparator=c['comparator'], n_clusters=len(groups),
                   n_items=len(keys[0]), archived=c['verdict'], decisions=dict(verdicts),
                   all_offsets_agree=verdicts[c['verdict']] == OFFSETS,
                   match_count=len(match), matched_offsets=None if all_tied else match.tolist(),
                   identical_zero_differences=all_tied,
                   archived_interval=target[1:].tolist(),
                   lower_endpoint_range=[float(s[:, 1].min()), float(s[:, 1].max())],
                   upper_endpoint_range=[float(s[:, 2].min()), float(s[:, 2].max())])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick', action='store_true',
                        help='Check the recovered offsets exactly without writing output.')
    quick = parser.parse_args().quick
    root, = HERE.parent.glob('124_*')
    items = root / 'results/primary_items.csv'
    frozen = root / 'results/exp124_results.json'
    registration = root / 'REGISTRATION.json'
    seed = json.loads(registration.read_text())['analysis']['seed']
    result = json.loads(frozen.read_text())
    require(seed == result['registration']['analysis']['seed'], 'registration mismatch')
    pools = defaultdict(list)
    for c in result['primary_cells']:
        require(c['status'] == 'valid' and c['metric'] == 'nrps', 'unexpected cell')
        pools[c['pool']].append(c)
    rows = defaultdict(list)
    with items.open(newline='') as f:
        for r in csv.DictReader(f):
            rows[r['pool'], r['comparator']].append(r)
    require(len(pools) == 7 and len(rows) == 14, 'incomplete results')
    cells = []
    for name, pair in sorted(pools.items()):
        require({c['comparator'] for c in pair} == {'spearman', 'pearson'}, 'pair')
        cells.extend(sweep(name, pair, rows, seed, quick=quick))
        if quick:
            print(name, 'matched both archived means and both intervals exactly')
            continue
        print(name, [(c['match_count'], c['matched_offsets'], c['decisions']) for c in cells[-2:]], flush=True)
    if quick:
        return
    common = {}
    for comparator in ('spearman', 'pearson'):
        offsets = set(range(OFFSETS))
        for c in cells:
            if c['comparator'] == comparator and c['matched_offsets'] is not None:
                offsets.intersection_update(c['matched_offsets'])
        require(len(offsets) == 1, 'no unique common comparator offset')
        common[comparator] = offsets.pop()
    report = dict(experiment=124, seed=seed, numpy=np.__version__, draws=DRAWS,
                  offsets_per_cell=OFFSETS, atol=CHECK_ATOL, common_offsets=common,
                  n_stable=sum(c['all_offsets_agree'] for c in cells),
                  n_cells=len(cells), archived_verdicts=dict(Counter(c['archived'] for c in cells)),
                  sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest()
                          for p in (items, frozen, registration, root / 'scripts/run_exp124.py')},
                  cells=cells)
    HERE.joinpath('replay124.json').write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    print(common, report['n_stable'], '/', len(cells), report['archived_verdicts'])


if __name__ == '__main__':
    main()
