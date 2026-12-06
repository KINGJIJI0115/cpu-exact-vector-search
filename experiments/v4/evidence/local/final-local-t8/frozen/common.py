"""Shared data, independent query partitions and reproducible measurement helpers."""
import os,sys,json,hashlib,random,statistics,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
os.environ.update(OMP_WAIT_POLICY='PASSIVE',GOMP_SPINCOUNT='0',OMP_MAX_ACTIVE_LEVELS='1',OMP_NESTED='FALSE')
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
sys.path[:0]=[str(ROOT/'experiments/v3'),str(ROOT/'autotune_v2')]
import numpy as np
from calibrate import load_vectors
from calibrate_integrated import query_splits
from oracle_cache import exact_oracles
from parallel_index import SearchIndex

def dump(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def data_load(data,dataset):
    prefix='sift' if dataset=='sift1m' else 'glove'
    return load_vectors(Path(data)/dataset/(prefix+'_base.fvecs')),load_vectors(Path(data)/dataset/(prefix+'_query.fvecs'))
def verify(x,q,k,result,od,oi,custom=True):
    ds,ids=result
    assert ds.shape==ids.shape==(len(q),k) and np.all((ids>=0)&(ids<len(x)))
    assert all(len(set(row))==k for row in ids)
    truth=((x[ids].astype('float64')-q[:,None,:].astype('float64'))**2).sum(axis=2)
    np.testing.assert_allclose(ds,truth,rtol=1e-5,atol=1e-4)
    np.testing.assert_allclose(truth,od,rtol=0 if x.shape[1]==128 else 1e-5,atol=0 if x.shape[1]==128 else 1e-6)
    if custom and x.shape[1]==128:np.testing.assert_array_equal(ds,od);np.testing.assert_array_equal(ids,oi)
    return dict(correct=True,max_rank_gap=float(np.max(abs(truth-od))))
class FaissMethods:
    def __init__(self,x,threads):
        import faiss
        from threadpoolctl import threadpool_limits
        self.faiss=faiss;self.limit=threadpool_limits;self.threads=threads
        if not hasattr(type(self),'installed_default_threshold'):
            type(self).installed_default_threshold=int(faiss.cvar.distance_compute_blas_threshold)
        self.default_threshold=type(self).installed_default_threshold
        self.configure_runtime()
        self.flat=faiss.IndexFlatL2(x.shape[1]);self.flat.add(x);self.sq=None
        if x.shape[1]==128:
            self.sq=faiss.IndexScalarQuantizer(128,faiss.ScalarQuantizer.QT_8bit_direct,faiss.METRIC_L2);self.sq.train(x);self.sq.add(x)
    def names(self):return ['faiss_flat','faiss_direct','faiss_blas']+(['faiss_sq8'] if self.sq else [])
    def configure_runtime(self):
        # OpenMP OpenBLAS shares its team-size ICV with Faiss. Configure both
        # to T and prohibit nested active teams; do not reset BLAS to one.
        import ctypes
        from threadpoolctl import threadpool_info
        self.limit(limits=self.threads,user_api='blas')
        for pool in threadpool_info():
            if pool['user_api']=='openmp':
                lib=ctypes.CDLL(pool['filepath'])
                lib.omp_set_max_active_levels.argtypes=[ctypes.c_int]
                lib.omp_set_max_active_levels(1)
                lib.omp_set_dynamic.argtypes=[ctypes.c_int];lib.omp_set_dynamic(0)
        self.faiss.omp_set_num_threads(self.threads)
        assert self.faiss.omp_get_max_threads()==self.threads
    def prepare(self,name,nq):
        threshold={'faiss_flat':self.default_threshold,'faiss_direct':10**9,'faiss_blas':0,'faiss_sq8':self.default_threshold}[name]
        self.faiss.cvar.distance_compute_blas_threshold=threshold
        self.configure_runtime()
    def search(self,name,q,k):return (self.sq if name=='faiss_sq8' else self.flat).search(q,k)
    def pools(self):
        from threadpoolctl import threadpool_info
        return threadpool_info()

def time_calls(calls,repeats,prepare=None,seed=20261206):
    raw=[];rng=random.Random(seed)
    for repeat in range(repeats):
        names=list(calls);rng.shuffle(names)
        for name in names:
            if prepare:prepare(name)
            start=time.perf_counter();calls[name]();raw.append(dict(method=name,repeat=repeat,seconds=time.perf_counter()-start))
    med={name:statistics.median(v['seconds'] for v in raw if v['method']==name) for name in calls}
    return raw,med
