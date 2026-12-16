"""Post-hoc inheritance test, keeping anchors and lengths constant."""
import sys
from .tips import (Compiler, Body, Buds, anatomy, episode, probe, describe,
                   Path, json, np, save, torch)
from mendel.short_arms import ShortArms


@torch.no_grad()
def run(folder):
    torch.set_num_threads(1)
    K,F,_,_ = anatomy()
    c = Compiler(F)
    codec = ShortArms(c)
    results = []
    for seed in range(1701,1713):
        data = json.loads((folder/f'{seed}.json').read_bytes())
        arms = [c.read(card) for card in data['parent']['cards']]
        codes = [[codec.bits(a) for a in pair] for pair in arms]
        variants = dict(full=arms)
        for key in ['one','two','inverted']:
            variants[key] = [[codec.decode(a[0], [0]*len(bits) if key=='one' else
                              bits if key=='two' else [1-b for b in bits])
                              for a,bits in zip(pair,words)] for pair,words in zip(arms,codes)]
        modes = [k for k in variants for _ in arms]
        paths = [c.read(c.card(a)) for v in variants.values() for a in v]
        body = Body(c.board)
        try:
            h = Buds(c,K,F,seed+900,modes,paths)
            episode(body,h,seed+900,8,False)
            rows = probe(body,h,seed+900)
            assert rows['full'] == data['child']['outcomes']['inherited']
            results.append(dict(seed=seed,codes=codes,paths=variants,outcomes=rows,summary=describe(rows)))
        finally:
            body.close()
    save(folder/'letters.json',results)
    for k in variants:
        scores = np.array([r['summary'][k]['mm'] for r in results])
        match = sum(a==b for r in results for p,q in zip(r['paths']['full'],r['paths'][k])
                    for a,b in zip(p,q))
        print(k, scores.mean(),match, (scores > [r['summary']['full']['mm'] for r in results]).sum())


if __name__ == '__main__':
    run(Path(sys.argv[1]))

