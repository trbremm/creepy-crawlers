"""Deformable contacts to a second, smaller mechanical layer on the existing nodes."""
import torch
from .opponent import Sheet


class Bridges(Sheet):
    def __init__(self,board,K,F,shape,seed,device):
        super().__init__(K,F,shape,seed,device)
        xyz=torch.tensor(board["geometry"]["xyz"])
        self.tap=int((xyz-xyz.mean(0)).norm(dim=1).argmin())
        incidence=torch.zeros((len(K),len(xyz)))
        for k,(i,j,_) in enumerate(board['bonds']):
            incidence[k,i]=incidence[k,j]=1
        adjacency=incidence.T@incidence
        adjacency.fill_diagonal_(0)
        self.mesh=(adjacency/adjacency.sum(1,keepdim=True).clamp(min=1)).T.contiguous().to(device)
        # No spring can bypass the mesh to reach the central tap.
        incidence[:,self.tap]=0
        self.attach=(incidence/incidence.sum(0).clamp(min=1)).to(device)
        self.gap=.25+.25*self.random()
        self.flow=True
        self.mature=None
        self.counts=[]

    def reset(self):
        super().reset()
        self.pressure=None

    def deform(self,dose,plasticity):
        super().deform(dose,plasticity)
        self.mature=None
        self.counts.append((self.rest.abs()>self.gap).flatten(1).sum(1).tolist())

    def port(self,contacts,drive):
        # The same yielding law applies to all potential junctions. No connection
        # across an open gap. Compression or tension sets direction on contact.
        if self.mature is None or self.last is not contacts:
            self.mature=contacts.sign()*(contacts.abs()-self.gap).relu()/(1-self.gap)
            self.last=contacts
        injection=(self.strain*self.mature)@self.attach
        if self.pressure is None:self.pressure=torch.zeros_like(injection)
        flux=self.pressure@self.mesh if self.flow else 0
        self.pressure=.22*self.pressure+.53*flux+.25*injection
        return 3*drive*self.pressure[...,self.tap].mean((1,2))

