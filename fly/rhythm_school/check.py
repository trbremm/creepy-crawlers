"""Compare the deployed JS with Python and perturb the local populations."""
import itertools
import json
import subprocess
from train import t, lib, field, placement, HERE, ROOT

t.manual_seed(71923)
bits = t.tensor(list(itertools.product([0,1],repeat=3))).repeat(128,1)
u = t.rand(*bits.shape)
x = t.where(bits.bool(), 1.13+.45*u, .48+.35*u)
want = bits.diff().abs().all(1)
summary = {}
for seed in range(1,4):
    p = lib.load(f'rhythm_s{seed}')
    exact = [t.zeros(2,1),t.zeros(2,1,3)]
    age = t.rand(len(x))*3.5
    pair, seq = field(p,x,age,exact)
    script = """
    const make = require('./docs/volume/rhythm.js');
    const p = require('./fly/rhythm_school/rhythm_s%d.json');
    const rows = JSON.parse(require('fs').readFileSync(0,'utf8'));
    console.log(JSON.stringify(rows.map(([gaps,age])=>{
      const tick=make(p);
      tick({pulse:true,dt:0});
      let out;
      for(const dt of gaps.reverse()) out=tick({pulse:true,dt:dt/10});
      return [out.short,out.long,tick({pulse:false,dt:age/10}).alternating];
    })));
    """ % seed
    data = json.dumps(list(zip(x.tolist(), age.tolist())))
    js = json.loads(subprocess.check_output(['node','-e',script],input=data,text=True,cwd=ROOT))
    error = (t.tensor(js)-t.cat([pair[:,0],seq[:,None]],1).sigmoid()).abs().max().item()
    assert error < 1e-5
    scores = dict(max_error=error)
    for n in [4,8,16,24]:
        fails = []
        for j in range(12):
            offsets = placement(n)
            pair, seq = field(p,x,t.where(want,1.58,0.),offsets)
            ok = t.where(want,seq.sigmoid()>=.8,seq.sigmoid()<=.2)
            _, tail = field(p,x,t.full_like(age,3.2),offsets)
            good = t.where(t.nn.functional.one_hot(bits,2).bool(),pair.sigmoid()>=.8,
                           pair.sigmoid()<=.2).all((1,2))
            fails.append([int((~ok).sum()),int((tail.sigmoid()>.2).sum()),int((~good).sum())])
        scores[n] = fails
    summary[seed] = scores
    print(seed,error,[t.tensor(scores[n]).sum(0).tolist() for n in (4,8,16,24)])
(HERE/'density.json').write_text(json.dumps(summary))
