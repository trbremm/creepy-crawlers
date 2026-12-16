"""Batch form of Chain. Unbound tails still oscillate but cannot touch tissue."""
import torch
from .opponent_bridge import Bridges


class Pool(Bridges):
    def __init__(self,c,K,F,seed,lengths,bend,cut,device):
        super().__init__(c.board,K,F,(1,1),seed,device)
        self.c=c
        self.lengths=torch.tensor(lengths,device=device,dtype=torch.long)
        self.cut=torch.tensor(cut,device=device)
        self.rest=torch.tensor(bend,dtype=torch.float32,device=device)[:,None,None,:]
        self.charge=torch.zeros_like(self.lengths,dtype=torch.float32)
        self.docks=torch.tensor(c.docks,device=device)
        near=torch.zeros((len(K)+1,len(K)+1),dtype=torch.bool)
        for i,j in c.near.items():
            near[i,j]=True
        self.near=near.to(device)
        self.bonds=self.near.clone()
        self.bonds.fill_diagonal_(True)
        self.bonds[-1,-1]=False
        self.rna=torch.zeros_like(self.rest.flatten(1))
        self.w=0
        self.jammed=torch.zeros_like(self.cut)
        self.refold()

    def refold(self):
        n=len(self.lengths)
        w=max(1,int(self.lengths.max()))
        if w>self.w:
            for name in ['displacement','momentum']:
                z=self.rna.new_zeros(n,w*2)
                if self.w:
                    z[:,w-self.w:w+self.w]=getattr(self,name)
                setattr(self,name,z)
            self.w=w
        w=self.w
        count=self.lengths
        mark=torch.arange(w,device=count.device)[None,None,:]<count[:,:,None]
        tip=self.docks.expand(n,2)
        strength=self.rest.flatten(1).abs()[:,None,:]
        used=torch.zeros((n,2,self.n),device=count.device,dtype=torch.bool)
        used.scatter_(2,tip[:,:,None],True)
        route=[]
        for k in range(w):
            valid=self.near[tip][...,:self.n] & ~used
            value,site=strength.expand(-1,2,-1).masked_fill(~valid,-1).max(2)
            used.scatter_(2,site[:,:,None],True)
            ready=mark[:,:,k] & (value>=0)
            tip=torch.where(ready,site,self.n)
            route.append(tip)
        arms=torch.stack(route,2)
        def chain(x):
            return torch.cat((x[:,0].flip(1),x[:,1]),1)
        self.sites=chain(arms)
        self.mask=chain(mark)
        self.tips=torch.cat((self.docks.expand(n,2).unsqueeze(2),arms),2).gather(2,count[:,:,None]).squeeze(2)
        self.jammed |= (self.tips==self.n).any(1)
        j=torch.arange(w*2,device=count.device)
        distance=(j[:,None]-j).abs()
        spine=(distance==1)&self.mask[:,:,None]&self.mask[:,None,:]
        seam=self.bonds[self.sites[:,:,None],self.sites[:,None,:]] & (distance>1)
        self.loops=seam.sum((1,2))//2
        self.spring=.12*(spine | (seam & ~self.cut[:,None,None]))
        self.degree=self.spring.sum(2)
        self.buffer=self.rna.new_zeros(n,self.n+1)

    def breathe(self):
        x=self.displacement
        coupling=torch.bmm(self.spring,x.unsqueeze(2)).squeeze(2)-self.degree*x
        field=self.strain.reshape(-1,self.n).expand(len(x),-1)
        drive=torch.nn.functional.pad(field,(0,1)).gather(1,self.sites)
        self.momentum.mul_(.89).add_(.16*(drive-x)+coupling)
        x.add_(self.momentum)
        self.buffer.zero_().scatter_add_(1,self.sites,x)
        self.rna=self.buffer[:,:-1].tanh()

    def yield_local(self,dose,growing):
        load=self.c.board['material']['plasticity']*(1+self.rna)*dose[:,None]*self.strain.reshape(-1,self.n)
        self.rest.flatten(1).add_(load).clamp_(-1,1)
        self.mature=None
        if growing:
            self.charge+=torch.nn.functional.pad(load,(0,1)).gather(1,self.tips)
            write=self.charge.abs()>=1
            if hasattr(self,'yoke'):
                write[self.yoke[0]]=False
            self.lengths+=write.long()
            self.charge.masked_fill_(write,0)
            if hasattr(self,'reset_group'):
                reset=write.any(1) & self.reset_group
                if hasattr(self,'yoke'):
                    reset[self.yoke[0]]=reset[self.yoke[1]]
                self.last_reset=reset
                self.resets+=reset.long()
                for t in (self.rest,self.charge,self.displacement,self.momentum,self.rna,self.pressure):
                    if t is not None:
                        t.masked_fill_(reset.view(-1,*([1]*(t.ndim-1))),0)
                if self.x.ndim==4:
                    for t in (self.x,self.v,self.fast,self.slow,self.strain):
                        t.masked_fill_(reset[:,None,None,None],0)
        self.refold()
        return []

