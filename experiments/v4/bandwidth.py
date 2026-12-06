"""Bounded standalone triad experiment; does not infer physical DRAM traffic."""
import argparse,json,os,statistics,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cpus',required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();cpus=list(map(int,a.cpus.split(',')))
    if not set(cpus)<=os.sched_getaffinity(0):raise ValueError('CPU unavailable')
    a.out.mkdir(parents=True,exist_ok=False);binary=a.out/'triad';flags=['-O3','-std=c++17','-mavx2','-ffp-contract=off','-pthread']
    subprocess.run(['g++',*flags,str(HERE/'src/bandwidth.cpp'),'-o',str(binary)],check=True)
    groups=[cpus[:t] for t in [1,2,4,8] if t<=len(cpus)]+[[c] for c in cpus[1:]];rows=[]
    for group in groups:
        row=json.loads(subprocess.check_output([str(binary),*map(str,group)],text=True));row['cpus']=group;row['median_seconds']=statistics.median(row['seconds']);row['logical_gbps']=row['logical_bytes_per_repeat']/row['median_seconds']/1e9;rows.append(row)
    topology=subprocess.check_output(['lscpu','-J'],text=True)
    (a.out/'SUCCESS.json').write_text(json.dumps(dict(status='passed',cpus=cpus,flags=flags,rows=rows,topology=json.loads(topology),scope='Three 128 MiB arrays, seven timed repeats after warmup. 2 reads + 1 write logical volume; write allocate/cache effects are not hardware measured.'),indent=2)+'\n')
if __name__=='__main__':main()
