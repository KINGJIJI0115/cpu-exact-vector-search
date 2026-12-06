"""Create an explicitly empty profile for quick-mode database-fallback tests."""
import argparse
import os
from pathlib import Path
from integrated import runtime_identity, save_selection

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--cpu',type=int,required=True)
    a=ap.parse_args();os.sched_setaffinity(0,{a.cpu})
    assert not a.out.exists()
    save_selection(a.out,dict(schema=2,complete=True,identity=runtime_identity(),entries={},
        scope='Quick functional test only: intentionally zero calibrated entries; validates database fallback, no performance selection.'))
    print('Saved empty quick-test profile; calibrated entries: 0')
