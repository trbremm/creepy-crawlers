"""Counterfactual matched contexts and one-site residual replacement."""
import json
import sys
from itertools import product
from single import HOME, CUBE
from ladder import messages

SHORT = ["00","01","10","11"]
LONG = ["0010","0100","1101","1011"]


def prompts(name, seq):
    return ["".join(messages(seq,x)).replace("X",name) for x in CUBE]


def run(folder):
    import torch
    sys.path.insert(0,str(HOME.parent/"dish"))
    from ring import Ring, LAYER
    folder.mkdir()
    m = Ring()
    site = m.net.model.layers[LAYER]
    ids = [m.tok.encode(str(i),add_special_tokens=False)[0] for i in range(2)]
    bank, report = {}, {}

    @torch.inference_mode()
    def read(ps, donor=None):
        tokens = m.tok(ps, return_tensors="pt").to(m.device)
        def swap(module, args):
            h = args[0].clone()
            h[:, -1] = donor
            return (h,)+args[1:]
        hook = site.register_forward_pre_hook(swap) if donor is not None else None
        try:
            out = m.net(**tokens, use_cache=False, output_hidden_states=True, logits_to_keep=1)
        finally:
            if hook is not None:
                hook.remove()
        logits = out.logits[:, -1].float()
        mass = logits.softmax(-1)[:,ids].sum(1)
        stats = dict(logit=(logits[:,ids[1]]-logits[:,ids[0]]).tolist(),
                     mass=mass.tolist(), length=tokens.input_ids.shape[1],
                     top=[m.tok.decode([t]) for t in logits.argmax(1).tolist()])
        return out.hidden_states[LAYER][:,-1].clone(),stats

    for name,s in product("XY", SHORT+LONG):
        ps = prompts(name,s)
        bank[name+s], stats = read(ps)
        report[name+s] = dict(prompts=ps, base=stats)
    assert len({report[n+s]["base"]["length"] for n,s in product("XY",SHORT)})==1
    for s in SHORT:
        for kind,key in [("self","X"+s), ("name","Y"+s),
                         ("first","X"+str(1-int(s[0]))+s[1]),
                         ("second","X"+s[0]+str(1-int(s[1])))]:
            _, stats = read(prompts("X",s),bank[key])
            report["X"+s][kind] = dict(donor=key, **stats)
    (folder/"raw.json").write_text(json.dumps(dict(layer=LAYER,rows=report),indent=2))


if __name__ == "__main__":
    run(HOME/sys.argv[1])
