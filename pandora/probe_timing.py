"""Final mixed-delay challenge. Only the transport and evaluator know the delays."""
from .self_probe import ROOT, Path, ThreadPoolExecutor, np, sys, json, gzip, subprocess

fixtures={
  947:([5,-2,6,3,-7,8,-4,-1],[2,1,1,0,0,1,2,0]),
  1151:([-8,3,-4,-6,5,1,7,-2],[1,0,2,1,2,0,0,2]),
  1429:([7,1,-2,5,-4,-3,8,-6],[0,2,2,0,1,0,1,1])
}


def test(job):
    folder,seed,body=job
    wire,delays=fixtures[seed]
    parent=json.loads((ROOT/'kraken/results/rhythm-v1/genome.json').read_bytes())
    parent['seed']=seed
    organ=dict(budget=.2,parent=parent,version=2,depth=8,seed=seed,gain=.16)
    genome=dict(parent=organ,version=1,memory=2)
    data=subprocess.check_output(['node','kraken/probe.mjs'],cwd=ROOT,
        input=json.dumps(dict(delays=delays,wire=wire,genome=genome,body=body,steps=1200)).encode())
    (folder/f'{body}{seed}.json.gz').write_bytes(gzip.compress(data,mtime=0))
    d=json.loads(data)
    picked=d['state'][0]['taps']
    trials=d['actions']
    assert len(trials)==56
    base=np.array([r['omit'] for r in trials])
    readings=np.array([r['readings'] for r in trials])
    delta=readings-base[:,None]
    result=dict(seed=seed,body=body,taps=picked,expected=(2-np.array(delays)).tolist(),
        recovered=int(sum(np.array(delays)+picked==2)),n=len(trials),better=(delta>0).sum(0).tolist(),
        raw=(readings>0).sum(0).tolist(),base=int(sum(base>0)),mean=delta.mean(0).tolist())
    print(result,flush=True)
    return result


if __name__=='__main__':
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    jobs=[(folder,seed,b) for b in ('ink','swim') for seed in fixtures]
    with ThreadPoolExecutor(3) as pool:
        results=list(pool.map(test,jobs))
    (folder/'tests.json').write_text(json.dumps(results,indent=2)+'\n')
