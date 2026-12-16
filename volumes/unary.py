"""Identical damped resonators on a two-ended chain folded through the sheet."""
import torch
from .opponent_bridge import Bridges


class Chain(Bridges):
    def __init__(self, c, K, F, seed, modes, texts):
        super().__init__(c.board, K, F, (1,1), seed, 'cpu')
        self.c, self.modes, self.texts = c, modes, list(texts)
        n = len(modes)
        self.rest = self.rest[:1].repeat(n,1,1,1)
        self.charge = torch.zeros(n,2)
        self.rna = torch.zeros(n,len(K))
        self.perm = torch.arange(len(K))
        ids = torch.tensor(sorted(c.allowed))
        self.perm[ids] = ids[torch.randperm(len(ids),generator=torch.Generator().manual_seed(seed+401))]
        self.paths = [None]*n
        self.loops = [None]*n
        self.history = []
        self.state = [{} for _ in modes]
        self.refold()

    def refold(self):
        # Coordinates are disposable. No physical site or fold enters the text.
        lengths = [self.c.read(s) for s in self.texts]
        width = max(1,max(map(sum,lengths)))
        n = len(lengths)
        self.sites = torch.zeros(n,width,dtype=torch.long)
        self.mask = torch.zeros(n,width)
        self.spring = torch.zeros(n,width,width)
        self.displacement, self.momentum = torch.zeros_like(self.mask), torch.zeros_like(self.mask)
        for i, size in enumerate(lengths):
            docks = self.c.docks[::-1] if self.modes[i]=='swap' else self.c.docks
            bent = self.rest[i].flatten().abs().tolist()
            paths = []
            for dock, count in zip(docks,size):
                path = [dock]
                for _ in range(count):
                    free = [j for j in self.c.near[path[-1]] if j not in path]
                    if not free:
                        raise ValueError('strand jammed')
                    path.append(max(free,key=lambda j: bent[j]))
                paths.append(path)
            self.paths[i] = paths
            loci, seams = self.c.compile(paths)
            self.loops[i] = seams
            keys = sorted(loci)
            for u, key in enumerate(keys):
                self.sites[i,u] = loci[key]
                self.mask[i,u] = 1
                self.displacement[i,u], self.momentum[i,u] = self.state[i].get(key,(0.,0.))
                if u:
                    self.spring[i,u-1,u] = self.spring[i,u,u-1] = .12
            if self.modes[i] != 'cut':
                for a,b in seams:
                    u,v = keys.index(a),keys.index(b)
                    # First marks straddle the central joint, already coupled.
                    if abs(u-v)>1:
                        self.spring[i,u,v] = self.spring[i,v,u] = .12
            self.loops[i] = [(a,b) for a,b in seams if abs(keys.index(a)-keys.index(b))>1]
            self.state[i] = {key:(self.displacement[i,u], self.momentum[i,u]) for u,key in enumerate(keys)}
        self.degree = self.spring.sum(2)
        self.history.append([len(s) for s in self.loops])

    def breathe(self):
        # Preserve inertia by signed ordinal even when the chain changes shape.
        coupling = torch.bmm(self.spring,self.displacement.unsqueeze(2)).squeeze(2)-self.degree*self.displacement
        self.momentum.mul_(.89).add_(.16*(self.strain.flatten()[self.sites]*self.mask-self.displacement)+coupling)
        self.displacement.add_(self.momentum)
        self.rna.zero_().scatter_add_(1,self.sites,self.displacement)
        self.rna.tanh_()
        for i,m in enumerate(self.modes):
            if m == 'silent':
                self.rna[i].zero_()
            if m == 'permuted':
                self.rna[i] = self.rna[i,self.perm]

    def yield_local(self,dose,growing):
        load = self.compiler_gain() * dose[:,None] * self.strain.flatten()
        self.rest.flatten(1).add_(load).clamp_(-1,1)
        self.mature = None
        events = []
        if growing:
            for i in torch.where(dose>0)[0].tolist():
                for side, path in enumerate(self.paths[i]):
                    self.charge[i,side] += load[i,path[-1]]
                    q = float(self.charge[i,side])
                    if abs(q)>=1:
                        self.texts[i] = ('.'+self.texts[i] if side==0 else self.texts[i]+'.')
                        self.c.read(self.texts[i])
                        events.append((i,2*side-1,self.texts[i],q))
                        self.charge[i,side] = 0
        self.refold()
        return events

    def compiler_gain(self):
        return self.c.board['material']['plasticity']*(1+self.rna)

