"""Use actual prior/current policy files to verify policy-version cache behavior."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from integrated import SearchIndex
from calibrate import load_vectors
import numpy as np


def main():
    ap=argparse.ArgumentParser()
    for name in ['data','old-profile','new-profile','out']: ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--cpu',type=int,required=True); a=ap.parse_args(); os.sched_setaffinity(0,{a.cpu})
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    before={str(p):sha(p) for p in [a.old_profile,a.new_profile]}
    x=load_vectors(a.data/'glove25/glove_base.fvecs')
    q=load_vectors(a.data/'glove25/glove_query.fvecs')[:8].copy()
    with SearchIndex(x,profile=a.old_profile) as index:
        old_status=index.profile_status
        assert old_status=='machine/build/layout/strategy changed; default kernel'
        original=index.search(q,10); assert index.last_mode==7
        index.load_profile(a.new_profile); assert index.profile_status=='matched'
        fresh=index.search(q,10)
        np.testing.assert_allclose(original[0],fresh[0],rtol=1e-5,atol=1e-6)
    assert before=={str(p):sha(p) for p in [a.old_profile,a.new_profile]}
    result=dict(status='passed',old_profile_status=old_status,new_profile_status='matched',profiles_unchanged=True,profile_hashes=before)
    a.out.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))


if __name__=='__main__': main()
