"""Opposite surfaces share a learned reference shape. No sequence position input."""
import numpy as np
from .recall_chain import Chain


class Opposed(Chain):
    def __init__(self,board):
        super().__init__(board)
        self.seam=board["opposed"]
        self.bend=np.zeros_like(self.links)

    def transplant(self,other):
        super().transplant(other)
        self.links[:]=other.links
        self.bend[:]=getattr(other,"bend",0)

    def write_face(self,trace,key,normal):
        even=np.einsum("ij,j->i",self.links,trace)
        odd=np.einsum("ij,j->i",self.bend,trace)
        residual=key-(even+normal*odd)
        strain=(self.spec["rate"]/2)*np.outer(residual,trace)
        self.links+=strain
        self.bend+=normal*strain

    def project(self,trace,mode="overlap",sign=1):
        even=np.einsum("ij,j->i",self.links,trace)
        odd=sign*np.einsum("ij,j->i",self.bend,trace)
        taught=even+odd
        imagined=even-odd
        if mode=="overlap":
            half=self.spec["rate"]*self.seam["half_rate"]
            fraction=1/(1+(np.linalg.norm(taught)/half)**self.seam["power"])
        else:
            fraction={"taught":0.,"imagined":1.,"even":.5,"quarter":.25}[mode]
        return (1-fraction)*taught+fraction*imagined,float(fraction)

    def step(self,mode="overlap",sign=1):
        raw,fraction=self.project(self.trace,mode,sign)
        key=self.unit(raw)
        s=self.source.tissue
        odd=np.einsum("i,ij->j",key,s.rest[1])
        vector=odd@s.axis*(2*s.s["gain"]/len(odd))
        self.trace=self.pattern(key,vector)
        return key,vector,fraction
