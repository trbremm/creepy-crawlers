"""Frankenbolt's unmapped interference school. No device or model routes."""
import json
import hashlib
import subprocess
import time
from pathlib import Path
import numpy as np
import torch

from .surfaces import anatomy
from .shadow import dna, ROOT, save, digest
from volumes.opponent import Sheet

GOAL="Let's see if Frankenbolt can grow those opposing pathways himself through deformation, without us imposing the symmetry, and use the interference without an external reader. Run it."
OP="pandora/opponent.py"


class Body:
    def __init__(self,board):
        self.p=subprocess.Popen(["node","--permission","--allow-fs-read=docs/frankenbolt",
            "--allow-fs-read=docs/sphero","--allow-fs-read=pandora/opponent_body.mjs",
            "pandora/opponent_body.mjs"],cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        self.drive=board["body"]["drive"]
        self.call(part=board["part"],drive=self.drive)

    def call(self,**msg):
        self.p.stdin.write(json.dumps(msg,allow_nan=False)+"\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def close(self):
        result=self.call()
        self.p.stdin.close()
        if self.p.wait()!=0 or result["attempts"]:raise ValueError("Body isolation failed")


def inputs(seed,count,held):
    rng=np.random.default_rng(seed)
    for k in range(count):
        phi=rng.uniform(0,2*np.pi)
        omega=.45*(rng.uniform(.94,1.06) if held else 1.)
        amplitude=rng.uniform(.85,1.15,2) if held else np.ones(2)
        wave=.12*np.cos(np.arange(42)[:,None]*omega+phi)*amplitude
        yield wave+rng.normal(0,.002 if held else .0005,wave.shape)


def lifetime(body,board,sheet,seed,device,sham=False):
    rng=np.random.default_rng(seed+11)
    body.call(reset=2)
    order=rng.permutation([0,1]*16)
    arrests=rng.permutation(order) if sham else order
    doses=[]; audit=[]
    for block,base in enumerate(inputs(seed,32,False)):
        condition=int(order[block])
        base[:,1]*=1-2*condition
        episode=np.zeros(2)
        forces=torch.tensor(base,device=device,dtype=torch.float32)
        for t in range(42):
            sheet.excite(forces[t])
            pull=sheet.port(sheet.rest,body.drive).tolist()
            reply=body.call(pull=pull,hold=[t in range(32,37) and int(arrests[block])==i for i in range(2)])
            dose=[r[0] for r in reply]
            if max(dose)>0:
                sheet.deform(torch.tensor(dose,device=device),board['material']['plasticity'])
            episode+=dose
            if block in (0,15,31):audit.append([block,t,pull,reply])
        doses.append(episode.tolist())
    return doses,audit


def test(body,sheet,seed,device,trials,extra=None):
    w=sheet.rest
    rng=torch.Generator(device=device).manual_seed(seed+405)
    perm=torch.randperm(w[0].numel(),generator=rng,device=device)
    shifted=w.flatten(1)[:,perm].reshape_as(w)
    variants=['intact','positive','negative','shuffled','untrained']
    contacts=torch.cat([w,w.clamp_min(0),w.clamp_max(0),shifted,torch.zeros_like(w)])
    if extra:
        variants.extend(extra)
        contacts=torch.cat([contacts,*extra.values()])
    result={name:[] for name in variants+['no_interference']}
    for base in inputs(seed+12000,trials,True):
        for sign in [1,-1]:
            force=base.copy()
            force[:,1]*=sign
            for cut in [False,True]:
                sheet.reset()
                links=w if cut else contacts
                sheet.links=links
                channels=len(links)
                body.call(reset=channels)
                wave=torch.tensor(force[:32],device=device,dtype=torch.float32)
                if cut:wave=torch.diag_embed(wave).reshape((32,2)+(1,)*(3 if sheet.internal else 2)+(2,))
                for x in wave:
                    sheet.excite(x,separate=cut)
                    reply=body.call(pull=sheet.port(links,body.drive).tolist(),hold=[False]*channels)
                travel=[1000*np.hypot(r[4]-50,r[5]-50) for r in reply]
                for i,key in enumerate(['no_interference'] if cut else variants):
                    result[key].append(travel[2*i:2*i+2])
    return result


def describe(rows):
    out={}
    for name,r in rows.items():
        a=np.array(r).reshape(-1,2,2)
        aligned=a[:,0,0]-a[:,1,0]
        reversed_=a[:,1,1]-a[:,0,1]
        effect=np.r_[aligned,reversed_]
        out[name]=dict(mm=float(effect.mean()),wins=int((effect>1e-4).sum()),n=len(effect),
                       by_history=[float(aligned.mean()),float(reversed_.mean())])
    return out


@torch.no_grad()
def run(seed,shape,device,trials=6,internal=False,checkpoint=None):
    start=time.monotonic()
    torch.set_num_threads(1)
    if device=='cuda':torch.cuda.reset_peak_memory_stats()
    board=dna.grow(dna.write())
    K,F,_,signature=anatomy()
    if digest(board)!=signature:raise ValueError("Changed anatomy")
    h=Sheet(K,F,shape,seed,device,internal)
    body=Body(board)
    try:
        doses,audit=lifetime(body,board,h,seed,device)
        m=h.rest.flatten(1)
        data=m.cpu().numpy()
        if checkpoint is not None:np.save(checkpoint,data)
        stats=[dict(positive=int((x>.05).sum()),negative=int((x<-.05).sum()),
                    rms=float(np.sqrt(np.mean(x*x)))) for x in data]
        corr=float(np.corrcoef(data)[0,1])
        outcomes=test(body,h,seed,device,trials)
        return dict(seed=seed,shape=shape,device=device,anatomy=signature,internal=internal,
            sites=int(h.mass.numel()),stats=stats,opposite=corr,doses=doses,
            trace=audit,rest_hash=hashlib.sha256(data.tobytes()).hexdigest(),
            outcomes=outcomes,summary=describe(outcomes),seconds=time.monotonic()-start,
            peak_bytes=torch.cuda.max_memory_allocated() if device=='cuda' else None)
    finally:
        body.close()


def jobs():
    for shape in [(100,98),(32,32),(8,8),(1,1)]:
        for internal in (False,True):
            for seed in range(1501,1517 if shape==(1,1) else 1502):
                yield seed,shape,'cpu' if shape==(1,1) else 'cuda',6,internal


def name(seed,shape,internal):
    return f"{seed}-{107*shape[0]*shape[1]}-{'bulk' if internal else 'contact'}"


def grow(request,folder):
    if request!=GOAL:raise ValueError(GOAL)
    path=Path(folder)
    path.mkdir(exist_ok=False,parents=True)
    save(path/'request.json',dict(operation=OP,request=request,hardware=False,
        scale="Also something we never tried in this project: let's go big and see what happens"))
    results=[]
    for seed,shape,device,trials,internal in jobs():
        key=name(seed,shape,internal)
        row=run(seed,shape,device,trials,internal,path/(key+'.npy') if seed==1501 else None)
        save(path/(key+'.json'),row)
        results.append([key,row['summary']['intact']])
        print(key,row['summary']['intact'],round(row['seconds'],1),flush=True)
    save(path/'summary.json',results)
    return dict(lifetimes=len(results)*2,folder=str(path))


@torch.no_grad()
def verify(folder):
    path=Path(folder)
    torch.set_num_threads(1)
    K,F,_,signature=anatomy()
    board=dna.grow(dna.write())
    count=0
    for seed,shape,device,trials,internal in jobs():
        key=name(seed,shape,internal)
        r=json.loads((path/(key+'.json')).read_bytes())
        if signature!=r["anatomy"] or r['summary']!=describe(r['outcomes']):
            raise ValueError(key)
        if seed!=1501:continue
        data=np.load(path/(key+'.npy'),allow_pickle=False)
        if hashlib.sha256(data.tobytes()).hexdigest()!=r["rest_hash"]:raise ValueError(key)
        h=Sheet(K,F,shape,seed,device,internal)
        h.rest.copy_(torch.as_tensor(data,device=device).reshape_as(h.rest))
        body=Body(board)
        try:
            restored=test(body,h,seed,device,trials)
            for k,v in restored.items():np.testing.assert_allclose(v,r['outcomes'][k],rtol=1e-5,atol=.001)
            count+=1
        finally:
            body.close()
    return dict(restored_pairs=count)
