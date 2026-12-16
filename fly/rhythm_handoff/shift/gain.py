"""Freeze the original fields. Fit scalar gain or activity-dependent division."""
from train import sample, patches, estimate, t, json, Path

def data(n,params):
    w,bias,g=params
    a,b,c,_=sample(n)
    x=estimate(a,b,*params)
    p=patches(b)
    act=t.tanh(t.stack([p,p.flip(2)])@w+bias)-t.tanh(bias)
    energy=act.square().mean((0,2,3))[:,None]
    return x,energy,(b.roll(1,1)-b.roll(-1,1))/2,c-b

for seed in range(1,4):
    model=json.loads(Path(f's{seed}.json').read_text())
    params=[t.tensor(model[k]) for k in ('w','bias','g')]
    t.manual_seed(9610+seed)
    x,e,s,d=data(16000,params)
    t.manual_seed(100431)
    xx,ee,ss,dd=data(4096,params)
    result={}
    for mode in ('constant','divide'):
        log=t.nn.Parameter(t.tensor([0.,1.]))
        opt=t.optim.Adam([log],lr=.045)
        def gain(energy):
            return 1/(log[0].exp()+(log[1].exp()*energy if mode=='divide' else 0))
        for step in range(700):
            sl=slice((step%50)*320,(step%50+1)*320)
            loss=(x[sl]*gain(e[sl])*s[sl]-d[sl]).square().mean()*10000
            opt.zero_grad()
            loss.backward()
            opt.step()
        with t.no_grad():
            ratio=float((xx*gain(ee)*ss-dd).square().sum()/dd.square().sum())
            result[mode]=dict(offset=float(log[0].exp()),weight=float(log[1].exp()) if mode=='divide' else 0,ratio=ratio)
    result['base']=float((xx*ss-dd).square().sum()/dd.square().sum())
    Path(f'gain{seed}.json').write_text(json.dumps(result,indent=2))
    print(seed,result,flush=True)
