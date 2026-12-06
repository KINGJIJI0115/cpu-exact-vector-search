"""Verify every paired recovery measurement against the original frozen plan."""
import math
import statistics as stats
from pathlib import Path
from summarize_round6_e2e import HERE, read, sha, check_worker, summarize


def summarize_crossover(root, prior):
    root, prior = Path(root), Path(prior)
    plan, final, steps = [read(root / p) for p in ['plan.json','SUCCESS.json','steps.json']]
    original = read(prior/'plan.json')
    assert plan['prior_plan_sha256'] == sha(prior/'plan.json')
    assert plan['summary_sha256'] == sha(root/'prior-summary.json')
    assert read(root/'prior-summary.json') == summarize(prior)
    assert plan['budget'] == original['crossover_budget'] and plan['build'] == original['build']
    for p, v in plan['source_sha256'].items():
        if p in original['source_sha256']:
            assert v == original['source_sha256'][p]
        else:
            assert sha(root/'frozen'/p) == sha(HERE/p) == v
    assert final['status'] == 'passed'
    assert final['workers'] == len(steps) == 6 * sum(not c['skipped_reason'] for c in plan['cases'])
    assert len({(s['label'],s['name']) for s in steps}) == len(steps)
    rows=[]
    for case in plan['cases']:
        label=case['label'];n=case['estimated_recovery_batches'];budget=plan['budget']
        if case['skipped_reason']:
            assert n is None or case['extra_ready_seconds'] <= 0 or max(3,math.ceil(n*1.25)) > 5000 or max(3,math.ceil(n*1.25))*case['reference_steady_seconds'] > 120
            assert not any(s['label']==label for s in steps)
            rows.append(dict(case,points=None));continue
        assert case['checkpoints'] == sorted(set([1,max(2,math.floor(n*.75)),max(3,math.ceil(n*1.25))]))
        assert case['checkpoints'][-1] <= budget['max_requests']
        assert case['checkpoints'][-1]*case['reference_steady_seconds'] <= budget['max_reference_search_seconds']
        subset=[s for s in steps if s['label']==label];assert len(subset)==6
        results={m:[] for m in ['D',case['reference']]}
        for s in subset:
            r=check_worker(root,s,plan,case['checkpoints'],root/label/(s['name']+'-profile.json'))
            assert r['query_indices'] == read(prior/label/'queries.json')
            assert r['answers_sha256'] == sha(prior/label/'answers.npz') == sha(root/label/'answers.npz')
            results[s['method']].append((s['repeat'],r))
        for v in results.values():assert sorted(i for i,r in v)==[0,1,2]
        points=[]
        for count in case['checkpoints']:
            samples={m:[next(c['total_seconds'] for c in r['checkpoints'] if c['requests']==count) for _,r in sorted(v)] for m,v in results.items()}
            times={m:stats.median(v) for m,v in samples.items()}
            points.append(dict(requests=count,seconds=times,samples=samples,gain=times[case['reference']]/times['D'],
                paired_gains=[f/d for f,d in zip(samples[case['reference']],samples['D'])]))
        rows.append(dict(case,points=points,modes=[r['mode'] for _,r in sorted(results['D'])]))
    return dict(status='passed',workers=len(steps),cases=rows)
