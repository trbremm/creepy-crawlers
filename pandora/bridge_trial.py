"""Follow-up. Require an actual new internal contact and a fixed terminal."""
from .opponent import Body, anatomy, dna, torch, lifetime, test, describe, save, Path, np
from volumes.opponent_bridge import Bridges
import time


@torch.no_grad()
def trial(seed,shape,device,folder,sham=False,mutation=None):
    start=time.monotonic()
    torch.set_num_threads(1)
    genome=dna.write(**(mutation or {}))
    board=dna.grow(genome)
    if dna.say_back(board)!=genome:raise ValueError("Invalid inherited change")
    K,F,_,signature=anatomy(board)
    h=Bridges(board,K,F,shape,seed,device)
    body=Body(board)
    key='bridge-'+str(h.mass.numel())+'-'+str(seed)+('-sham' if sham else '')
    if mutation:
        if len(mutation)!=1:raise ValueError("Only one inherited change")
        key+='-'+next(iter(mutation))+'-'+str(next(iter(mutation.values())))
    try:
        doses,trace=lifetime(body,board,h,seed,device,sham=sham)
        counts=[(h.rest>h.gap).flatten(1).sum(1).tolist(),(h.rest<-h.gap).flatten(1).sum(1).tolist()]
        if seed==1501 and not sham:
            np.save(folder/(key+'.npy'),h.rest.cpu().numpy())
        h.mature=None
        outcome=test(body,h,seed,device,6)
        report=describe(outcome)
        if seed==1501 and shape==(1,1):
            h.flow=False
            cut=describe(test(body,h,seed,device,2))
            assert cut['intact']['mm']==0
        else:cut=None
        save(folder/(key+'.json'),dict(seed=seed,shape=shape,sham=sham,anatomy=signature,
            genome=genome,tap=h.tap,counts=counts,history=h.counts,trace=trace,outcomes=outcome,summary=report,
            cut=cut,doses=doses,seconds=time.monotonic()-start))
        print(key,counts,report['intact'],flush=True)
    finally:
        body.close()


if __name__=='__main__':
    import sys
    folder=Path(sys.argv[1])
    if len(sys.argv)>2:
        trial(71,(1,1),'cpu',folder)
    else:
        trial(1501,(100,98),'cuda',folder)
        for seed in range(1501,1517):
            trial(seed,(1,1),'cpu',folder)
            trial(seed,(1,1),'cpu',folder,True)
