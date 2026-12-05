"""Real workload check: cache reuse, incremental configs and changed query input."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--cpu', type=int, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    profile = a.out / 'profile.json'
    records = []

    def invoke(label, configs, expected_new, expected_reuse, data=None):
        folder = a.out / label
        command = [sys.executable, str(HERE / 'calibrate_integrated.py'), '--data', str(data or a.data),
                   '--oracle-cache', str(a.cache), '--profile', str(profile), '--out', str(folder),
                   '--configs', configs, '--cpu', str(a.cpu)]
        with (a.out / (label + '.log')).open('w') as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        result = json.loads((folder / 'SUCCESS.json').read_text())
        assert (result['newly_calibrated'], result['reused']) == (expected_new, expected_reuse)
        records.append(dict(label=label, newly_calibrated=expected_new, reused=expected_reuse))
        print(label, records[-1], flush=True)

    invoke('initial', 'glove25:8:10', 1, 0)
    invoke('reuse', 'glove25:8:10', 0, 1)
    original = json.loads(profile.read_text())['payload']['entries']
    invoke('extend', 'glove25:8:10,glove25:8:100', 1, 1)
    extended = json.loads(profile.read_text())['payload']['entries']
    assert all(extended[key] == row for key, row in original.items()) and len(extended) == 2
    # Only an isolated query-file copy changes; the large source database is read-only.
    alternate = a.out / 'changed-input/glove25'
    alternate.mkdir(parents=True)
    (alternate / 'glove_base.fvecs').symlink_to((a.data / 'glove25/glove_base.fvecs').resolve())
    shutil.copyfile(a.data / 'glove25/glove_query.fvecs', alternate / 'glove_query.fvecs')
    with (alternate / 'glove_query.fvecs').open('r+b') as stream:
        import struct
        stream.seek(4)
        value = struct.unpack('<f', stream.read(4))[0]
        stream.seek(4)
        stream.write(struct.pack('<f', value + 0.25))
    invoke('query-change', 'glove25:8:10,glove25:8:100', 2, 0, alternate.parent)
    profile.write_text('{broken')
    invoke('corrupt-recovery', 'glove25:8:10', 1, 0)
    (a.out / 'SUCCESS.json').write_text(json.dumps(dict(status='passed', checks=records,
        scope='Actual calibration process and filesystem cache lifecycle; changed query row excluded from training, so invalidation follows the complete query-file hash.'), indent=2))


if __name__ == '__main__':
    main()
