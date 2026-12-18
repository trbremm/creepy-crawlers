"""Grow identical contact laws on two offline bodies, then score frozen forks."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import gzip
import json
import subprocess
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]


def swim(args):
    folder,seed,body,steps,gain,version,challenge=args
    parent=json.loads((ROOT/'kraken/results/rhythm-v1/genome.json').read_bytes())
    parent['seed']=seed
    genome=dict(budget=.2,parent=parent,version=version,depth=8,seed=seed,gain=gain)
    wire={103:[-4,2,7,-5,1,-3,8,-6],211:[3,-7,8,-1,-5,2,-4,6],397:[-2,6,-5,7,-8,-4,1,3],
          503:[8,-7,4,-3,6,1,-5,-2],617:[-5,8,7,-6,2,-3,-1,4],811:[4,3,-8,2,-6,-7,5,-1]}[seed] if challenge else list(range(1,9))
    data=subprocess.check_output(['node','kraken/probe.mjs'],cwd=ROOT,
        input=json.dumps(dict(block=challenge=="block",challenge=challenge,wire=wire,genome=genome,body=body,steps=steps)).encode())
    (folder/f'{body}{seed}.json.gz').write_bytes(gzip.compress(data,mtime=0))
    return json.loads(data)


def score(d):
    out=[]
    for phase in ['early','late']:
        for k,h in enumerate([20,40,80]):
            errors={}
            for r in d['rows']:
                if (r['age']==200)!=(phase=='early'):continue
                b=next(s['banks'] for s in d['state'] if s['age']==r['age'])
                j=r['source']
                w=np.array(b['weight'][k])
                y=np.array(r['y'][k])
                f=r['u']*w[j]
                np.testing.assert_allclose(f,r['guess'][k],atol=1e-10)
                addr=np.abs(d['wire'])-1
                signs=np.sign(d['wire'])
                dest=addr[j]
                ix=np.arange(8)!=dest
                other=~np.eye(8,dtype=bool)
                candidates=dict(zero=0*f, learned=f, sign=-f,
                    direct=r['u']*np.array(b['direct'][k][j]),
                    combined=r['u']*np.array(b['combined'][k][j]),
                    raw=r['u']*np.array(b['correlation'][k][j]),
                    anon=r['u']*np.ones(8)*(w[np.argsort(addr)]*signs[np.argsort(addr),None])[other].mean()*signs[j],
                    wrong=f[(dest+3*(np.arange(8)-dest))%8])
                for name,p in candidates.items():
                    errors.setdefault(name,[]).extend(((p-y)[ix]**2).tolist())
            result={name:float(np.sqrt(np.mean(err))) for name,err in errors.items()}
            out.append(dict(seed=d['seed'],body=d['body'],phase=phase,ms=h,rmse=result))
            if phase=='late':print(d['seed'],d['body'],h,*[round(x,5) for x in result.values()],flush=True)
    return out


def run(folder,seeds=(11,29,47),steps=1200,gain=.16,version=1,challenge=False):
    folder.mkdir(exist_ok=True,parents=True)
    jobs=[(folder,seed,b,steps,gain,version,challenge) for b in ('ink','swim') for seed in seeds]
    with ThreadPoolExecutor(3) as pool:
        rows=sum((score(d) for d in pool.map(swim,jobs)),[])
    (folder/'scores.json').write_text(json.dumps(dict(version=version,gain=gain,steps=steps,rows=rows),indent=2)+'\n')


if __name__=='__main__':
    if sys.argv[2]=='block':
        run(Path(sys.argv[1]),seeds=(503,617,811),version=2,challenge="block")
    elif sys.argv[2]=='exam':
        run(Path(sys.argv[1]),seeds=(103,211,397),version=2,challenge=True)
    else:
        run(Path(sys.argv[1]),version=int(sys.argv[2]))
