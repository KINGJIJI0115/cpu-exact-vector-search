"""Export completed round-five evidence, excluding rebuildable reference caches."""
import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    root = a.root.resolve()
    assert json.loads((root/'round5/SUCCESS.json').read_text())['status'] == 'passed'
    sources = [(p, p.relative_to(root).as_posix()) for p in sorted((root/'round5').rglob('*'))
               if p.is_file() and '.oracle_cache' not in p.parts and p.suffix != '.lock']
    build = root/'experiments/v3/build'
    sources += [(p, 'native-build/'+p.relative_to(build).as_posix()) for p in sorted(build.rglob('*'))
                if p.is_file() and p.suffix in ('.json', '.cpp')]
    sources += [(p, 'source/'+p.name) for p in sorted((root/'experiments/v3').glob('*'))
                if p.is_file() and p.suffix in ('.py', '.cpp')]
    assert not a.out.exists()
    files = []
    with tarfile.open(a.out, 'w:gz') as archive:
        for p, name in sources:
            assert not p.is_symlink() and p.suffix != '.so'
            content = p.read_bytes()
            entry = tarfile.TarInfo(name)
            entry.size = len(content)
            archive.addfile(entry, io.BytesIO(content))
            files.append(dict(path=name, bytes=len(content), sha256=hashlib.sha256(content).hexdigest()))
        content = (json.dumps(dict(files=files, exclusions=['rebuildable .oracle_cache', '*.lock', 'native binaries']), indent=2)+'\n').encode()
        entry = tarfile.TarInfo('export.json')
        entry.size = len(content)
        archive.addfile(entry, io.BytesIO(content))
    print(json.dumps(dict(files=len(files), bytes=a.out.stat().st_size)))


if __name__ == '__main__':
    main()
