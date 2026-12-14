"""Frozen context grafts. Run with the dish Python. No network or training."""
import itertools
import json
import sys
import time
from pathlib import Path

import torch
from ring import Ring

COLOURS = "red blue green yellow".split()
OBJECTS = ["ball", "box"]
WORLDS = list(itertools.product(range(2), itertools.permutations(range(4), 2)))
CUTS = [0, 6, 12, 18, 24, 29]


def prompt(order, pair, query, mode):
    a, b = OBJECTS[::1 - 2*order]
    if mode == "qa":
        return (f"The {a} is {COLOURS[pair[0]]}. The {b} is {COLOURS[pair[1]]}.\n"
                f"Question: What color is the {(a,b)[query]}?\nAnswer: The {(a,b)[query]} is")
    if mode == "copy":
        return (f"{a}: {COLOURS[pair[0]]}. {b}: {COLOURS[pair[1]]}.\n"
                f"{(a,b)[query]}:")
    return (f"The {a} is {COLOURS[pair[0]]}. The {b} is {COLOURS[pair[1]]}. "
            f"The {(a,b)[query]} is")


@torch.inference_mode()
def run(path, dish, mode, check=False):
    start = time.perf_counter()
    net, tok = dish.net, dish.tok
    words = [tok.encode(" "+c, add_special_tokens=False) for c in COLOURS]
    assert all(len(w) == 1 for w in words)
    ids = [w[0] for w in words]
    texts = [prompt(o,p,q,mode) for o,p in WORLDS for q in range(2)]
    batch = tok(texts, return_tensors="pt")
    x = batch.input_ids
    sites = [i for i,t in enumerate(x[0].tolist()) if t in ids]
    assert len(sites) == 2
    for row, (_, pair) in zip(x[::2], WORLDS):
        assert row[sites].tolist() == [ids[c] for c in pair]
    end = sites[1]+2  # include final period, exclude repeated query
    assert tok.decode(x[0,:end]).endswith(".")
    assert torch.equal(x[::2,:end], x[1::2,:end])

    def forward(hidden=False):
        return net(**batch, use_cache=False, logits_to_keep=1, output_hidden_states=hidden)

    def scores(out):
        return out.logits[:, -1, ids].reshape(-1,2,4).clone()

    original = forward(True)
    base = scores(original)
    truth = torch.tensor([p for _,p in WORLDS])
    good = (base.argmax(-1) == truth).all(1)
    data = dict(worlds=WORLDS, prompts=texts, colours=COLOURS, sites=sites,
                end=end, base=base.tolist(), tests=[])
    print("Both baseline answers", int(good.sum()), "/", len(good), flush=True)
    usable = any(good[i] and good[j] and o==v and sum(a!=b for a,b in zip(p,r))==1
                 for i,(o,p) in enumerate(WORLDS) for j,(v,r) in enumerate(WORLDS))
    if check or not usable:
        path.write_text(json.dumps(data))
        return usable

    def graft(depth, slot, kind):
        # The bus always reads the first donor query's prefix for BOTH host questions.
        donors = [None]*len(WORLDS)
        # Each forward below chooses one of the two unused colours in every world.
        for alt in (0,1):
            for i,(order,pair) in enumerate(WORLDS):
                new = list(pair)
                new[slot] = [c for c in range(4) if c not in pair][alt]
                donors[i] = WORLDS.index((order,tuple(new)))
            source = donors.copy()
            if kind in ("reverse","sham"):
                source = [(i+12)%24 for i in (donors if kind=="reverse" else range(24))]
            span = slice(sites[slot], end if kind=="facts" else sites[slot]+1)
            bus = original.hidden_states[depth][[2*i for i in source],span].repeat_interleave(2,0)

            def patch(module, args):
                h = args[0].clone()
                h[:,span] = bus
                return (h,)+args[1:]

            hook = net.model.layers[depth].register_forward_pre_hook(patch)
            try:
                logits = scores(forward())
            finally:
                hook.remove()
            if depth == 0:
                torch.testing.assert_close(logits,base[donors],rtol=0,atol=0)
            data["tests"].append(dict(depth=depth,slot=slot,kind=kind,alt=alt,
                                      donor=donors.copy(),source=source,logits=logits.tolist()))

    for depth in CUTS:
        for slot in (0,1):
            graft(depth,slot,"site")
            if depth in (12,18,24,29):
                graft(depth,slot,"facts")
        print(depth, round(time.perf_counter()-start,1), flush=True)
    for slot in (0,1):
        for kind in ("reverse","sham"):
            graft(6,slot,kind)
    assert torch.equal(scores(forward()),base)
    data["seconds"] = time.perf_counter()-start
    path.write_text(json.dumps(data))


if __name__ == "__main__":
    target = Path(sys.argv[1])
    if target.exists():
        raise FileExistsError(target)
    dish = Ring(cpu=True)
    if len(sys.argv)>2 and sys.argv[2]=="plain":
        run(target,dish,"plain")
    else:
        OBJECTS = ["cat","dog"]
        for mode in ("qa","copy"):
            calibration = target.with_suffix("."+mode+".json")
            if calibration.exists():
                raise FileExistsError(calibration)
            if run(calibration,dish,mode,True):
                OBJECTS = ["ball","box"]
                run(target,dish,mode)
                break
