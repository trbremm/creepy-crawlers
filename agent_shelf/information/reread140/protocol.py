"""Two tiny language models communicate one symbol. Run with --fit once."""
import sys,json,itertools
from pathlib import Path
import numpy as np
import torch
from torch import nn
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'sprout'))
from sprout import Bud,GENOME
torch.set_num_threads(1)
w=json.loads((D/'worlds.json').read_text())
m=np.array([v['m'] for v in w])
links=np.array([v['links'] for v in w])
eq=(np.linalg.norm(m[:,None]-m[None,:],axis=-1)<=1e-8).all(-1)
print('movement + links',len(np.unique(eq & (links[:,None]==links),axis=0)))
ids=torch.arange(16)
x=torch.tensor([v['bits'][2:]+[2] for v in w[:16]])
z=ids[:,None]
def match(edit):
    t=np.arange(16)^edit
    return eq[np.ix_(t,t)]
now=match(0)
future=now & match(8) & match(4)
print('current/future',*[len(np.unique(a,axis=0)) for a in [now,future]])
def make():
    model=Bud(GENOME)
    model.emit[-1]=nn.Linear(32,16)
    return model
def run(seed,kind):
    torch.manual_seed(seed)
    nets=nn.ModuleList([make(),make()])
    sender,reader=nets
    file=D/f'{kind}{seed}.pt'
    target=torch.tensor(now if kind=='now' else future if kind=='future' else np.eye(16),dtype=torch.float32)
    if '--fit' in sys.argv:
        assert not file.exists()
        opt=torch.optim.AdamW(nets.parameters(),lr=.004)
        for _ in range(200):
            a=sender(x)[:,-1].softmax(-1)
            b=reader(z)[:,-1].softmax(-1)
            prob=a if kind=='single' else a@b
            loss=-((prob*target).sum(1)).log().mean()
            if kind=='direct':
                loss-=a.diag().log().mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        torch.save(nets.state_dict(),file)
    nets.load_state_dict(torch.load(file,weights_only=True))
    with torch.no_grad():
        return sender(x)[:,-1].argmax(1).numpy(),reader(z)[:,-1].argmax(1).numpy()
def audit(p):
    def score(edit):
        return int(match(edit)[np.arange(16),p].sum())
    return dict(exact=int((p==np.arange(16)).sum()),now=score(0),
        double=sum(score(a^b) for a,b in itertools.permutations([8,4,2,1],2)))
report={}
for kind in ['now','future','direct','single']:
    runs=[run(seed,kind) for seed in [11,29,47]]
    for i,(a,b) in enumerate(runs):
        res=dict(sent=a.tolist(),decoded=b.tolist(),symbols=len(set(a)),
                 native=audit(a if kind=='single' else b[a]))
        if kind!='single':
            res.update(silent=audit(b[a*0]),swap=audit(runs[(i+1)%3][1][a]))
        print(kind,i,res['symbols'],res['native'],res.get('swap'))
        report[kind+str([11,29,47][i])]=res
f=D/'protocol.json'
if '--fit' in sys.argv:
    f.write_text(json.dumps(report,indent=1))
else:
    assert report==json.loads(f.read_text())
