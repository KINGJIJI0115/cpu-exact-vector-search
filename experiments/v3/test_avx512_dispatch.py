"""Actual public dispatch, saved choices, unavailable-CPU and layout checks."""
import argparse
import copy
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
from integrated import SearchIndex, save_selection, digest, mode_block
from candidate_registry import AVX512_MODES, candidate_modes


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cpu',type=int,required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();os.sched_setaffinity(0,{a.cpu})
    rng=np.random.default_rng(2026120601);x=rng.integers(0,256,(137,128)).astype('float32');x[1]=x[0]
    q=x[:17].copy();counts=dict(searches=0,cache_rejections=0,unavailable_rejections=0,range_checks=0)
    for layout,kind,d,nq,n,supported,want in [
        ('compact','byte',128,8,137,True,True),('compact','byte',128,7,137,True,False),
        ('legacy','byte',128,8,137,True,False),('compact','float',128,8,137,True,False),
        ('legacy','float',25,8,137,True,False),('compact','byte',128,8,137,False,False),
        ('compact','byte',128,8,2147483392,True,False),('compact','byte',128,2147483632,137,True,False)]:
        assert bool(set(candidate_modes(kind,d,nq,layout,n,supported))&set(AVX512_MODES))==want
        counts['range_checks']+=1
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'profile.json'
        with SearchIndex(x) as index:
            supported=index.identity['capabilities']['avx512']
            for nq in [8,9,17]:
                for mode in AVX512_MODES:
                    if not supported:
                        try:index.forced(q[:nq],10,mode)
                        except ValueError:counts['unavailable_rejections']+=1
                        else:raise AssertionError('Unsupported mode executed')
                        continue
                    key=index.key(nq,10,'byte')
                    entry=dict(layout='compact',database_hash=index.database_hash,n=137,d=128,nq=nq,k=10,kind='byte',mode=mode,block=mode_block(mode),validated=True)
                    payload=dict(schema=2,identity=index.identity,entries={key:entry},complete=True)
                    save_selection(path,payload);index.load_profile(path);assert index.profile_status=='matched'
                    ds,ids=index.search(q[:nq],10);assert index.last_mode==mode
                    truth=((q[:nq,None,:].astype('float64')-x[None,:,:].astype('float64'))**2).sum(axis=2)
                    expected=np.argsort(truth,axis=1,kind='stable')[:,:10]
                    np.testing.assert_array_equal(ids,expected)
                    np.testing.assert_array_equal(ds,np.take_along_axis(truth,ids,axis=1));counts['searches']+=1
                    for change in ['cpu','library','registry','block','layout','batch']:
                        bad=copy.deepcopy(payload)
                        if change=='cpu':bad['identity']['capabilities']['avx512']=False
                        elif change=='library':bad['identity']['avx512_library']='changed'
                        elif change=='registry':bad['identity']['candidate_registry']=-1
                        elif change=='block':bad['entries'][key]['block']=999
                        elif change=='layout':bad['entries'][key]['layout']='legacy'
                        else:bad['entries'][key]['nq']=1
                        path.write_text(json.dumps({'payload':bad,'sha256':digest(bad)}))
                        index.load_profile(path);index.search(q[:nq],10)
                        assert index.profile_status!='matched' and index.last_mode==7;counts['cache_rejections']+=1
                    save_selection(path,payload);index.load_profile(path)
                    index._avx512.available=False;index.search(q[:nq],10);assert index.last_mode==7
                    index._avx512.available=True;counts['cache_rejections']+=1
        # Execute the unavailable path even on the AVX-512 server. A forged but
        # checksummed profile must not make an unavailable candidate executable.
        with patch('integrated.avx512_available',return_value=False),SearchIndex(x) as index:
            assert index._avx512 is None
            key=index.key(8,10,'byte')
            entry=dict(layout='compact',database_hash=index.database_hash,n=137,d=128,nq=8,k=10,kind='byte',mode=303,block=256,validated=True)
            payload=dict(schema=2,identity=index.identity,entries={key:entry},complete=True)
            path.write_text(json.dumps({'payload':payload,'sha256':digest(payload)}));index.load_profile(path)
            index.search(q[:8],10);assert index.last_mode==7 and index.profile_status!='matched'
            counts['cache_rejections']+=1
        for layout,source in [('legacy',x),('compact',rng.normal(size=(137,25)).astype('float32'))]:
            with SearchIndex(source,layout=layout) as index:
                assert not set(index.candidate_modes(8,index.database_kind))&set(AVX512_MODES)
                counts['range_checks']+=1
    result=dict(status='passed',avx512=supported,**counts)
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))


if __name__=='__main__':main()
