"""Export completed raw measurements, excluding rebuildable private answer caches."""
import argparse
import hashlib
import json
import tarfile
from pathlib import Path


def main():
    ap=argparse.ArgumentParser();ap.add_argument('runtime',type=Path);ap.add_argument('out',type=Path)
    a=ap.parse_args();files=[]
    for folder in ['smoke','round6','crossover']:
        assert json.loads((a.runtime/folder/'SUCCESS.json').read_text())['status']=='passed'
        for p in sorted((a.runtime/folder).rglob('*')):
            if not p.is_file():continue
            rel=p.relative_to(a.runtime)
            if any(part.endswith('oracle-cache') or part=='.oracle_cache' or part=='__pycache__' for part in rel.parts):continue
            if p.suffix in ['.lock','.pyc','.so']:continue
            files.append((p,str(rel)))
    for name in ['run_round6_e2e.py','summarize_round6_e2e.py','confirm_round6_crossover.py','application_worker.py']:
        files.append((a.runtime/'experiments/v3'/name,'source/'+name))
    for name in ['adaptive.py','oracle_cache.py','calibrate.py','goal_scope.json']:
        files.append((a.runtime/'autotune_v2'/name,'source/autotune_v2/'+name))
    manifest={name:hashlib.sha256(p.read_bytes()).hexdigest() for p,name in files}
    export=a.runtime/'round6-export.json'
    export.write_text(json.dumps(dict(files=manifest,scope='Raw completed round6, smoke and crossover records; reconstructable reference caches and binaries excluded. Native source/build identity is frozen in plan.json and round5 evidence.'),indent=2)+'\n')
    assert not a.out.exists()
    with tarfile.open(a.out,'w:gz') as tar:
        for p,name in files:tar.add(p,arcname=name,recursive=False)
        tar.add(export,arcname='export.json',recursive=False)
    print(json.dumps(dict(files=len(files),bytes=a.out.stat().st_size,out=str(a.out))))


if __name__=='__main__':main()
