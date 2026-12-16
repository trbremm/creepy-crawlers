"""Two identical yielding fronts. Time and condition labels never enter this layer."""
import torch
from .opponent_bridge import Bridges


class Buds(Bridges):
    def __init__(self, compiler, K, F, seed, modes, arms):
        super().__init__(compiler.board, K, F, (1, 1), seed, 'cpu')
        self.compiler, self.modes, self.arms = compiler, modes, arms
        self.rest = self.rest[:1].repeat(len(modes), 1, 1, 1)
        self.rna = torch.zeros(len(modes), len(K))
        self.charge = torch.zeros(len(modes), 2, len(K))
        self.copies = torch.zeros_like(self.rna)
        self.fold = torch.zeros(len(modes), len(K), len(K))
        self.perm = torch.arange(len(K))
        ids = torch.tensor(sorted(compiler.allowed))
        self.perm[ids] = ids[torch.randperm(len(ids), generator=torch.Generator().manual_seed(seed+401))]
        for i in range(len(modes)):
            self.express(i)

    def express(self, i):
        loci, seams = self.compiler.compile(self.arms[i])
        if self.modes[i] == 'misplaced':
            loci = {k: int(self.perm[v]) for k, v in loci.items()}
        self.copies[i].zero_()
        self.fold[i].zero_()
        if self.modes[i] == 'silent':
            return
        for site in loci.values():
            self.copies[i, site] += 1
        if self.modes[i] != 'linear':
            for a, b in seams:
                x, y = loci[a], loci[b]
                self.fold[i, x, y] += 1
                self.fold[i, y, x] += 1
            self.fold[i] /= self.fold[i].sum(1, keepdim=True).clamp(min=1)

    def breathe(self):
        # Short-lived transcript. Shared junctions couple nonconsecutive loci.
        activity = self.strain.flatten().abs()
        neighbour = torch.bmm(self.fold, self.rna.unsqueeze(2)).squeeze(2)
        self.rna = .94*self.rna + .06*self.copies*activity + .035*(neighbour-self.rna)*self.fold.sum(2)

    def yield_local(self, dose, growing):
        gain = self.compiler.board['material']['plasticity']*(1+self.rna)
        load = gain*dose[:, None]*self.strain.flatten()
        self.rest.flatten(1).add_(load).clamp_(-1, 1)
        self.mature = None
        events = []
        if not growing:
            return events
        for i in torch.where(dose > 0)[0].tolist():
            if self.modes[i] == 'blocked':
                continue
            for side, arm in enumerate(self.arms[i]):
                free = [j for j in self.compiler.near[arm[-1]] if j not in arm]
                if not free:
                    continue
                q = self.charge[i, side]
                q[free] += load[i, free]
                peak, index = q[free].abs().max(0)
                if peak >= 1:
                    site = free[int(index)]
                    arm.append(site)
                    events.append((i, (2*side-1)*(len(arm)+3), site, float(q[site])))
                    q.zero_()
                    self.express(i)
        return events

