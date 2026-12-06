"""Regression checks for workload imports: local pinning, completeness, and preservation."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    results = []
    for case in ['valid_dict', 'mismatched_local_pin', 'missing_file', 'existing_conflict']:
        with tempfile.TemporaryDirectory(prefix='v3-import-test-') as temp:
            root = Path(temp); (root / 'tools').mkdir()
            shutil.copy2(ROOT / 'tools/import_release_data.py', root / 'tools/import_release_data.py')
            name = 'baseline/data/example.bin'; payload = b'known workload'; digest = hashlib.sha256(payload).hexdigest()
            files = {name: dict(bytes=len(payload), sha256=digest)}
            if case == 'mismatched_local_pin':
                files[name]['sha256'] = '0' * 64
            if case == 'missing_file':
                files['baseline/data/missing.bin'] = dict(bytes=1, sha256='1' * 64)
            (root / 'DATA_MANIFEST.json').write_text(json.dumps(dict(files=files)))
            archive = root / 'release.zip'
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr(name, payload)
                z.writestr('MANIFEST.json', json.dumps(dict(files={name: digest})))
            target = root / name
            if case == 'existing_conflict':
                target.parent.mkdir(parents=True); target.write_bytes(b'preserve this local data')
            run = subprocess.run([sys.executable, str(root / 'tools/import_release_data.py'), str(archive)], capture_output=True, text=True)
            if case == 'valid_dict':
                assert run.returncode == 0 and target.read_bytes() == payload
            elif case == 'existing_conflict':
                assert run.returncode != 0 and target.read_bytes() == b'preserve this local data'
            else:
                assert run.returncode != 0 and not target.exists()
            results.append(dict(case=case, passed=True, exit_code=run.returncode))
    print(json.dumps(dict(status='passed', cases=results), indent=2))


if __name__ == '__main__':
    main()
