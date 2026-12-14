"""Learn four connections using only value supervision. Run with dish Python."""
import json
from pathlib import Path
import sys
import torch
from torch import nn
from torch.nn import functional as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"information"))
import needs

N = 256
SEEDS = (11,29,47)


class Reader(nn.Module):
    def __init__(self):
        super().__init__()
        self.value = nn.Linear(576,9)
        self.compress = nn.Linear(576,32)
        self.key = nn.Sequential(nn.Conv1d(32,48,9),nn.GELU(),nn.Conv1d(48,4,1))

    def forward(self,x,mask):
        v = self.value(x).softmax(-1)
        z = self.compress(x)*mask[:,:,None]
        logits = self.key(F.pad(z.transpose(1,2),(6,2)))
        att = logits.masked_fill(~mask[:,None,:],-torch.inf).softmax(-1)
        return att@v,att,v


def features(x,mask):
    return F.normalize(x,dim=-1)*24*mask[:,:,None]


def train(seed,x,mask,y):
    torch.manual_seed(seed)
    net = Reader()
    opt = torch.optim.AdamW(net.parameters(),lr=.004)
    for step in range(500):
        i = torch.randint(len(y),(32,))
        p,_,_ = net(x[i],mask[i])
        loss = F.nll_loss(p.clamp_min(1e-10).log().flatten(0,1),y[i].flatten()-1)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return net.eval().requires_grad_(False)


def decide(judge,y):
    d = torch.zeros(len(y),5)
    d[:,:2] = (y[:,:2]-y[:,2:])/8
    return needs.scores(judge,d,needs.PROFILES[:2])


@torch.no_grad()
def evaluate(net,x,mask,rows,judge):
    p,att,v = net(x,mask)
    y = torch.tensor([r["values"] for r in rows])
    addr = torch.tensor([r["addresses"] for r in rows])
    out = p.argmax(-1)+1
    chosen = att.argmax(-1)
    votes = decide(judge,out)
    ideal = decide(judge,y)
    fixed = addr.sort(1).values
    controls = {
        "fixed":v[torch.arange(len(rows))[:,None],fixed].argmax(-1)+1,
        "swapped":(att[:,[2,3,0,1]]@v).argmax(-1)+1,
        "shuffled":(att.roll(1,0)@v).argmax(-1)+1}
    records = []
    for i,r in enumerate(rows):
        records.append(dict(**r,found=chosen[i].tolist(),read=out[i].tolist(),
            weight=att[i].amax(-1).tolist(),votes=votes[i].tolist(),ideal=ideal[i].tolist(),
            **{name:value[i].tolist() for name,value in controls.items()}))
    return records


if __name__=="__main__":
    rows,h,mask = torch.load(sys.argv[1],map_location="cpu",weights_only=True)
    root = Path(sys.argv[2])
    root.mkdir()
    x = features(h,mask)
    y = torch.tensor([r["values"] for r in rows[:N]])
    judge = needs.school(11,False)
    for seed in SEEDS:
        net = train(seed,x[:N],mask[:N],y)
        torch.save(net.state_dict(),root/f"reader{seed}.pt")
        trace = evaluate(net,x[N:],mask[N:],rows[N:],judge)
        (root/f"{seed}.json").write_text(json.dumps(trace,indent=2))
        print(seed, "train",int(((net(x[:N],mask[:N])[0].argmax(-1)+1)==y).all(1).sum()),flush=True)
        for group in ("swap","one_row","edit","transpose"):
            cases = [c for c in trace if c["group"]==group]
            print(group,len(cases),*[sum(c[k]==c["values"] for c in cases) for k in ("read","fixed","shuffled")],
                  "addresses",sum(c["found"]==c["addresses"] for c in cases),flush=True)
