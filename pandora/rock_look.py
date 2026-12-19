"""Active measurement on a pebble with the same outline in eight worlds."""
import json
import subprocess
import numpy as np
from mendel import cajal
from .cajal_school import WORKER,digest
from .artist_pair import offline,node_env
from .pebble import ROOT,HOME,SEEDS,stone,tones,save

SITES=[(6,9),(12,6),(17,10)]
POINTS=[24*y+x for x,y in SITES]


def relief(code,height):
    ids,normal=stone()
    y,x=np.divmod(ids,24)
    slope=normal/np.sqrt(1-(normal**2).sum(axis=1,keepdims=True))
    for j,(cx,cy) in enumerate(SITES):
        r2=((x-cx)**2+(y-cy)**2)/9
        # Three compact surface perturbations. Same footprint for both signs.
        signed=-height if code&(1<<j) else height
        slope+=np.stack([x-cx,y-cy],axis=1)*(4*signed/9*np.maximum(0,1-r2))[:,None]
    return (slope/np.sqrt(1+(slope**2).sum(axis=1,keepdims=True))).tolist()


def examine(board,jobs):
    files=["pandora/rock_look.mjs","volumes/cajal_stop.mjs","volumes/voice.mjs"]
    script=WORKER.replace("pandora/cajal_school.mjs",files[0])
    cmd=["node","--permission",*["--allow-fs-read="+f for f in files],"--input-type=module","-e",script]
    reply=json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
        input=cajal.canonical(dict(board=board,jobs=jobs)).encode()))
    assert not reply["attempts"]
    return reply["results"]


def trial(seed,height):
    ck=json.loads((ROOT/f"cajal/stopping/{seed}.json").read_bytes())
    board=cajal.grow(ck["genome"])
    assert digest(board)==ck["board_sha256"]
    ids=stone()[0]
    normals=np.array([relief(i,height) for i in range(8)])
    reference=tones(normals@np.array([[-.8,.8],[-.6,-.6]]))
    assert len({tuple(row) for row in reference[:,:,1]})==8
    views=np.zeros((8,432),int)
    views[:,ids]=reference[:,:,0]
    order=np.random.default_rng(seed).permutation(8)
    modes=["live","outline","split","erase","swap"]
    jobs=[dict(saved=ck["checkpoints"]["live"],points=POINTS,views=views[order].tolist(),
               cut={} if key=="live" else {key:True}) for key in modes]
    answers=examine(board,jobs)
    assert examine(board,jobs[:1])==answers[:1]
    # Only the report and the public world family enter the decoder.
    frozen=json.loads((HOME/"stone.json").read_bytes())["frozen"]
    jobs=[dict(saved=frozen,cut=dict(raw=True),signals=[s for r in rows for s in relief(r["report"],height)])
          for rows in answers]
    pictures=offline(11,jobs)
    metrics={}
    for mode,rows,pic in zip(modes,answers,pictures,strict=True):
        target=reference[order,:,1]
        drawn=tones(np.array(pic["signals"])[:,1]).reshape(target.shape)
        exact=(drawn==target).all(axis=1)
        assert np.array_equal(exact,[r["report"]==k for r,k in zip(rows,order)])
        metrics[mode]=dict(exact=int(exact.sum()),looks=sum(len(r["probes"]) for r in rows),
                           bad_tones=int((drawn!=target).sum()),rows=rows)
    metrics["copy_errors"]=int(np.sum(reference[:,:,0]!=reference[:,:,1]))
    local=(views[:,np.array(POINTS)-1]<views[:,np.array(POINTS)+1]).astype(int)@[1,2,4]
    metrics["fixed_three"]=int(np.sum(local==np.arange(8)))
    metrics["order"]=order.tolist()
    return metrics


if __name__=="__main__":
    results={}
    for height in (3,1):
        results[height]={}
        for seed in SEEDS:
            v=trial(seed,height)
            results[height][seed]=v
            print(height,seed,{k:(r["exact"],r["looks"]) if isinstance(r,dict) else r for k,r in v.items()},flush=True)
    save(HOME/"looking.json",results)
