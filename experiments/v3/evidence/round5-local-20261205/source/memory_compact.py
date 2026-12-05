"""Fresh-process SIFT1M construction and memory comparison, including uint8 input."""
import argparse,gc,json,os,random,resource,subprocess,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
import numpy as np

def rss():
    for line in Path('/proc/self/status').read_text().splitlines():
        if line.startswith('VmRSS:'):return int(line.split()[1])*1024

def fvecs(path):
    mapped=np.memmap(path,dtype='<i4',mode='r');d=int(mapped[0]);rows=mapped.reshape(-1,d+1)
    assert np.all(rows[:,0]==d)
    return np.ascontiguousarray(rows[:,1:].view('<f4'))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--child',choices=['v2','compact_f32','compact_u8','faiss_flat','faiss_sq8']);a=ap.parse_args()
    os.sched_setaffinity(0,{a.cpu});os.nice(15)
    if not a.child:
        a.out.mkdir(parents=True,exist_ok=False)
        # Explicitly account for preparing the optional uint8 on-disk input.
        start=time.perf_counter();m=np.memmap(a.data/'sift1m/sift_base.fvecs',dtype='<i4',mode='r').reshape(-1,129)
        u=np.lib.format.open_memmap(a.out/'sift_base_uint8.npy',mode='w+',dtype=np.uint8,shape=(len(m),128))
        for i in range(0,len(m),8192):
            part=m[i:i+8192,1:].view('<f4');assert np.all((part>=0)&(part<=255)&(part==np.floor(part)));u[i:i+8192]=part
        u.flush();del u,m
        prep=time.perf_counter()-start;rows=[];rng=random.Random(2026120504)
        for rep in range(3):
            methods=['v2','compact_f32','compact_u8','faiss_flat','faiss_sq8'];rng.shuffle(methods)
            for method in methods:
                raw=subprocess.check_output([sys.executable,__file__,*sys.argv[1:],'--child',method],text=True)
                row=json.loads(raw);row['repeat']=rep;rows.append(row);print(method,row['build_seconds'],row['steady_rss_bytes'],flush=True)
                (a.out/'raw.json').write_text(json.dumps(rows,indent=2))
        import statistics
        summary={method:{key:statistics.median(r[key] for r in rows if r['method']==method) for key in ['build_seconds','payload_bytes','build_peak_sampled_rss_bytes','steady_rss_bytes','process_peak_rss_bytes_including_load']} for method in methods}
        (a.out/'summary.json').write_text(json.dumps(summary,indent=2));(a.out/'SUCCESS.json').write_text(json.dumps({'status':'passed','runs':len(rows),'uint8_file_preparation_seconds':prep,'scope':'Independent child per build; construction RSS sampled every 2ms, process high-water separately includes input loading; steady RSS after caller input release; full SIFT1M top10 ground-truth distance checks.'},indent=2));return
    import faiss
    from threadpoolctl import threadpool_limits
    sys.path.insert(0,str(ROOT/'autotune_v2'));from adaptive import AdaptiveIndex
    from compact import CompactIndex
    faiss.omp_set_num_threads(1)
    x=np.load(a.out/'sift_base_uint8.npy') if a.child=='compact_u8' else fvecs(a.data/'sift1m/sift_base.fvecs')
    n,d=x.shape;before=rss();samples=[before];stop=threading.Event()
    def sample():
        while not stop.wait(.002):samples.append(rss())
    sampler=threading.Thread(target=sample);sampler.start()
    with threadpool_limits(limits=1):
        start=time.perf_counter()
        if a.child=='v2':index=AdaptiveIndex(x)
        elif a.child.startswith('compact'):index=CompactIndex(x)
        elif a.child=='faiss_flat':index=faiss.IndexFlatL2(d);index.add(x)
        else:index=faiss.IndexScalarQuantizer(d,faiss.ScalarQuantizer.QT_8bit_direct,faiss.METRIC_L2);index.train(x);index.add(x)
        build=time.perf_counter()-start
    samples.append(rss());stop.set();sampler.join()
    process_peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
    if a.child=='v2':
        import ctypes as ct
        for name in ['packed_storage_bytes','v2_norm_storage']:
            fn=getattr(index.lib,name);fn.argtypes=[ct.c_void_p];fn.restype=ct.c_size_t
        payload=int(index.lib.packed_storage_bytes(index.handle)+index.lib.v2_norm_storage(index.handle));owned_input=index.x.nbytes
    elif a.child.startswith('compact'):payload=index.payload_bytes;owned_input=0
    else:payload=int(index.ntotal*index.code_size);owned_input=0
    del x;gc.collect();steady=rss()
    q=fvecs(a.data/'sift1m/sift_query.fvecs')[:8].copy();ds,ids=index.search(q,10)
    xb=np.memmap(a.data/'sift1m/sift_base.fvecs',dtype='<i4',mode='r').reshape(n,129)[:,1:].view('<f4')
    g=np.fromfile(a.data/'sift1m/sift_groundtruth.ivecs',dtype='<i4');g=g.reshape(-1,int(g[0])+1)[:8,1:11]
    actual=((xb[ids].astype('float64')-q[:,None,:])**2).sum(axis=2);truth=((xb[g].astype('float64')-q[:,None,:])**2).sum(axis=2)
    np.testing.assert_array_equal(ds,actual);np.testing.assert_array_equal(actual,np.sort(truth,axis=1))
    print(json.dumps({'method':a.child,'build_seconds':build,'input_rss_bytes':before,'payload_bytes':payload,'python_owned_input_bytes':int(owned_input),'build_peak_sampled_rss_bytes':max(samples),'steady_rss_bytes':steady,'process_peak_rss_bytes_including_load':process_peak,'correct':True}))
    if hasattr(index,'close'):index.close()

if __name__=='__main__':main()
