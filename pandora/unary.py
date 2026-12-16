"""One repeated mark. Only its multiplicity on either side crosses birth."""
from .tips import episode, probe, anatomy, Body, describe, save, Path, json, torch
from mendel.unary import Unary
from volumes.unary import Chain

GOAL = "Let's do that. Let Frankenbolt grow his genome from the middle out with just one letter. Let the meaning emerge from folding, repetition, loops and seams. Run it."
SEEDS = range(1811,1823)


@torch.no_grad()
def run(seed, texts=None, blocks=24):
    K,F,_,signature = anatomy()
    c = Unary(F)
    body = Body(c.board)
    try:
        parent = None
        if texts is None:
            modes = [m for m in ['live','swap','quiet','cut','silent'] for _ in range(2)]
            h = Chain(c,K,F,seed,modes,['|']*len(modes))
            events,trace = episode(body,h,seed,blocks,True)
            rows = probe(body,h,seed)
            for i in [0,1]:
                assert h.texts[i] == h.texts[i+2][::-1]
                assert h.paths[i] == h.paths[i+2][::-1]
                torch.testing.assert_close(h.rest[i],h.rest[i+2],atol=1.e-5,rtol=0)
            parent = dict(modes=modes,events=events,trace=trace,paths=h.paths,loops=h.loops,
                          history=h.history,texts=h.texts,outcomes=rows,summary=describe(rows))
            texts = h.texts[:2]
        modes = [m for m in ['live','cut','silent','permuted','sibling','balanced'] for _ in range(2)]
        balanced = [c.write([n//2,n-n//2]) for n in (sum(c.read(s)) for s in texts)]
        h = Chain(c,K,F,seed+900,modes,texts*4+texts[::-1]+balanced)
        _,trace = episode(body,h,seed+900,8,False)
        rows = probe(body,h,seed+900)
        child = dict(modes=modes,trace=trace,paths=h.paths,loops=h.loops,history=h.history,
                     texts=h.texts,outcomes=rows,summary=describe(rows))
        return json.loads(json.dumps(dict(seed=seed,host=signature,parent=parent,child=child)))
    finally:
        body.close()


def grow(request,folder):
    if request!=GOAL:
        raise ValueError(GOAL)
    torch.set_num_threads(1)
    path=Path(folder)
    path.mkdir(exist_ok=False,parents=True)
    save(path/'request.json',dict(operation='pandora/unary.py',request=request,hardware=False))
    for seed in SEEDS:
        row=run(seed)
        save(path/f'{seed}.json',row)
        print(seed,row['parent']['texts'][:2],row['child']['summary']['live']['mm'],flush=True)
    return dict(pairs=len(SEEDS))


def verify(folder):
    torch.set_num_threads(1)
    for seed in SEEDS:
        old=json.loads((Path(folder)/f'{seed}.json').read_bytes())
        assert old['parent']['summary']==describe(old['parent']['outcomes'])
        assert old['child']==run(seed,old['parent']['texts'][:2])['child']
        if seed==SEEDS.start:
            assert old==run(seed)
    extra=sorted(Path(folder).glob('long-*.json'))
    for path in extra:
        old=json.loads(path.read_bytes())
        assert old['child']==run(old['seed'],old['parent']['texts'][:2])['child']
        if old['seed']==1813:
            assert old==run(1813,blocks=96)
    return dict(cold_births=(len(SEEDS)+len(extra))*2,
                whole_pair_replays=1+int((Path(folder)/'long-1813.json').exists()))

