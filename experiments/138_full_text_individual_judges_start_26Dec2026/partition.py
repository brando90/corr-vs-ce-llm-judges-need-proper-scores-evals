"""Partition the fixed export by study role without interpreting vote values."""
import hashlib
import json
from pathlib import Path
import sys


def split(folder):
    expected = json.loads(Path(__file__).with_name('prep_manifest.json').read_bytes())
    files = {}
    for name, digest in expected['output_sha256'].items():
        buf = (folder/name).read_bytes()
        if hashlib.sha256(buf).hexdigest() != digest:
            raise ValueError(name)
        files[name] = buf.splitlines(keepends=True)
    groups = {key: [] for key in ('val', 'cal', 'test')}
    for item, row in zip(files['items.jsonl'], files['votes.jsonl'], strict=True):
        rec = json.loads(item)
        assert rec['id'] == json.loads(row)['id']
        groups[rec['split']].append(row)
    assert sum(groups.values(), []) == files['votes.jsonl']
    digests = {}
    for role, rows in groups.items():
        name = role + '.jsonl'
        assert len(rows) == expected['split_sizes'][role]
        data = b''.join(rows)
        (folder/name).write_bytes(data)
        digests[name] = hashlib.sha256(data).hexdigest()
    (folder/'vote_hashes.json').write_text(json.dumps(digests, indent=2)+'\n')


if __name__ == '__main__':
    split(Path(sys.argv[1]))
