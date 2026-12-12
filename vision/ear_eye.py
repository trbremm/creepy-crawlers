"""Replay signed helical pressure through the five-column frozen eye."""
import json
from pathlib import Path
import subprocess
import torch
import eye
from stack import Stack
from transfer import fold


def load(file):
    return json.loads(subprocess.check_output(["node",Path(__file__).with_name(file)]))


def smooth(x,alpha):
    y = torch.zeros_like(x)
    for t in range(1,x.shape[1]):
        y[:,t] = alpha*x[:,t]+(1-alpha)*y[:,t-1]
    return y


def accuracy(y,label,mask):
    return round(100*(y[mask]*label[mask]>0).float().mean().item(),1)


@torch.no_grad()
def scent():
    rows = [torch.tensor(g["rows"])[:,4] for g in load("transfer-traces.mjs")["gaps"]]
    windows = [v[i::25] for v in rows for i in range(25)]
    windows += [v.flip(0) for v in windows]
    x = torch.nn.utils.rnn.pad_sequence(windows,batch_first=True,padding_value=-1)
    valid = (x>0)
    label = x.diff(dim=1,prepend=x[:,:1])
    mask = valid & (label.abs()>.1/2.4)
    for sigma in (0,.03):
        raw = (x+sigma*torch.randn(x.shape,generator=torch.Generator().manual_seed(307))).clamp(0,1)
        signal = .2+.6*torch.cat([raw[:,:1].expand(-1,20),raw],1)
        delta = raw.diff(dim=1,prepend=raw[:,:1])
        values = [delta,smooth(delta,.5),smooth(delta,.25)]
        for s in (2,3,4):
            ring = Stack([eye.load(f"glam_s{s}",s)],6,1,jitter=False)
            values.append((fold(ring,signal)-fold(ring,1-signal))[:,20:])
        print("scent",sigma,[accuracy(v,label,mask) for v in values])


@torch.no_grad()
def ear():
    rows = load("ear-traces.cjs")
    p = torch.tensor([r["x"] for r in rows])
    radius = torch.tensor([r["range"] for r in rows])
    label = radius.roll(1,1)-radius
    angle = torch.arange(5)*2*torch.pi/5
    basis = torch.stack([angle.cos(),angle.sin()],1)*.4
    def tangent(z,d):
        return z[...,0]*d[...,1]-z[...,1]*d[...,0]
    z = p@basis
    amp = z.norm(dim=-1)
    delta = tangent(z,z-z.roll(1,1))
    phase = torch.atan2(delta,(z*z.roll(1,1)).sum(-1))
    phase[:,0]=0
    values = {"loud":amp-amp.roll(1,1),"phase":phase,"ema50":smooth(phase,.5),"ema25":smooth(phase,.25)}
    x = .5+.5*p
    assert x.min()>0 and x.max()<1
    for s in (2,3,4):
        ring = Stack([eye.load(f"glam_s{s}",s)],5,1,jitter=False)
        def read(x):
            return ring.run(x[...,None])[:,:,0]@basis
        out = read(x)
        values[f"eye{s}"] = tangent(z,out)
        pair = Stack([eye.load(f"glam_s{s}",s),eye.load(f"gmed_port_s{s}",s+200)],
                     5,1,ports=[False,True],jitter=False)
        def motion(signal):
            return pair.run(signal[...,None])[:,:,1].mean(-1)
        values[f"motion{s}"] = motion(x)
        values[f"paired{s}"] = (values[f"motion{s}"]-motion(x[:,:,[0,4,3,2,1]]))/2
        if s==3:
            scalar = fold(ring,x.transpose(1,2).reshape(-1,x.shape[1]))
            values["isolated"] = tangent(z,scalar.reshape(len(x),5,-1).transpose(1,2)@basis)
            reflected = x[:,:,[0,4,3,2,1]]
            values["mirror"] = tangent(reflected@basis,read(reflected))
    for seed in (1,5,6,7):
        pair = Stack([eye.load("glam_s2",2),eye.load(f"gmed_port_s{seed}_c13",seed+200)],
                     5,1,ports=[False,True],jitter=False)
        direct = pair.run(x[...,None])[:,:,1].mean(-1)
        reflected = pair.run(x[:,:,[0,4,3,2,1],None])[:,:,1].mean(-1)
        values[f"shelf{seed}"] = direct
        values[f"odd{seed}"] = (direct-reflected)/2
    print(list(values))
    for surface in ("flat","smooth","uneven"):
        for noise in (0,.04):
            subset = torch.tensor([r["surface"]==surface and r["noise"]==noise for r in rows])
            mask = subset[:,None] & (label.abs()>.01)
            mask[:,:20]=False
            print(surface,noise,int(mask.sum()),[accuracy(v,label,mask) for v in values.values()])


if __name__=="__main__":
    ear()
    scent()
