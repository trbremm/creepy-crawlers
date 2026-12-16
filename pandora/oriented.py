"""Compare matched temporal forks in the rolling twin."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import torch
from mendel import oriented
from .fractal_t1 import ROOT,SEEDS,TICKS,save,trial

GOAL="Let's do that. Let Frankenbolt remember what he imagined and distinguish it from what he experienced through the orientation of deformation itself, without us giving him labels. Run it. Bonus question: is imagination just remembering in the future? (or accessing memory like shelf parts to build a \"memorable\" future )"


def run(folder,verify=False, fine=False):
    torch.set_num_threads(1)
    card=oriented.write(json.loads((ROOT/"frankenbolt-horizon/present/genome.json").read_bytes()),fine)
    board=oriented.grow(card)
    def check(name,value):
        path=folder/(name+".json")
        if verify:
            if json.loads(path.read_bytes())!=value:raise ValueError(path)
        else:save(path,value)
    check("request",dict(request=GOAL,operation="pandora/oriented_fine.py" if fine else "pandora/oriented.py",body="simulated T1",seeds=list(SEEDS),ticks=TICKS))
    check("genome",card)
    check("board",board)
    with ThreadPoolExecutor(3) as pool:
        results=dict(zip(map(str,SEEDS),pool.map(lambda s:trial(folder,board,s,verify),SEEDS)))
    check("results",results)
    return dict(replayed=verify,results=results)


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    p=Path(folder)
    p.mkdir(parents=True,exist_ok=False)
    return run(p)


def verify(folder):
    return run(Path(folder),True)


def assay(board,record):
    import numpy as np
    from volumes.oriented import Tissue,episode
    frames = record["events"]
    episodes = [episode(board,y,x["roots"][1]) for x,y in zip(frames,frames[1:])]
    # No branch trees or time stamps enter the transplant.
    slow, fast, straight, swap, blank = [Tissue(board) for _ in range(5)]
    saved = record["present"]["tissue"]
    slow.rest[:] = saved["rest"]
    fast.active[:] = saved["active"]
    for history,actions,pairs in episodes:
        straight.write(history,actions,pairs,[1,1])
        swap.write(history,actions,[p[::-1] for p in pairs])
    np.testing.assert_array_equal(slow.rest[0],swap.rest[0])
    np.testing.assert_array_equal(slow.rest[1],-swap.rest[1])
    eligible = episodes[:-3]
    target = np.array([p for h,a,p in eligible])

    def query(tissue,sign=1,field=None,shift=0):
        return np.array([[tissue.recall(eligible[(i+shift)%len(eligible)][0],u,sign,field)
                          for u in actions] for i,(_,actions,_) in enumerate(eligible)])

    def tally(margin):
        return [int(np.sum(margin>1e-12)),int(np.sum(margin < -1e-12)),int(np.sum(abs(margin)<=1e-12))]

    def score(y):
        # Paired squared-error assignment, with ties left unresolved.
        def compare(a,b):
            return tally(np.sum((a[:,0]-a[:,1])*(b[:,0]-b[:,1]),axis=-1))
        diff = y-target
        imagined = y[:,:,0]
        goal = target[:,:,0]
        return dict(source=compare(y.reshape(-1,2,2),target.reshape(-1,2,2)),
                    siblings=compare(imagined,goal),
                    rms=np.sqrt(np.mean(np.sum(diff**2,axis=-1),axis=(0,1))).tolist(),
                    nearer=tally(np.sum((imagined-goal[:,::-1])**2-diff[:,:,0]**2,axis=-1)))

    base = query(slow)
    np.testing.assert_array_equal(query(swap),query(slow,-1))
    np.testing.assert_array_equal(query(swap,-1),base)
    np.testing.assert_array_equal(query(straight)[:,:,1],0)
    # A straight pair of inputs has just one outgoing active face. Use both
    # matched outward contacts for its symmetric readback.
    symmetric = np.repeat(query(straight)[:,:,:1]/2,2,axis=2)
    return dict(slow=score(base), fast=score(query(fast,field=fast.active)),
                blank=score(query(blank)), straight=score(symmetric),
                one=score(query(slow,-1)), two=score(query(swap,-1)),
                wrong_context=score(query(slow,shift=7)), episodes=len(eligible))
