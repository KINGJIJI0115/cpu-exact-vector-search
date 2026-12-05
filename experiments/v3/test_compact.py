"""Native compact regression: exhaustive oracle, tails, ties, cache and ABI guard."""
import argparse,json,os,sys,tempfile
from pathlib import Path
import numpy as np
from compact import CompactIndex,candidates,digest,mode_block

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cpu',type=int,default=0);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();os.sched_setaffinity(0,{a.cpu})
    rng=np.random.default_rng(20261205);count=0;rejections=0;cache_tests=0
    def rejected(call):
        nonlocal rejections
        try:call()
        except (ValueError,RuntimeError):rejections+=1
        else:raise AssertionError('Invalid input accepted')
    for n in [1,7,17,129]:
      x=rng.integers(0,256,(n,128),dtype=np.uint8);x[0]=0
      if n>1:x[1]=255
      if n>2:x[2]=x[0]
      for dtype in [np.uint8,np.float32]:
        with CompactIndex(x.astype(dtype)) as index:
          assert index.payload_bytes==((n+7)//8*8)*(128+4)
          assert not hasattr(index,'x')
          for nq in [1,2,4,8,9]:
            q=rng.integers(0,256,(nq,128),dtype=np.uint8);q[0]=x[0]
            distances=((x[None,:,:].astype('int64')-q[:,None,:].astype('int64'))**2).sum(axis=2)
            order=np.argsort(distances,axis=1,kind='stable')
            for k in sorted({1,min(n,10),n}):
              for mode in candidates('byte',128,nq):
                ds,ids=index.forced(q,k,mode)
                np.testing.assert_array_equal(ids,order[:,:k]);np.testing.assert_array_equal(ds,np.take_along_axis(distances,ids,axis=1));count+=1
          q=np.zeros((8,128),np.float32)
          for value in [np.nan,np.inf,-1,256,.25]:
            bad=q.copy();bad[0,0]=value;rejected(lambda:index.search(bad,1))
            ds=np.empty((8,1),np.float32);ids=np.empty((8,1),np.int32)
            assert index.lib.compact_search(index.handle,bad,8,1,7,256,ds,ids)==3;rejections+=1
          for badk in [0,n+1,1.5]:rejected(lambda:index.search(q,badk))
          rejected(lambda:index.forced(q,1,120));rejected(lambda:index.search(q[:,:127],1))
          with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'profile.json';index.load_profile(p);index.search(q,1);assert index.last_mode==7;cache_tests+=1
            p.write_text('{broken');index.load_profile(p);index.search(q,1);assert index.last_mode==7;cache_tests+=1
            key=index.key(8,1);payload={'identity':index.identity,'entries':{key:{'mode':200,'block':128,'nq':8}}}
            p.write_text(json.dumps({'payload':payload,'sha256':digest(payload)}));index.load_profile(p);index.search(q,1);assert index.last_mode==200;cache_tests+=1
            payload['entries'][key]['mode']=120
            p.write_text(json.dumps({'payload':payload,'sha256':digest(payload)}));index.load_profile(p);index.search(q,1);assert index.last_mode==7;cache_tests+=1
            payload['entries']=[]
            p.write_text(json.dumps({'payload':payload,'sha256':digest(payload)}));index.load_profile(p);index.search(q,1);assert index.last_mode==7;cache_tests+=1
            payload['entries']={};p.write_text(json.dumps({'payload':payload,'sha256':'bad'}));index.load_profile(p);index.search(q,1);assert index.last_mode==7;cache_tests+=1
            for badentry in [None,[],{'mode':7.0,'block':256,'nq':8},{'mode':7,'block':256.0,'nq':8},{'mode':7,'block':256,'nq':0},{'mode':7,'block':256,'nq':True}]:
                payload['entries']={key:badentry}
                p.write_text(json.dumps({'payload':payload,'sha256':digest(payload)}));index.load_profile(p);index.search(q,1);assert index.last_mode==7;cache_tests+=1
          ds=np.empty((8,1),np.float32);ids=np.empty((8,1),np.int32)
          assert index.lib.compact_search(index.handle,q,8,1,120,256,ds,ids)==4;rejections+=1
          index.close();rejected(lambda:index.search(q,1))
    for value in [np.nan,np.inf,-1,256,.25]:
        bad=np.zeros((3,128),np.float32);bad[0,0]=value;rejected(lambda:CompactIndex(bad))
    rejected(lambda:CompactIndex(np.zeros((3,127),np.uint8)));rejected(lambda:CompactIndex(np.zeros((0,128),np.uint8)))
    # Both construction entries share canonical identity and exact answers.
    with CompactIndex(x) as u,CompactIndex(x.astype(np.float32)) as f:assert u.database_hash==f.database_hash
    record={'status':'passed','oracle_search_cases':count,'rejected_input_and_native_guard_cases':rejections,'cache_cases':cache_tests,'payload_no_float_copy':True,'scope':'D128 exact integer search including padded tails, ties, extremes, uint8/float32 construction, all eligible modes, cache rejection and native safety guards'}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(record,indent=2));print(json.dumps(record))
if __name__=='__main__':main()
