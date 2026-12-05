"""Export only round-four evidence and measured source snapshots, no workloads."""
import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path


def main():
    ap=argparse.ArgumentParser()
    for name in ['runtime','old-root','out']: ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args(); root=a.runtime.resolve()
    assert root.is_dir() and a.old_root.is_dir() and not a.out.exists()
    records=[]
    def checked(info):
        if info.issym() or info.islnk(): raise ValueError('Evidence must be regular files')
        if info.name.endswith('.lock'): return None
        return info
    with tarfile.open(a.out,'w:gz') as archive:
        for path in sorted(root.glob('round4-*')):
            if path.suffix=='.lock': continue
            archive.add(path,arcname=path.name,filter=checked)
            files=[path] if path.is_file() else path.rglob('*')
            for file in files:
                if file.is_file() and file.suffix!='.lock':
                    records.append(dict(path=str(file.relative_to(root)),sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
        for version,source in [('old',a.old_root),('new',root)]:
            for name in ['halving_policy.py','calibrate_integrated.py']:
                archive.add(source/'experiments/v3'/name,arcname=f'policy-source-{version}/{name}',filter=checked)
        for name in ['build.json','candidate.cpp','benchmark.cpp']:
            archive.add(root/'experiments/v3/build/avx512'/name,arcname=f'native-build/{name}',filter=checked)
        meta=json.dumps(dict(source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),files=records),indent=2).encode()
        info=tarfile.TarInfo('export.json'); info.size=len(meta); archive.addfile(info,io.BytesIO(meta))
    print(json.dumps(dict(status='passed',files=len(records),bytes=a.out.stat().st_size)))


if __name__=='__main__': main()
