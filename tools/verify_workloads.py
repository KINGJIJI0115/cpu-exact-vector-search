"""Verify bundled inputs and, optionally, the prepared vectors used in experiments."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', action='store_true', help='Also check eight prepared vector/neighbor files')
    args = parser.parse_args()
    files = json.loads((ROOT / 'DATA_MANIFEST.json').read_text(encoding='utf-8'))['files']
    if args.prepared:
        files = {**files, **json.loads((ROOT / 'docs/PREPARED_DATA_MANIFEST.json').read_text(encoding='utf-8'))['files']}
    bad = []
    for name, expected in files.items():
        path = ROOT / name
        if not path.is_file() or path.stat().st_size != expected['bytes'] or digest(path) != expected['sha256']:
            bad.append(name)
    print(json.dumps(dict(status='passed' if not bad else 'failed', checked=len(files), prepared=args.prepared, bad=bad)))
    return bool(bad)


if __name__ == '__main__':
    raise SystemExit(main())
