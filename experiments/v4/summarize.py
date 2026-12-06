"""Derive release tables from completed evidence; retain every losing case."""
import argparse,csv,json,math,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text())
def median(v):return statistics.median(v)
def geomean(v):return math.exp(statistics.mean(math.log(x) for x in v))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,default=HERE/'evidence');ap.add_argument('--out',type=Path,default=HERE/'summary');ap.add_argument('--hosts',default='local,server');a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    hosts=a.hosts.split(',');assert len(hosts)==len(set(hosts)) and set(hosts)<=set(['local','server']) and hosts
    search=[];groups=[];apps=[];cal=[];validation=[];bandwidth=[];decomposition=[];comparisons=[];dispersion=[];e0=[]
    for host in hosts:
        base=a.evidence/host
        initial=read(base/f'e0-{host}/SUCCESS.json')
        for dataset in ['sift1m','glove25']:
            row=next(r for r in initial['records'] if r['dataset']==dataset and r['method']=='v3')
            e0.append(dict(host=host,dataset=dataset,read_seconds=row['load_seconds'],build_seconds=row['build_seconds'],payload=row['payload']))
        for t in [1,4,8]:
            folder=base/f'final-{host}-t{t}';success=read(folder/'SUCCESS.json');manifest=read(folder/'manifest.json');rows=read(folder/'partial.json')
            assert success['status']=='passed' and len(rows)==success['correct_cases']==78
            assert len(set((r['dataset'],r['nq'],r['k'],r['batch']) for r in rows))==78 and all(r['correct'] for r in rows)
            assert sum(r['faster_or_equal'] for r in rows)==success['faster_or_equal']
            assert math.isclose(geomean([r['gain'] for r in rows]),success['gain_geomean'],rel_tol=1e-10)
            for row in rows:
                search.append(dict(host=host,**row))
                record=read(folder/f"{row['dataset']}-q{row['nq']}-k{row['k']}-b{row['batch']}.json")
                med={name:median([v['seconds'] for v in record['raw'] if v['method']==name]) for name in record['medians']}
                assert all(math.isclose(med[name],value,rel_tol=1e-12) for name,value in record['medians'].items())
                assert math.isclose(row['seconds'],med['v4'],rel_tol=1e-12)
                assert math.isclose(row['faiss_seconds'],min(value for name,value in med.items() if name.startswith('faiss')),rel_tol=1e-12)
                assert math.isclose(row['gain'],row['faiss_seconds']/row['seconds'],rel_tol=1e-12)
                assert row['faster_or_equal']==(row['seconds']<=row['faiss_seconds'])
                assert all(v['correct'] for v in record['checks'].values())
                own=[v['seconds'] for v in record['raw'] if v['method']=='v4'];ref=[v['seconds'] for v in record['raw'] if v['method']==row['best_faiss']]
                assert len(own)==len(ref)==7
                dispersion.append(dict(host=host,threads=t,dataset=row['dataset'],nq=row['nq'],k=row['k'],batch=row['batch'],own_min=min(own),own_max=max(own),faiss_min=min(ref),faiss_max=max(ref)))
            groups.append(dict(host=host,threads=t,**success,profile_sha256=manifest['profile_sha256'],source=f'{host}/{folder.name}/SUCCESS.json'))
            cfolder=base/f'cal-{host}-t{t}';c=read(cfolder/'SUCCESS.json');stage={}
            for r in c['records']:
                if r['status']!='calibrated':continue
                v=read(cfolder/(r['label']+'.json'))
                for key,seconds in v['stages'].items():stage[key]=stage.get(key,0)+seconds
            cal.append(dict(host=host,threads=t,elapsed_seconds=c['elapsed_seconds'],configs=len(c['records']),stages=stage,setup=c['setup']))
        for t in [1,4]:
            folder=base/f'app-{host}-t{t}';s=read(folder/'SUCCESS.json');assert s['status']=='passed' and len(s['rows'])==(96 if t==1 else 84)
            for row in s['rows']:
                assert row['correctness']['correct'] and [v['batches'] for v in row['milestones']]==[1,10,100]
                assert len(row['child']['search_times'])==100 and all(v>0 for v in row['child']['search_times'])
                assert all(a['parent_elapsed_seconds']<b['parent_elapsed_seconds'] for a,b in zip(row['milestones'],row['milestones'][1:]))
                apps.append(dict(host=host,**row))
        for name in ['test-index-final','test-selection-final','test-siftsmall','native-audit']:
            p=base/f'{name}-{host}.json'
            if p.exists():validation.append(dict(host=host,name=name,result=read(p)))
        for name in ['formal-final','asan-final','tsan-pinned']:
            result=read(base/f'{name}-{host}/SUCCESS.json');assert result['status']=='passed';validation.append(dict(host=host,name=name,result=result))
        b=read(base/('bandwidth-final-server' if host=='server' else 'bandwidth-local')/'SUCCESS.json');assert b['status']=='passed'
        for row in b['rows']:bandwidth.append(dict(host=host,**row))
        for t in [4,8]:
            for row in read(base/f'decompose-{host}-t{t}.json')['rows']:decomposition.append(dict(host=host,**row))
        comparison=read(base/f'calibration-comparison-{host}/SUCCESS.json');assert comparison['status']=='passed' and len(comparison['rows'])==6
        comparison['confirmation']=read(base/f'calibration-comparison-{host}/confirmation.json');assert comparison['confirmation']['status']=='passed'
        comparisons.append(dict(host=host,**comparison))
    assert len(search)==234*len(hosts)
    with (a.out/f'search_all_{len(search)}.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(search[0]));writer.writeheader();writer.writerows(search)
    configurations=[]
    for host in hosts:
        for dataset,nq,k in dict.fromkeys((r['dataset'],r['nq'],r['k']) for r in search):
            for t in [1,4,8]:
                part=[r for r in search if (r['host'],r['dataset'],r['nq'],r['k'],r['threads'])==(host,dataset,nq,k,t)]
                configurations.append(dict(host=host,dataset=dataset,nq=nq,k=k,threads=t,seconds=median([r['seconds'] for r in part]),queries_per_second=nq/median([r['seconds'] for r in part]),faiss_seconds=median([r['faiss_seconds'] for r in part]),
                                           gain_median=median([r['gain'] for r in part]),gain_min=min(r['gain'] for r in part),plans=[r['plan'] for r in part]))
    applications=[]
    for host,t,dataset,nq,k,state in dict.fromkeys((r['host'],r['threads'],r['dataset'],r['nq'],r['k'],r['state']) for r in apps):
        part=[r for r in apps if (r['host'],r['threads'],r['dataset'],r['nq'],r['k'],r['state'])==(host,t,dataset,nq,k,state)];assert len(part)==3
        applications.append(dict(host=host,threads=t,dataset=dataset,nq=nq,k=k,state=state,processes=3,
                                 totals={str(b):median([next(v['parent_elapsed_seconds'] for v in r['milestones'] if v['batches']==b) for r in part]) for b in [1,10,100]},
                                 totals_range={str(b):[min(next(v['parent_elapsed_seconds'] for v in r['milestones'] if v['batches']==b) for r in part),max(next(v['parent_elapsed_seconds'] for v in r['milestones'] if v['batches']==b) for r in part)] for b in [1,10,100]},
                                 steady_batch_seconds=median([median(r['child']['search_times'][10:]) for r in part]),
                                 parent_preparation_seconds=median([r['milestones'][0]['parent_elapsed_seconds']-r['child']['search_times'][0] for r in part]),
                                 stages={key:median([r['child']['stages'].get(key,0) for r in part]) for key in set().union(*(r['child']['stages'] for r in part))},
                                 preparation_seconds=median([r['child']['preparation_seconds'] for r in part]),
                                 steady_rss_kib=median([r['child']['steady_rss_kib'] for r in part]),peak_rss_kib=median([r['child']['peak_rss_kib'] for r in part])))
    for row in configurations:
        single=next(r for r in configurations if (r['host'],r['dataset'],r['nq'],r['k'],r['threads'])==(row['host'],row['dataset'],row['nq'],row['k'],1))
        row['speedup_from_t1']=single['seconds']/row['seconds'];row['parallel_efficiency']=row['speedup_from_t1']/row['threads']
    single_changes=[]
    for host in hosts:
        for dataset,nq,k in dict.fromkeys((r['dataset'],r['nq'],r['k']) for r in search):
            part=[r for r in search if (r['host'],r['threads'],r['dataset'],r['nq'],r['k'])==(host,1,dataset,nq,k)]
            gain=median([r['gain_vs_v3'] for r in part])
            if gain<1/1.03:single_changes.append(dict(host=host,dataset=dataset,nq=nq,k=k,gain_median=gain,slowdown_percent=(1/gain-1)*100))
    rechecks=[]
    for host in hosts:
        p=a.evidence/host/f'single-thread-recheck-{host}.json'
        if p.exists():
            r=read(p);assert r['status']=='passed';rechecks.append(dict(host=host,**r))
    result=dict(status='passed',hosts=hosts,groups=groups,search=search,configurations=configurations,application_processes=len(apps),applications=applications,calibration=cal,validation=validation,bandwidth=bandwidth,decomposition=decomposition,calibration_comparisons=comparisons,dispersion=dispersion,e0=e0,single_thread_regressions=single_changes,single_thread_rechecks=rechecks,
                losing_cases=[r for r in search if not r['faster_or_equal']],v3_same_round={host:dict(cases=78,gain_geomean=geomean([r['gain_vs_v3'] for r in search if r['host']==host and r['threads']==1]),gain_min=min(r['gain_vs_v3'] for r in search if r['host']==host and r['threads']==1)) for host in hosts})
    (a.out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='passed',search_cases=len(search),application_processes=len(apps),wins=sum(r['faster_or_equal'] for r in search)),ensure_ascii=False))
if __name__=='__main__':main()
