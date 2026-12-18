"""Only read stored synthetic histories. Verify information and score goal tests."""
from pathlib import Path
import numpy as np
import gzip
import json
import sys


def analyze(folder):
    results=[]
    for f in sorted(folder.glob('*.json.gz')):
        d=json.loads(gzip.decompress(f.read_bytes()))
        signs=np.array(d['record'])
        traces=np.hstack([signs[7-k:len(signs)-k] for k in range(8)])
        aliases=[]
        for i in range(8):
            for j in range(i+1,8):
                for lag in range(-7,8):
                    if np.array_equal(signs[7:-7,i],signs[7+lag:len(signs)-7+lag,j]):
                        aliases.append([i,j,lag])
        info=dict(seed=d['seed'],body=d['body'],rank=int(np.linalg.matrix_rank(traces)),aliases=aliases)
        for phase in ('early','late'):
            trials=[r for r in d['actions'] if (r['age']==200)==(phase=='early')]
            if not trials:continue
            base=np.array([r['omit'] for r in trials])
            readings=np.array([r['readings'] for r in trials])
            delta=readings-base[:,None]
            assert len(trials)==(56 if phase=='early' else 168)
            np.testing.assert_allclose(delta[:,0].reshape(-1,2),-delta[:,2].reshape(-1,2)[:,::-1],atol=1e-8)
            info[phase]=dict(n=len(trials),better=(delta>0).sum(0).tolist(),
                raw=(readings>0).sum(0).tolist(),base=int(sum(base>0)),
                mean=delta.mean(0).tolist(),minimum=delta.min(0).tolist())
        results.append(info)
        print(f.name,info['rank'],info['aliases'],info.get('late',''))
    (folder/'tests.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    analyze(Path(sys.argv[1]))
