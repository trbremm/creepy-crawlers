"""Read saved geometry with new plastic writes disabled."""
import json
import numpy as np
import torch
from plastic_tree import HERE,Hinges,geometry,assess,send,exposure,N,WAVES,Router


@torch.no_grad()
def probe():
    torch.set_num_threads(1)
    weights=json.loads((HERE/'results/router_mixed_reach_20261211.json').read_text())['weights']
    archive=json.loads((HERE/'results/plastic_tree_20261216.json').read_text())
    out=[]
    for r in archive:
        if not r["plastic"]:continue
        model=Router()
        model.load_state_dict({k:torch.tensor(v) for k,v in weights['hyp:'+str(r['seed'])].items()})
        model.radius.fill_(.8)
        placement=r['placement']
        ref=send(model,geometry(model,placement,None)[1],WAVES)[:,-N:]
        for address in (0,N-1):
            row=dict(seed=r['seed'],load=r['load'],address=address)
            for label,rest in [('virgin',np.zeros(N-1)),('experienced',r['rest'])]:
                h=Hinges(N-1,False)
                h.angle[:]=h.rest[:]=rest
                exposure(model,placement,h,r['load'],address,4)
                row[label]=assess(model,placement,h,ref)
            out.append(row)
            print(r['seed'],r['load'],address,row['virgin']['correct'],row['experienced']['correct'],
                  len(row['experienced']['missing']),len(row['experienced']['extra']))
    return out


if __name__=="__main__":
    with (HERE/'results/plastic_reload_20261216.json').open('x') as f:
        json.dump(probe(),f,allow_nan=False)
