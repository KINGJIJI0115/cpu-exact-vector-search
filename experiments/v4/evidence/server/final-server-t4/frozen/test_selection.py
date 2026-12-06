"""Cache invalidation, atomic updates and calibrated same-process serving."""
import argparse,copy,tempfile
from common import *
from calibrate_v4 import calibrate_one
import selection
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();allowed=sorted(os.sched_getaffinity(0));cpus=allowed[:min(4,len(allowed))]
    rng=np.random.default_rng(61206);x=rng.integers(0,40,(73,128),dtype=np.uint8);queries=rng.integers(0,40,(10000,128),dtype=np.uint8).astype('float32');checks=[]
    with tempfile.TemporaryDirectory(prefix='v4-choice-') as temporary,SearchIndex(x) as index:
        root=Path(temporary);index.configure([cpus[0]]);profile=root/'profile.json';facts=selection.identity(index.cpus)
        e,record=calibrate_one(index,x.astype('float32'),queries,8,5,root/'cache',.05)
        assert e['validated'] and index.selection[(8,5)]==tuple(e['plan']);checks.append('same index calibrated and served')
        payload=dict(schema=1,complete=True,identity=facts,entries={selection.key(index,8,5):e});selection.save(profile,payload)
        assert index.load_profile(profile)=='matched' and len(index.selection)==1;checks.append('profile reused')
        saved=profile.read_bytes();bad=copy.deepcopy(payload);bad['entries'][next(iter(bad['entries']))]['validated']=False
        try:selection.save(profile,bad)
        except ValueError:pass
        else:raise AssertionError('unvalidated cache accepted')
        assert profile.read_bytes()==saved;checks.append('failed update preserves prior')
        for field,value in [('cpu',{}),('sources',{}),('cpus',[999]),('protocol',{})]:
            changed=copy.deepcopy(facts);changed[field]=value
            assert selection.read(profile,changed)[0] is None;checks.append('invalidate '+field)
        changed=json.loads(profile.read_text());changed['payload']['entries'][next(iter(payload['entries']))]['plan']=[999,1,1]
        changed['sha256']=selection.digest(changed['payload']);dump(profile,changed)
        assert index.load_profile(profile)=='inapplicable entries' and not index.selection;checks.append('reject unsupported kernel')
        profile.write_bytes(saved);assert index.load_profile(profile,'0'*64)=='matched' and not index.selection;checks.append('query identity prevents reuse')
        corrupt=json.loads(profile.read_text());corrupt['sha256']='0'*64;dump(profile,corrupt)
        assert index.load_profile(profile)=='checksum mismatch' and not index.selection;checks.append('reject corrupt cache')
        profile.write_bytes(saved)
        if len(cpus)>1:
            index.configure(cpus);assert index.load_profile(profile)!='matched';checks.append('thread change invalidates profile')
            e2,r2=calibrate_one(index,x.astype('float32'),queries,8,5,root/'cache',.05,[e]);assert r2['validation'];checks.append('multi-thread recalibration and validation')
        q=np.ascontiguousarray(queries[100:108]);ds,ids=index.search(q,5);truth=((x[None,:,:].astype('float64')-q[:,None,:])**2).sum(2)
        wanted=np.argsort(truth,axis=1,kind='stable')[:,:5];np.testing.assert_array_equal(ids,wanted);checks.append('public calibrated search equals exhaustive reference')
        dump(a.out,dict(status='passed',checks=checks,calibration=record,cpus=cpus))
        print(json.dumps(dict(status='passed',checks=len(checks))))
if __name__=='__main__':main()
