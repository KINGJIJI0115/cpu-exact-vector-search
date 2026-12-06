"""Explicit v3 preparation: build, calibrate requested grid, atomically save choices."""
import argparse
import fcntl
import hashlib
import json
import math
import os
import random
import sys
import time
import types
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'autotune_v2'))
import numpy as np
import calibrate as v2
from adaptive import candidates, digest, host_facts
from candidate_registry import mode_block
from oracle_cache import exact_oracles
from calibration_costs import Meter
from halving_policy import Screening
from integrated_build import ensure_build, sha
from integrated import SearchIndex, CalibrationView, PROTOCOL, runtime_identity, read_selection, save_selection


def query_splits():
    scope = json.loads((ROOT / 'autotune_v2/goal_scope.json').read_text())
    train = set(random.Random(scope['baseline_seed']).sample(range(128, 10000), 256))
    test = set(random.Random(scope['confirmation_seed']).sample([i for i in range(128, 10000) if i not in train], 768))
    forbidden = train | test | {4324, 779, 4529, 5547, 8423}
    ids = random.Random(PROTOCOL['split_seed']).sample([i for i in range(128, 10000) if i not in forbidden], 1024)
    return {'train': [ids[:256], ids[256:512]], 'validation': [ids[512:768], ids[768:]]}


def run(args):
    cpu = args.cpu if args.cpu is not None else min(os.sched_getaffinity(0))
    if cpu not in os.sched_getaffinity(0):
        raise ValueError('CPU outside allowed affinity')
    os.sched_setaffinity(0, {cpu})
    host_facts()
    args.out.mkdir(parents=True, exist_ok=False)
    args.profile.parent.mkdir(parents=True, exist_ok=True)
    scope = json.loads((ROOT / 'autotune_v2/goal_scope.json').read_text())
    configs = scope['configs']
    if args.configs:
        configs = [[d, int(q), int(k)] for d, q, k in (c.split(':') for c in args.configs.split(','))]
    if not configs or len(set(map(tuple, configs))) != len(configs) or any(c not in scope['configs'] for c in configs):
        raise ValueError('Configurations must be unique members of the course grid')
    meter = Meter()
    start = time.perf_counter()
    report, oracle_calls = [], []
    build_record = None
    status = 'failed'
    original_verify = v2.verify
    v2.verify = meter.wrap('oracle_validation', original_verify)

    def oracle(x, q, k, ground_truth, ignored_root):
        with meter.phase('oracle_validation'):
            answer = exact_oracles(x, q, k, ground_truth, args.oracle_cache)
            oracle_calls.append(answer[2])
            return answer

    def measured(index, q, k, methods, repeats, seed, answer):
        phase = 'independent_validation' if 'selected' in methods else 'candidate_training'
        with meter.phase(phase):
            return v2.time_methods(index, q, k, methods, repeats, seed, answer)

    context = types.SimpleNamespace(np=np, ROOT=args.out, candidates=candidates,
                                    exact_oracles=oracle, time_methods=measured)
    screening = Screening(context)
    with args.profile.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            with meter.phase('compilation'):
                build_record = ensure_build(force=args.rebuild)
            facts = runtime_identity(args.layout, args.strategy)
            cached, reason = read_selection(args.profile, facts)
            if args.force:
                cached, reason = None, 'explicit recalibration'
            profile = cached or dict(schema=2, identity=facts, entries={}, complete=True)
            splits = query_splits()
            policy = dict(layout=args.layout, strategy=args.strategy, configs=configs,
                          splits=splits, protocol=PROTOCOL, identity=facts,
                          prior_profile_status=reason, oracle_cache=str(args.oracle_cache.resolve()))
            (args.out / 'policy.json').write_text(json.dumps(policy, indent=2) + '\n')
            for dataset in dict.fromkeys(c[0] for c in configs):
                prefix = 'sift' if dataset == 'sift1m' else 'glove'
                with meter.phase('index_and_data_load'):
                    x = v2.load_vectors(args.data / dataset / f'{prefix}_base.fvecs')
                    queries = v2.load_vectors(args.data / dataset / f'{prefix}_query.fvecs')
                    query_hash = hashlib.sha256(memoryview(queries).cast('B')).hexdigest()
                    construction = time.perf_counter()
                    index = SearchIndex(x, layout=args.layout, strategy=args.strategy)
                    build_seconds = time.perf_counter() - construction
                    reference = x if index.actual_layout == 'compact' else index._backend.x
                    reference.flags.writeable = False
                    view = CalibrationView(index, reference)
                    context.candidates = lambda kind, d, nq: index.candidate_modes(nq, kind)
                    del x, reference
                try:
                    for _, nq, k in [c for c in configs if c[0] == dataset]:
                        kind = index.prepare(queries[:nq], k)[1]
                        key, label = index.key(nq, k, kind), f'{dataset}_q{nq}_k{k}'
                        old = profile['entries'].get(key)
                        if old and old.get('query_file_sha256') == query_hash:
                            if args.strategy == 'halving' and old.get('training_medians'):
                                screening.remember(view, kind, nq, label, old['trained_modes'],
                                                   [{'medians': med} for med in old['training_medians']])
                            report.append(dict(label=label, status='reused', mode=old['mode'], actual_layout=index.actual_layout))
                            print('REUSE', label, flush=True)
                            continue
                        modes = (screening.screen(view, queries, nq, k, kind, splits, args.out, label)
                                 if args.strategy == 'halving' else index.candidate_modes(nq, kind))
                        records = []
                        print('CALIBRATE', label, modes, flush=True)
                        for b, indices in enumerate(splits['train']):
                            q = np.ascontiguousarray(queries[indices[:nq]])
                            od, oi, meta = oracle(view.x, q, k, None, None)
                            row = measured(view, q, k, {m: lambda m=m: index.forced(q, k, m) for m in modes},
                                           PROTOCOL['repeats'], PROTOCOL['train_seed'] + b, (od, oi))
                            row.update(query_indices=indices[:nq], oracle=meta)
                            records.append(row)
                        if args.strategy == 'halving':
                            screening.remember(view, kind, nq, label, modes, records)
                        eligible = [m for m in modes if m != 7 and all(r['medians']['7'] / r['medians'][str(m)] >= PROTOCOL['threshold'] for r in records)]
                        chosen = min(eligible, key=lambda m: sum(math.log(r['medians'][str(m)]) for r in records)) if eligible else 7
                        entry = dict(layout=index.actual_layout, database_hash=index.database_hash,
                                     n=index.n, d=index.d, nq=nq, k=k, kind=kind, mode=chosen,
                                     block=mode_block(chosen), validated=False, label=label,
                                     query_file_sha256=query_hash, trained_modes=modes,
                                     training_medians=[r['medians'] for r in records])
                        # Freeze before inspecting validation; no validation-based retuning.
                        (args.out / (label + '_training.json')).write_text(json.dumps(dict(selected=entry, batches=records), indent=2))
                        index.entries = {key: entry}
                        validations = []
                        for b, indices in enumerate(splits['validation']):
                            q = np.ascontiguousarray(queries[indices[:nq]])
                            od, oi, meta = oracle(view.x, q, k, None, None)
                            row = measured(view, q, k, {'selected': lambda: index.search(q, k), 'original': lambda: index.forced(q, k, 7)},
                                           PROTOCOL['repeats'], PROTOCOL['validation_seed'] + b, (od, oi))
                            row.update(query_indices=indices[:nq], oracle=meta,
                                       gain=row['medians']['original'] / row['medians']['selected'])
                            validations.append(row)
                        entry.update(validated=True, validation_gains=[r['gain'] for r in validations],
                                     evidence=str(args.out.resolve() / (label + '_validation.json')))
                        (args.out / (label + '_validation.json')).write_text(json.dumps(validations, indent=2))
                        profile['entries'][key] = entry
                        report.append(dict(label=label, status='calibrated', mode=chosen,
                                           actual_layout=index.actual_layout, payload_bytes=index.payload_bytes,
                                           owned_float_bytes=index.owned_float_bytes,
                                           calibration_reference_bytes=view.x.nbytes,
                                           index_build_seconds=build_seconds))
                        print('SELECTED', label, chosen, flush=True)
                finally:
                    index.close()
                    del view, index, queries
            profile['complete'] = True
            profile['coverage'] = sorted(e['label'] for e in profile['entries'].values())
            save_selection(args.profile, profile)
            status = 'passed'
        finally:
            v2.verify = original_verify
            seconds = time.perf_counter() - start
            final = dict(status=status, layout=args.layout, strategy=args.strategy,
                         configs=configs, full_scope=configs == scope['configs'],
                         elapsed_seconds=seconds, exclusive_seconds=meter.totals,
                         other_seconds=seconds - sum(meter.totals.values()),
                         build=build_record, newly_calibrated=sum(r['status'] == 'calibrated' for r in report),
                         reused=sum(r['status'] == 'reused' for r in report), results=report,
                         oracle_calls=oracle_calls, source_sha256=sha(__file__),
                         screening_counts={name: sum(r['strategy'] == name for r in screening.records) for name in ['direct_fine', 'coarse', 'cross_k']},
                         scope='Common v3 driver; legacy/compact layout crossed with full/halving strategy. Reference float data retained only during calibration. Timings exclude interpreter/import startup; caller may record process wall time separately.')
            (args.out / ('SUCCESS.json' if status == 'passed' else 'FAILED.json')).write_text(json.dumps(final, indent=2) + '\n')
    print(json.dumps({k: final[k] for k in ['status', 'elapsed_seconds', 'newly_calibrated', 'reused']}), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--profile', type=Path, required=True)
    ap.add_argument('--oracle-cache', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--layout', choices=['legacy', 'compact'], default='compact')
    ap.add_argument('--strategy', choices=['full', 'halving'], default='halving')
    ap.add_argument('--configs', help='dataset:q:k,...; default all 26 course configurations')
    ap.add_argument('--cpu', type=int)
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--rebuild', action='store_true')
    run(ap.parse_args())


if __name__ == '__main__':
    main()
