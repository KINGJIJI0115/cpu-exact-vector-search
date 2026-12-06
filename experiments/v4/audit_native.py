"""Check the actual final library's dynamic dependencies and defined entry points."""
import argparse,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();lib=HERE/'build/libv4.so'
    symbols=subprocess.check_output(['nm','-D','-C',str(lib)],text=True);links=subprocess.check_output(['ldd',str(lib)],text=True)
    forbidden=['sgemm','dgemm','cblas_','faiss::','GOMP_','omp_get_','omp_set_']
    bad=[s for s in forbidden if s.lower() in symbols.lower()];assert not bad,bad
    for name in ['v4_create','v4_bind','v4_threads','v4_search','v4_destroy']:assert name in symbols
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(dict(status='passed',sha256=hashlib.sha256(lib.read_bytes()).hexdigest(),forbidden_symbols=forbidden,dynamic_dependencies=links,dynamic_symbols=symbols),indent=2)+'\n')
if __name__=='__main__':main()
