"""Run sanitizer-instrumented copies of the actual generated native source."""
import argparse,json,os,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--kind',choices=['address','thread'],required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    src=a.out/'checked.cpp';src.write_text((HERE/'build/v4.cpp').read_text()+'\n'+(HERE/'src/sanitizer_main.cpp').read_text())
    flags=['-std=c++17','-O1','-g','-mavx2','-mfma','-ffp-contract=off','-pthread','-fno-omit-frame-pointer','-fno-pie','-no-pie','-fsanitize='+('address,undefined' if a.kind=='address' else 'thread'),'-I'+str(HERE/'build')]
    executable=a.out/('check-'+a.kind)
    with (a.out/'build.log').open('w') as log:subprocess.run(['g++',*flags,str(src),'-o',str(executable)],stdout=log,stderr=subprocess.STDOUT,check=True)
    env=os.environ.copy();env.update(ASAN_OPTIONS='detect_leaks=1:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1',TSAN_OPTIONS='halt_on_error=1')
    command=[str(executable)]
    # Per-process personality only; never change the host's ASLR/sysctl settings.
    if a.kind=='thread' and shutil.which('setarch'):
        probe=subprocess.run(['setarch','x86_64','-R','true'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (a.out/'personality-probe.log').write_text(probe.stdout)
        if probe.returncode==0:command=['setarch','x86_64','-R',*command]
    attempts=[]
    for attempt in range(32 if a.kind=='thread' else 1):
        logpath=a.out/f'run-{attempt+1}.log'
        with logpath.open('w') as log:r=subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT)
        output=logpath.read_text();attempts.append(dict(attempt=attempt+1,exit_code=r.returncode,output=output))
        # Retry ONLY the known pre-main ASLR mapping startup failure; never a race.
        if r.returncode!=66 or not output.startswith('FATAL: ThreadSanitizer: unexpected memory mapping'):break
    (a.out/'run.log').write_text(output)
    result=dict(status='passed' if r.returncode==0 else 'failed',kind=a.kind,exit_code=r.returncode,flags=flags,command=command,output=output,attempts=attempts)
    (a.out/('SUCCESS.json' if r.returncode==0 else 'FAILED.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));r.check_returncode()
if __name__=='__main__':main()
