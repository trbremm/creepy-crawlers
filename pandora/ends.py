"""Equal-size terminal vs interior cuts, before and after a heritable mutation."""
from .opponent import torch, anatomy, dna, lifetime, Body, test, describe, np, save, Path
from volumes.opponent_bridge import Bridges
import json


class Traced(Bridges):
    def deform(self,dose,plasticity):
        super().deform(dose,plasticity)
        self.writes.append((self.rest.abs()>self.gap).flatten(1).numpy().copy())


def groups(board,F):
    deg=np.bincount([i for a,b,_ in board['bonds'] for i in [a,b]],minlength=48)
    contacts=[min(deg[a],deg[b]) for a,b,_ in board['bonds']]
    undriven=F.sum(0)==0
    return np.where((np.array(contacts)==1)&undriven)[0],np.where((np.array(contacts)>=9)&undriven)[0]


@torch.no_grad()
def run(folder,seed,mutation,source=None):
    genome=source.express() if source else dna.write(plasticity=mutation)
    board=dna.grow(genome)
    assert dna.say_back(board)==genome
    assert dna.grow(dict(reversed(list(genome.items()))))==board
    K,F,_,signature=anatomy(board)
    tip,core=groups(board,F)
    sheet=Traced(board,K,F,(1,1),seed,'cpu')
    sheet.writes=[]
    body=Body(board)
    try:
        lifetime(body,board,sheet,seed,'cpu')
        cuts={}
        rng=np.random.default_rng(seed+300)
        for key,indices in [('tips',tip)]+[('core'+str(i),rng.choice(core,len(tip),replace=False)) for i in range(6)]:
            w=sheet.rest.clone()
            w[...,indices]=0
            cuts[key]=w
        result=test(body,sheet,seed,'cpu',6,cuts)
        stats=describe(result)
        history=np.array(sheet.writes)
        per={}
        for name,ids in [('tips',tip),('core',core)]:
            states=history[:,:,ids]
            per[name]=dict(sites=len(ids),mean_occupancy=float(states.mean()),
                           final=float(states[-1].mean()),early=float(states[:8].mean()))
        per['intact']=stats['intact']
        per['cut_tips']=stats['tips']['mm']
        per['cut_core']=float(np.mean([stats['core'+str(i)]['mm'] for i in range(6)]))
        per['counts']=sheet.counts[-1]
        if genome==dna.write():
            ref=json.loads((folder/f'bridge-107-{seed}.json').read_bytes())
            assert ref['summary']['intact']==per['intact']
        return dict(genome=genome,anatomy=signature,seed=seed,report=per,outcomes=result)
    finally:
        body.close()


if __name__=='__main__':
    import sys
    torch.set_num_threads(1)
    folder=Path(sys.argv[1])
    for mutation in [.7,.07]:
        rows=[run(folder,s,mutation) for s in range(1501,1517)]
        save(folder/f'ends-{mutation}.json',rows)
        stats=[r['report'] for r in rows]
        print(mutation,{k:np.mean([s[k] for s in stats]) for k in ('cut_tips','cut_core')},
              np.mean([s['intact']['mm'] for s in stats]),
              [{k:np.mean([s[g][k] for s in stats]) for k in ('early','mean_occupancy','final')} for g in ('tips','core')],flush=True)
