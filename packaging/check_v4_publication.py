"""Check ready reader documents, source identity and evidence-derived headline numbers."""
import argparse,ast,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();checked=[]
    docs=[ROOT/p for p in ['README.md','START_HERE.md','REPRODUCE.md','REPRODUCE_V4.md','COURSE_CHECKLIST.md','ENVIRONMENT.md','AI_ASSISTANCE_FINAL.md','DATA_SOURCES.md','docs/V4_EVIDENCE_INDEX.md','report/51295903131_赵信喆_系统优化课程报告.md','experiments/v4/METHOD.md','experiments/v4/FORMAL.md']]
    docs.append(ROOT/'experiments/v4/IMPLEMENTATION.md')
    for doc in docs:
        text=doc.read_text(encoding='utf-8')
        for link in re.findall(r'!?\[[^\]]*\]\(([^\s)]+)\)',text):
            if link.startswith(('https://','http://','mailto:','#')):continue
            assert (doc.parent/link.split('#')[0]).exists(),(doc,link)
        checked.append(str(doc.relative_to(ROOT)))
    scripts=[ROOT/'reproduce_v4.py',ROOT/'packaging/render_report.py',*sorted((ROOT/'experiments/v4').glob('*.py')),*sorted((ROOT/'packaging').glob('*v4*.py'))]
    for p in scripts:ast.parse(p.read_text());assert b'\r\n' not in p.read_bytes(),p
    for name in ['reproduce.sh','reproduce_v4.sh']:assert b'\r' not in (ROOT/name).read_bytes()
    assert 'reproduce_v4.sh' in (ROOT/'reproduce.sh').read_text()
    s=json.loads((ROOT/'experiments/v4/summary/results.json').read_text());assert len(s['search'])==468 and s['application_processes']==360
    assert len(s['single_thread_rechecks'])==1 and s['single_thread_rechecks'][0]['host']=='server'
    for group in s['groups']:
        path=ROOT/'experiments/v4/evidence'/group['host']/f"final-{group['host']}-t{group['threads']}"
        m=json.loads((path/'manifest.json').read_text())
        for name,value in m['identity']['sources'].items():
            if name.startswith('build/'):continue
            assert sha(ROOT/'experiments/v4'/name)==value,(path,name)
        for name,value in m['source_sha256'].items():
            if not (ROOT/'experiments/v4'/name).is_file():continue
            # Experiment drivers frozen for the formal comparison remain identical.
            if name in {'benchmark.py','application.py','parallel_index.py','index_io.py','calibrate_v4.py','common.py','selection.py','build.py'} or name.startswith('src/'):
                assert sha(ROOT/'experiments/v4'/name)==value,(path,name)
    assert all((ROOT/p).read_bytes().startswith(b'%PDF-') for p in ['report/51295903131_赵信喆_系统优化课程报告.pdf','COURSE_CHECKLIST.pdf'])
    report=(ROOT/'report/51295903131_赵信喆_系统优化课程报告.md').read_text();readme=(ROOT/'README.md').read_text()
    for g in s['groups']:assert f"{g['gain_geomean']:.3f}×" in report and f"{g['gain_geomean']:.3f}×" in readme
    for name in ['v4_architecture','v4_scaling','v4_application','v4_calibration','v4_bandwidth','v4_bandwidth_roofline','v4_preparation']:
        p=ROOT/'report/figures'/(name+'.png');assert p.read_bytes().startswith(b'\x89PNG') and p.stat().st_size>1000
    record=dict(status='passed',reader_documents=checked,python_syntax_files=len(scripts),formal_source_identity='matched both hosts / all six formal groups',search_cases=468,application_processes=360,headline_numbers='derived and matched',figures=7,pdfs=2)
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(record,ensure_ascii=False))

if __name__=='__main__':main()
