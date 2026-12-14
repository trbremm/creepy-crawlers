"""Secondary frozen-weight comparison. No gate or checkpoint is modified on disk."""
import json
from itertools import product
import torch
from attention_gates import SEEDS, OUT, make, teacher


@torch.inference_mode()
def run():
    axis = [j/10 for j in range(11)]
    x = torch.tensor(list(product(axis,axis,axis,[0.,1.])))
    y = teacher(x.numpy())
    sweep = torch.tensor([[.5,.9,v,1.] for v in axis])
    results = dict(fear=axis,teacher=teacher(sweep.numpy()).tolist(),probes=[])
    for seed in SEEDS:
        weights = torch.load(OUT/f"seed{seed}.pt",map_location="cpu",weights_only=True)
        for k in ("attention","spatial"):
            net = make(k,seed)
            net.load_state_dict(weights[k])
            for spatial in (False,True):
                net.bias.copy_(make("spatial" if spatial else "attention",seed).bias)
                error = (net(x)-y).square().mean(0).sqrt()
                h = net.encode(sweep.reshape(-1,2,2)) + net.pos
                q,key,v = net.qkv(h).chunk(3,-1)
                cross = (q @ key.transpose(-2,-1)*.5 + net.bias).softmax(-1)[:,0,1]
                curve = net(sweep)
                results["probes"].append(dict(seed=seed,kind=k,penalty=spatial,
                    rmse=error.tolist(),curve=curve.tolist(),cross=cross.tolist()))
                print(seed,k,spatial,"rmse",error.numpy().round(3),"flee",curve[[0,-1],0].numpy().round(3),
                      "cross",cross[[0,-1]].numpy().round(3))
    (OUT/"bias_probe.json").write_text(json.dumps(results,indent=1))


if __name__=="__main__":
    run()
