"""Single-step differential feedback, using the #118 prompts and #122 replay cut."""
import json
from pathlib import Path
import sys
import time

import torch
import colour_graft as task
from ring import Ring

HERE = Path(__file__).parent


@torch.inference_mode()
def sweep(dish, objects, fresh, probe=None):
    net, tok = dish.net, dish.tok
    task.OBJECTS = objects
    texts = [task.prompt(o,p,q,"qa") for o,p in task.WORLDS for q in range(2)]
    ids = [tok.encode(" "+c,add_special_tokens=False) for c in task.COLOURS]
    assert all(len(x)==1 for x in ids)
    ids = [x[0] for x in ids]
    inputs = tok(texts,return_tensors="pt")
    x = inputs.input_ids
    sites = torch.tensor([i for i,t in enumerate(x[0].tolist()) if t in ids])
    truth = torch.tensor([p for o,p in task.WORLDS])
    assert torch.equal(x[:,sites],torch.tensor(ids)[truth].repeat_interleave(2,0))
    args = {}

    def capture(module, pos, kwargs):
        args.update(kwargs)

    hook = net.model.layers[18].register_forward_pre_hook(capture,with_kwargs=True)
    try:
        out = net(**inputs,use_cache=False,output_hidden_states=True,logits_to_keep=1)
    finally:
        hook.remove()
    base = out.logits[:,-1,ids].reshape(-1,2,4)
    good = (base.argmax(-1)==truth).all(-1)
    cases = [[i,j,int((p!=r).long().argmax())] for i,p in enumerate(truth)
             for j,r in enumerate(truth) if good[i] and good[j] and (p!=r).sum()==1
             and task.WORLDS[i][0]==task.WORLDS[j][0]]
    data = dict(objects=objects, worlds=task.WORLDS, prompts=texts, base=base.tolist(),
                cases=cases, sites=sites.tolist(), scores={}, lengths={})
    print(objects, int(good.sum()),len(cases),flush=True)
    if not cases:
        return data,False
    if not fresh:
        previous = json.loads((HERE/"question_replay.json").read_text())
        assert cases==previous["cases"]
    host, donor, slot = torch.tensor(cases).T
    hi = 2*host.repeat_interleave(2)+torch.arange(2).repeat(len(cases))
    mask = args["attention_mask"]
    rows = torch.arange(len(cases))
    native = out.hidden_states[18][2*host,sites[slot]]

    def test(name, step, dest=slot, *, isolate=False):
        # Reuse the same pre-question bus on both queries. Bound batch memory.
        scores = []
        for start in range(0,len(hi),36):
            ix = hi[start:start+36]
            part = slice(start//2,(start+len(ix))//2)
            h = out.hidden_states[18][ix].clone()
            h[torch.arange(len(ix)),sites[dest[part]].repeat_interleave(2)] += step[part].repeat_interleave(2,0)
            args["attention_mask"] = mask[ix]
            if isolate:
                end = int(sites[1])+2
                assert tok.decode(x[0,:end]).endswith(".")
                keep = torch.arange(end)[None,:] == sites[dest[part]].repeat_interleave(2,0)[:,None]
            for depth,layer in enumerate(net.model.layers[18:],18):
                if isolate and depth>18:
                    h[:,:end] = torch.where(keep[:,:,None], h[:,:end],
                                             out.hidden_states[depth][ix,:end])
                h = layer(h,**args)[0]
            scores.append(net.lm_head(net.model.norm(h[:,-1]))[:,ids])
        logits = torch.cat(scores).reshape(-1,2,4)
        data["scores"][name] = logits.tolist()
        return logits

    zero = test("zero",torch.zeros_like(native))
    torch.testing.assert_close(zero,base[host],rtol=0,atol=.0002)
    if not fresh:
        local = test("native",out.hidden_states[18][2*donor,sites[slot]]-native)
        torch.testing.assert_close(local,torch.tensor(previous["results"]["18"]["graft_to18"]),rtol=0,atol=.0002)
    if probe is not None:
        changes = {d: out.hidden_states[d][2*donor,sites[slot]] -
                   out.hidden_states[d][2*host,sites[slot]] for d in (18,24,29)}
        data["geometry"] = probe(changes,test)
        return data,False
    advance = False
    for d in (24,29):
        z = out.hidden_states[d]
        a,b = z[2*host,sites[slot]],z[2*donor,sites[slot]]
        delta,whole = b-a,b-native
        assert torch.equal(a,z[2*host+1,sites[slot]]) and torch.equal(b,z[2*donor+1,sites[slot]])
        length = torch.stack([delta.norm(dim=1),whole.norm(dim=1)],1)
        data["lengths"][d] = length.tolist()
        ratio = length[:,:1]/length[:,1:]
        joint = {}
        for name,step in [("whole",whole),("matched",whole*ratio),("unit",delta),
                          ("cross",delta),("half",delta*.5),("negative",-delta)]:
            if fresh and name in ("half","negative"):
                continue
            result = test(f"{d}_{name}",step,1-slot if name=="cross" else slot)
            if name=="whole" and not fresh:
                torch.testing.assert_close(result,torch.tensor(previous["results"][str(d)]["graft_to18"]),
                                           rtol=0,atol=.0002)
            joint[name] = int((result.argmax(-1)==truth[donor]).all(-1).sum())
        print(d,joint,flush=True)
        advance |= joint["unit"]>joint["cross"]
    return data,advance


if __name__=="__main__":
    path = Path(sys.argv[1])
    if path.exists():
        raise FileExistsError(path)
    start = time.perf_counter()
    dish = Ring(cpu=True)
    original,advance = sweep(dish,["ball","box"],False)
    data = dict(colours=task.COLOURS, replay=original,seconds=time.perf_counter()-start)
    path.write_text(json.dumps(data))
    if advance:
        data["fresh"],_ = sweep(dish,["car","truck"],True)
        data["seconds"] = time.perf_counter()-start
        path.write_text(json.dumps(data))
