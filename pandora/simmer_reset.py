"""Fixed-strain comparison to the birth screen. Reset the plastic layer at each write."""
from .simmer import *


@torch.no_grad()
def replay(path):
    torch.set_num_threads(1)
    K,F,_,_=anatomy()
    c=Unary(F)
    length,bend=births(c)
    rows=np.load(path/'trace.npz')
    dose=rows['dose']
    strain=torch.tensor(rows['strain'],device='cuda')
    h=Pool(c,K,F,SEED,length[:,0],bend[:,0],[False]*N,'cuda')
    h.reset_group=torch.ones(N,dtype=torch.bool,device='cuda')
    h.resets=torch.zeros(N,dtype=torch.long,device='cuda')
    jamlog=[]
    age=torch.full_like(h.resets,-1)
    for i,d in enumerate(dose):
        h.strain=strain[i]
        h.breathe()
        if d>0:
            h.yield_local(torch.full((N,),float(d),device='cuda'),True)
            age=torch.where(h.last_reset,0,torch.where(age<0,age,age+1))
            blocked=(h.tips==h.n).any(1)
            jamlog.append(torch.stack([age,blocked.long()]))
        if i+1 in [42*8,42*24,42*48,42*96]:
            np.savez_compressed(path/f'reset-{(i+1)//42}.npz',lengths=h.lengths.cpu().numpy(),
                                rest=h.rest.flatten(1).cpu().numpy(),loops=h.loops.cpu().numpy(),
                                resets=h.resets.cpu().numpy(),jammed=h.jammed.cpu().numpy())
            print((i+1)//42,h.resets.float().mean().item(),flush=True)
    np.savez_compressed(path/'obstruction.npz',log=torch.stack(jamlog).cpu().numpy())


if __name__=='__main__':
    import sys
    replay(Path(sys.argv[1]))

