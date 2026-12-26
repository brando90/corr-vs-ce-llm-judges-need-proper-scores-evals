"""Rebuild the fixed HelpSteer2 panel offline, before any judge calls.

Example: python3 prepare.py --source /path/to/raw --out /path/outside/repo
Use NVIDIA HelpSteer2 at REVISION below (CC BY 4.0). Supply train.jsonl.gz,
validation.jsonl.gz, and disagreements/disagreements.jsonl.gz (or its basename).
Only prep_manifest.json may be shared from the outputs. Judge input items.jsonl
and individual helpfulness votes in votes.jsonl stay outside the repository.
"""
import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import unicodedata

HERE = Path(__file__).resolve().parent
REVISION = '990b2711a36180dd19d9c94b8627844866f8982a'
SOURCES = {
    'train': 'c0d7e91d738d42e8a08070db26c4c09a9c7631308e1f0fd380ff43d130c9f713',
    'validation': '610eeb5289494d613c4c0f70aade2df8df0b499f3a24e76d232f74e6909d010a',
    'disagreements': '53435e0e2926620bf08ce91f278d7368ee6903f416a47764fe8839f3b71b3ab4',
}
LIMIT = 2000
SPLITS = {'val': 100, 'cal': 100, 'test': 400}

# Exposure sources are pinned for audit. No other repository is needed to replay.
# The numbers below are zero-based public train rows used only to block prompts.
# Study 27 uses the row encoded in item_id. For 37 and 43, map each manifest's
# "row" into preference.jsonl.gz and keep the first train row with that prompt.
# Every official validation prompt (including 37's 40 such rows) is blocked.
PRIOR_SHA256 = {
    '27/results/scores_astra_codex_exp27.csv': '14d182fad95e6557e79be5b200debba525773d1130530dfa4663a764cabefd1a',
    '37/results/manifest.json': 'e8c626f979a9eed94b1041e45eb91a000f2e110e0edd09070aadc71e5e6f8d99',
    '43/results/manifest.json': '2ebce0ac0df3a4af02d2b752794f962c765b911a05cd74773882d59f0e76404f',
    'preference.jsonl.gz': 'a5cd48600fb7a330cf0ccc8f59051e24e8f236907c379f42eff1ba18da55204b',
}
PRIOR_ROWS = {
    27: (
        128, 154, 288, 326, 474, 544, 716, 809, 874, 878, 966, 988, 1054, 1082, 1128, 1156, 1162,
        1213, 1226, 1264, 1268, 1316, 1462, 1488, 1652, 1686, 1810, 1818, 1894, 1983, 2004, 2014,
        2163, 2220, 2520, 2522, 2737, 2752, 3070, 3272, 3564, 3882, 4378, 4454, 4980, 5376, 5409,
        5434, 5532, 6464, 6471, 6521, 6680, 6810, 6864, 7222, 7236, 7280, 7300, 7305, 7320, 7326,
        7408, 7516, 7550, 7606, 7614, 7648, 7722, 7832, 8071, 8078, 8108, 8126, 8334, 8376, 8464,
        8484, 8500, 8590, 8716, 8792, 8802, 8810, 8934, 9064, 9214, 9256, 9301, 9364, 9408, 9430,
        9464, 9608, 9792, 9830, 9849, 9926, 9932, 10075, 10150, 10248, 10293, 10322, 10376, 10818,
        10912, 10948, 10954, 11002, 11010, 11327, 11404, 11434, 11444, 11564, 11666, 11816, 12030,
        12262, 12352, 12468, 12545, 12606, 12658, 12677, 12772, 12858, 12908, 12918, 12948, 13084,
        13106, 13182, 13266, 13268, 13278, 13376, 13394, 13405, 13516, 13594, 13732, 13789, 13848,
        13964, 13976, 14042, 14046, 14244, 14370, 14392, 14400, 14436, 14564, 14720, 14740, 14836,
        14866, 15036, 15052, 15070, 15080, 15100, 15256, 15335, 15472, 15520, 15612, 15652, 15687,
        15706, 15860, 15942, 16269, 16322, 16516, 16547, 16568, 16710, 16722, 16938, 16987, 17690,
        17930, 18206, 18266, 18440, 18554, 18610, 18911, 19044, 19088, 19170, 19274, 19714, 19848,
        19983, 20009, 20080,
    ),
    37: (
        142, 386, 412, 424, 492, 542, 566, 568, 660, 722, 798, 840, 952, 1020, 1166, 1272, 1364,
        1368, 1476, 1616, 1682, 1870, 1946, 2086, 2254, 2256, 2262, 2358, 2398, 2440, 2608, 2726,
        3074, 3334, 3350, 3354, 3478, 3750, 3866, 4200, 4256, 4482, 4598, 4758, 4792, 4886, 4892,
        4914, 4962, 5206, 5450, 5580, 5584, 5598, 5630, 5738, 5786, 5882, 5996, 6104, 6116, 6272,
        6350, 6360, 6490, 6522, 6566, 6568, 6648, 6742, 6790, 6916, 6964, 6966, 6970, 7124, 7456,
        7560, 7664, 7790, 7888, 7918, 7928, 8074, 8104, 8224, 8290, 8344, 8490, 8498, 8630, 8710,
        8814, 8834, 8894, 8976, 8980, 9318, 9362, 9384, 9432, 9474, 9556, 9586, 9802, 9820, 9826,
        9832, 10046, 10164, 10206, 10238, 10404, 10460, 10498, 10508, 10658, 10690, 10750, 10754,
        10836, 10860, 10936, 11058, 11084, 11204, 11428, 11648, 11698, 11790, 11928, 11936, 12032,
        12124, 12176, 12338, 12464, 12620, 12724, 12830, 12872, 12888, 13006, 13066, 13096, 13114,
        13126, 13262, 13298, 13332, 13354, 13378, 13422, 13636, 13652, 13700, 13892, 13972, 14056,
        14096, 14164, 14394, 14494, 14536, 14676, 14746, 14832, 14924, 14992, 15134, 15164, 15202,
        15244, 15318, 15532, 15598, 15606, 15786, 16014, 16024, 16056, 16210, 16300, 16384, 16430,
        16498, 16514, 16616, 16672, 16786, 16906, 16952, 17072, 17124, 17376, 17432, 17488, 17506,
        17524, 17534, 17604, 17684, 17804, 17944, 17970, 18186, 18230, 18244, 18470, 18640, 18834,
        18880, 18908, 19118, 19326, 19498, 19630, 19730, 19760, 19774, 19808, 20028, 20174, 20224,
    ),
    43: (
        762, 868, 920, 1878, 1904, 2148, 2268, 2338, 2524, 2742, 3700, 3806, 3894, 4916, 5526, 6308,
        6480, 6756, 7128, 7844, 9110, 9520, 9776, 9908, 10242, 11586, 11828, 11920, 12024, 12664,
        12922, 13518, 13552, 14600, 14700, 14894, 15020, 15054, 15524, 15536, 15930, 16070, 17906,
        18282, 18552, 18602, 19704, 20314,
    ),
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(text):
    return sha256(text.encode('utf-8')).hexdigest()


def normalize(s):
    return ' '.join(unicodedata.normalize('NFKC', s).casefold().split())


def source(raw, name):
    f = raw / (name + '.jsonl.gz')
    if name == 'disagreements' and not f.exists():
        f = raw / name / f.name
    require(sha256(f.read_bytes()).hexdigest() == SOURCES[name], 'Wrong input digest for ' + name)
    with gzip.open(f, 'rt', encoding='utf-8') as rows:
        yield from map(json.loads, rows)


def exposures(train, validation):
    # Experiment 25A extended the earlier 3,200-prompt ranking to 8,192.
    rank = sorted({p for p, _ in train}, key=lambda p: digest('exp24-prompt|' + p))
    require(len(rank) == 10161, 'Unexpected training prompt count')
    blocked, records = set(), {}
    for label, raw in [
        ('official_validation_including_98_and_112', [p for p, _ in validation]),
        ('exp24_25B_29_first_3200', rank[:3200]),
        ('exp25A_additional_4992', rank[3200:8192]),
        *[(f'sister_study_{key}', [train[i][0] for i in ids]) for key, ids in PRIOR_ROWS.items()],
    ]:
        prior = {normalize(p) for p in raw}
        records[label] = dict(raw_prompts=len(set(raw)), normalized_prompts=len(prior),
                              additional_normalized_prompts=len(prior - blocked))
        blocked.update(prior)
    answers = {normalize(a) for p, a in train + validation if normalize(p) in blocked}
    return blocked, answers, records


def encode(rows):
    return ''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n' for r in rows).encode()


def build(raw):
    train, validation = [[(r['prompt'], r['response']) for r in source(raw, key)]
                         for key in ('train', 'validation')]
    blocked, answers, records = exposures(train, validation)
    by_pair, repeats = {}, 0
    for r in source(raw, 'disagreements'):
        key = r['prompt'], r['response']
        votes = r['helpfulness']
        require(type(votes) is list and all(type(y) is int and 0 <= y <= 4 for y in votes),
                'Invalid helpfulness vote')
        if key in by_pair:
            require(by_pair[key] == votes, 'Conflicting duplicate vote list')
            repeats += 1
        by_pair[key] = votes
    require(len(by_pair) == 23651 and repeats == 1, 'Unexpected vote table')
    require(all(k in by_pair for k in train), 'Missing vote row')
    # Filter on availability and text only. Official scalar labels are unused.
    eligible, rejects = defaultdict(list), Counter()
    for p, a in train:
        q, b = normalize(p), normalize(a)
        if not q or not b:
            rejects['empty_text'] += 1
        elif q in blocked:
            rejects['prior_prompt'] += 1
        elif b in answers:
            rejects['prior_answer'] += 1
        elif len(p.encode()) + len(a.encode()) > LIMIT:
            rejects['over_byte_limit'] += 1
        elif len(by_pair[p, a]) < 2:
            rejects['too_few_votes'] += 1
        else:
            require('\0' not in p+a, 'Null in item key')
            uid = digest('exp138-pair|' + p + '\0' + a)
            eligible[q].append((uid, b, p, a))
    candidates, seen = [], set()
    for q in sorted(eligible, key=lambda t: digest('exp138-prompt|' + t)):
        for uid, b, p, a in sorted(eligible[q]):
            if b not in seen:
                seen.add(b)
                candidates.append((uid, p, a))
                break
    slots = [split for split, n in SPLITS.items() for _ in range(n)]
    require(len(candidates) >= len(slots), 'Insufficient disjoint items')
    items, labels = [], []
    for split, (uid, p, a) in zip(slots, candidates):
        items.append(dict(id=uid, split=split, prompt=p, response=a))
        labels.append(dict(id=uid, votes=by_pair[p, a]))
    qs = {normalize(r['prompt']) for r in items}
    rs = {normalize(r['response']) for r in items}
    require(len(qs) == len(rs) == len({r['id'] for r in items}) == len(slots), 'Repeated item')
    require(not qs.intersection(blocked) and not rs.intersection(answers), 'Prior exposure')
    require(Counter(r['split'] for r in items) == SPLITS, 'Wrong split size')
    outputs = {'items.jsonl': encode(items), 'votes.jsonl': encode(labels)}
    manifest = dict(
        experiment=138, dataset='nvidia/HelpSteer2', revision=REVISION, attribute='helpfulness',
        source_sha256=SOURCES, source_rows=dict(train=len(train), validation=len(validation),
                                              unique_vote_pairs=len(by_pair), vote_duplicates_removed=repeats),
        exposure_sources_sha256=PRIOR_SHA256, exposure_exclusions=records,
        exposure_scope='Identified earlier panels only. Public corpus, no assurance against model pretraining or other uses.',
        blocked_normalized_prompts=len(blocked), blocked_normalized_responses=len(answers),
        normalization='NFKC, casefold, collapse whitespace; original text retained for judges',
        exclusions_in_order=dict(rejects), max_combined_utf8_bytes=LIMIT, min_votes=2,
        eligible_response_rows=sum(map(len, eligible.values())), eligible_prompts=len(eligible),
        distinct_candidate_pairs=len(candidates), split_order=list(SPLITS), split_sizes=SPLITS,
        distinct_prompts=len(qs), distinct_responses=len(rs),
        prior_prompt_overlap=len(qs & blocked), prior_response_overlap=len(rs & answers),
        output_sha256={k: sha256(v).hexdigest() for k, v in outputs.items()})
    return outputs, (json.dumps(manifest, indent=2) + '\n').encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--check', action='store_true', help='Rebuild and compare bytes without writing')
    args = parser.parse_args()
    folder = args.out.resolve()
    require(not folder.is_relative_to(HERE.parents[1]), 'Keep raw outputs outside the repository')
    blobs, report = build(args.source)
    paths = {folder / name: data for name, data in blobs.items()}
    paths[HERE / 'prep_manifest.json'] = report
    for path, data in paths.items():
        if args.check or path.exists():
            require(path.read_bytes() == data, 'Output mismatch for ' + path.name)
    if not args.check:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        for path, data in paths.items():
            if not path.exists():
                with path.open('xb') as f:
                    f.write(data)
    print(report.decode(), end='')


if __name__ == '__main__':
    main()
