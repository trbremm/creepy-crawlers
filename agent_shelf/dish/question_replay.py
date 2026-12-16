"""Replay #118's eligible colour edits. See question_report.py for paired scores."""
import json
from pathlib import Path
import sys
import time

import torch
from ring import Ring

HERE = Path(__file__).parent


@torch.inference_mode()
def run(path):
    start = time.perf_counter()
    old = json.loads((HERE / "colour_qa.json").read_text())
    truth = torch.tensor([pair for _, pair in old["worlds"]])
    base = torch.tensor(old["base"])
    good = (base.argmax(-1) == truth).all(-1)
    cases = [(i,j,int((p!=r).long().argmax())) for i,p in enumerate(truth)
             for j,r in enumerate(truth) if good[i] and good[j] and (p!=r).sum()==1
             and old["worlds"][i][0]==old["worlds"][j][0]]
    assert len(cases)==18
    host, donor, slot = torch.tensor(cases).T
    target = truth[donor]
    worlds = good.nonzero().flatten().tolist()
    dish = Ring(cpu=True)
    net, tok = dish.net, dish.tok
    ids = [tok.encode(" "+c,add_special_tokens=False)[0] for c in old["colours"]]
    inputs = tok([old["prompts"][2*i+q] for i in worlds for q in range(2)],
                 return_tensors="pt")
    # Keep the model's own rotary positions and causal mask for this sequence length.
    args = {}
    def capture(module, positional, kwargs):
        args.update(kwargs)
    handle = net.model.layers[18].register_forward_pre_hook(capture, with_kwargs=True)
    try:
        out = net(**inputs, output_hidden_states=True, use_cache=False, logits_to_keep=1)
    finally:
        handle.remove()
    assert args["past_key_value"] is None
    end = old["end"]
    sites = torch.tensor(old["sites"])[slot].repeat_interleave(2)
    rows = torch.arange(len(sites))
    hi = torch.tensor([2*worlds.index(i)+q for i,j,s in cases for q in range(2)])
    args["attention_mask"] = args["attention_mask"][hi]
    di = torch.tensor([2*worlds.index(j) for i,j,s in cases for q in range(2)])
    torch.testing.assert_close(out.logits[:,-1,ids].reshape(-1,2,4),base[worlds],
                               atol=0.0002,rtol=0)

    def past(depth):
        lookup = {(i,j):t["logits"][i] for t in old["tests"]
                  if t["kind"]=="site" and t["depth"]==depth
                  for i,j in enumerate(t["donor"])}
        return torch.tensor([lookup[i,j] for i,j,s in cases])

    def initial(reader, source, edited):
        h = out.hidden_states[reader][hi].clone()
        h[rows,sites] = out.hidden_states[source][di if edited else hi][rows,sites]
        return h

    def tail(h, reader):
        for layer in net.model.layers[reader:]:
            h = layer(h, **args)[0]
        scores = net.lm_head(net.model.norm(h[:,-1]))[:,ids].reshape(-1,2,4)
        return h, scores

    data = dict(cases=cases, colours=old["colours"], original=truth[host].tolist(),
                edited=target.tolist(), results={})
    rescue = False
    for d in (24,29):
        scores = {}
        for edited, label in [(False,"host"),(True,"graft")]:
            x = initial(d,d,edited)
            h, first = tail(x.clone(),d)
            torch.testing.assert_close(first,past(d) if edited else base[host],rtol=0,atol=.0002)
            # Restore the fact prefix at the cut. Only the question evolves.
            y = x.clone()
            y[:,end:] = h[:,end:]
            again, second = tail(y,d)
            assert torch.equal(h[:,:end],again[:,:end])
            y[:,end:] = x[:,end:]
            assert torch.equal(tail(y,d)[1],first)
            scores[label] = first
            scores[label+"_loop"] = second
        stable = (scores["host_loop"].argmax(-1)==truth[host]).all(-1)
        won = (scores["graft_loop"].argmax(-1)==target).all(-1)
        before = (scores["graft"].argmax(-1)==target).all(-1)
        gains = {(i,j) for (i,j,s),ok in zip(cases, stable & won & ~before) if ok}
        rescue |= any((j,i) in gains for i,j in gains)
        data["results"][str(d)] = {k:v.tolist() for k,v in scores.items()}
        print(d,"wins",int(won.sum()),"stable gains",sorted(gains),flush=True)
    data["loop_seconds"] = time.perf_counter()-start
    path.write_text(json.dumps(data))
    if not rescue:
        for d in (18,24,29):
            for edited, label in [(False,"host"),(True,"graft")]:
                _, logits = tail(initial(18,d,edited),18)
                if d==18:
                    torch.testing.assert_close(logits,past(18) if edited else base[host],
                                               rtol=0,atol=.0002)
                data["results"].setdefault(str(d),{})[label+"_to18"] = logits.tolist()
            print(d,"to 18",int((logits.argmax(-1)==target).all(-1).sum()),flush=True)
        data["seconds"] = time.perf_counter()-start
        path.write_text(json.dumps(data))


if __name__=="__main__":
    path = Path(sys.argv[1])
    if path.exists():
        raise FileExistsError(path)
    run(path)

