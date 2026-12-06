"""Build a complete v4 ZIP from a verified v3 full package and tracked v4 sources."""
import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-zip', type=Path, required=True)
    parser.add_argument('--stage', type=Path, required=True, help='Fresh staging directory')
    parser.add_argument('--output', type=Path, required=True, help='New ZIP filename')
    parser.add_argument('--source-record', type=Path, help='Optional Git file/commit record exported by the host for a Windows worktree packaged under WSL')
    args = parser.parse_args()
    stage = args.stage.resolve()
    if stage.exists() or args.output.exists():
        raise SystemExit('Use a fresh staging directory and output ZIP')
    stage.mkdir(parents=True)
    with zipfile.ZipFile(args.base_zip) as z:
        names = z.namelist()
        assert len(names) == len(set(names)), 'Duplicate ZIP paths'
        old = json.loads(z.read('MANIFEST.json'))['files']
        for info in z.infolist():
            if info.is_dir():
                continue
            dest = (stage / info.filename).resolve()
            assert dest.is_relative_to(stage), info.filename
            assert not info.filename.startswith(('/', '\\')) and '\\' not in info.filename
            payload = z.read(info)
            if info.filename != 'MANIFEST.json':
                assert hashlib.sha256(payload).hexdigest() == old[info.filename], info.filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(payload)
    source_record = json.loads(args.source_record.read_text(encoding='utf-8-sig')) if args.source_record else None
    tracked = source_record['files'] if source_record else subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '-z']).decode().split('\0')
    source_manifest = json.loads((ROOT / 'MANIFEST.json').read_text(encoding='utf-8'))['files']
    assert set(source_manifest) == {name for name in tracked if name and name != 'MANIFEST.json'}
    for name in tracked:
        if not name or name == 'MANIFEST.json':
            continue
        assert digest(ROOT / name) == source_manifest[name], name
        dest = stage / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, dest)
    inputs = json.loads((stage / 'DATA_MANIFEST.json').read_text())['files']
    for name, value in inputs.items():
        assert (stage / name).stat().st_size == value['bytes'] and digest(stage / name) == value['sha256'], name
    build = dict(version='v4.0-course', base_zip_sha256=digest(args.base_zip),
                 source_commit=source_record['commit'] if source_record else subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
                 source_manifest_sha256=digest(ROOT / 'MANIFEST.json'), tracked_source_files=len(source_manifest),
                 workload_files=len(inputs), default_entry='reproduce.sh -> reproduce_v4.sh -> reproduce_v4.py',
                 scope='All verified prior full-package contents retained and overlaid with tracked v4 sources. Historical v3 reader documents and entry are preserved. No new measurements are generated during packaging.')
    (stage / 'PACKAGE_BUILD.json').write_text(json.dumps(build, indent=2) + '\n')
    manifest = {'schema': 1, 'description': 'v4 complete course package, all workloads and historical evidence included',
                'files': {str(p.relative_to(stage)).replace('\\', '/'): digest(p) for p in sorted(stage.rglob('*')) if p.is_file() and p != stage / 'MANIFEST.json'}}
    (stage / 'MANIFEST.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():
                z.write(p, str(p.relative_to(stage)).replace('\\', '/'))
    print(json.dumps(dict(status='built', manifest_files=len(manifest['files']), zip_bytes=args.output.stat().st_size,
                         zip_sha256=digest(args.output), **build), ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
