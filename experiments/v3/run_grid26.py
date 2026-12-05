"""Complete integrated grid and frozen v2 comparison; never alter old profiles."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser()
    for name in ['data', 'cache', 'original', 'out']:
        ap.add_argument('--' + name, type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    profile = a.out / 'full26-profile.json'
    prepare = ['--data', str(a.data), '--profile', str(profile), '--oracle-cache', str(a.cache),
               '--cpu', str(a.cpu)]
    jobs = [('full26', 'calibrate_integrated.py', prepare),
            ('full26-reuse', 'calibrate_integrated.py', prepare),
            ('combined26', 'compare_combined26.py', ['--data', str(a.data), '--original', str(a.original),
             '--combined', str(profile), '--cache', str(a.cache), '--cpu', str(a.cpu)])]
    steps = []
    for label, script, args in jobs:
        cmd = [sys.executable, str(ROOT / 'experiments/v3' / script), *args, '--out', str(a.out / label)]
        start = time.perf_counter()
        with (a.out / (label + '.log')).open('w') as log:
            done = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
        steps.append(dict(label=label, command=cmd, seconds=time.perf_counter() - start, returncode=done.returncode))
        (a.out / 'steps.json').write_text(json.dumps(steps, indent=2) + '\n')
        print(label, steps[-1], flush=True)
        done.check_returncode()
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', steps=steps), indent=2) + '\n')


if __name__ == '__main__':
    main()
