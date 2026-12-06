"""Copy completed measurement records, excluding derived indexes and private caches."""
import argparse,hashlib,json,shutil
from pathlib import Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--runtime',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--host',choices=['local','server'],required=True);a=ap.parse_args()
    run=a.runtime/'experiments/v4/runs';a.out.mkdir(parents=True,exist_ok=False);files={};excluded=[]
    ignore_parts={'.oracle_cache','indexes','__pycache__','.deps'}
    for p in sorted(run.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(run)
        if any(part in ignore_parts for part in rel.parts) or p.suffix in {'.v4idx','.index','.so','.lock'} or p.name in {'triad','check'}:
            excluded.append(str(rel));continue
        # Preserve raw records, formulas and frozen source; omit executables regardless of name.
        with p.open('rb') as fp:magic=fp.read(4)
        if magic==b'\x7fELF':excluded.append(str(rel));continue
        target=a.out/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target);files[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
    extra=a.out/'runtime';extra.mkdir()
    for name in ['run_final.py','run_acceptance.py','run_supplement.py']:
        p=run.parent/name
        if p.exists():shutil.copy2(p,extra/name);files['runtime/'+name]=hashlib.sha256(p.read_bytes()).hexdigest()
    p=run.parent/'build/build.json';shutil.copy2(p,extra/'build.json');files['runtime/build.json']=hashlib.sha256(p.read_bytes()).hexdigest()
    record=dict(status='archived',host=a.host,files=files,excluded_count=len(excluded),excluded_classes=['derived persisted indexes','compiled executables/libraries','private reference caches','lock files'],
                main_performance='final-* and app-*; development uses pilot-fixed-*',diagnostic_only='pilot-* without fixed; early failed TSan/address-layout records',scope='Original raw file contents retained. Fresh reproduction creates its own live indexes and profiles under runs; these archived selections are evidence.')
    (a.out/'ARCHIVE_MANIFEST.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(status='archived',files=len(files),host=a.host)))

if __name__=='__main__':main()
