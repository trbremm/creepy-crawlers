"""One overdamped spring cloud per FieldRunner. Time is in seconds."""
import math
import numpy as np
from .portable import FieldRunner


def norm(v):
    return np.linalg.norm(v, axis=-1)


class Tissue(FieldRunner):
    def __init__(self, board):
        super().__init__(board)
        if len(self.states) != 1 or self.program["depth"] != 1:
            raise ValueError("Expected one volume")
        self.g = board["geometry"]
        self.p = board["material"]
        self.origin = np.array(self.g["xyz"])
        self.xyz = self.origin.copy()
        self.c = np.zeros(len(self.origin))
        self.base = np.zeros((len(self.cells), len(self.c)))
        for row,k in enumerate(self.cells):
            for j,w in self.links[k]:
                self.base[row,j] = w
        self.initial = self.spatial_kernel()
        self.error = float(np.max(abs(self.base-self.initial)))
        if not self.error < 1e-5:
            raise ValueError(f"Geometry mismatch {self.error}")
        # Undirected material bonds join each interior point to its closest
        # neighbours and two anchors on each port. Never depend on handedness.
        distance = norm(self.xyz[:,None]-self.xyz)
        edges = set()
        for i in self.cells:
            for group,count in ((self.cells,5),(self.fields[:16],2),(self.fields[16:],2)):
                for j in sorted((j for j in group if j != i), key=lambda j: distance[i,j])[:count]:
                    edges.add(tuple(sorted((i,j))))
        self.i,self.j = np.array(sorted(edges)).T
        self.original = distance[self.i,self.j]
        self.rest = self.original.copy()
        self.degree = np.bincount(np.concatenate((self.i,self.j)), minlength=len(self.c)).max()

    def spatial_kernel(self):
        # Same radial and oriented terms as CloudStrip, including pairs
        # that enter reach during deformation. Outer port bases stay fixed.
        g = self.g
        v = self.xyz[None,:,:]-self.xyz[self.cells,None,:]
        d = np.sqrt((v*v).sum(axis=2)+1e-9)
        window = np.maximum(1-(d/g["reach"])**2, 0)**2
        radial = window[:,:,None]*np.exp(-((d[:,:,None]-g["centres"])/g["width"])**2)
        b, a = (np.asarray(g[k])[self.cells,None,:] for k in ("B","G"))
        w = ((radial*b).sum(2)+(radial*a).sum(2)*v[:,:,2]/d)/g["density"]
        w[np.arange(len(self.cells)),self.cells] = 0
        return w

    def couple(self, frozen=False):
        # Preserve the exported rounding at rest.
        self.matrix = self.base if frozen else self.base+(self.spatial_kernel()-self.initial)
        for k,row in zip(self.cells,self.matrix,strict=True):
            self.links[k] = [(j,v) for j,v in enumerate(row.tolist()) if v]

    def relax(self, seconds, source=None, step=.02):
        if not 0 < seconds <= 10 or not 0 < step <= .02:
            raise ValueError("Invalid material interval")
        n = math.ceil(seconds/step)
        h = seconds/n
        i,j,p = self.i,self.j,self.p
        for _ in range(n):
            flux = p["diffusion"]*(self.c[j]-self.c[i])/self.degree
            change = -p["clearance"]*self.c
            np.add.at(change,i,flux)
            np.add.at(change,j,-flux)
            if source is not None:
                change += source*(1-self.c)
            self.c += h*change
            delta = self.xyz[j]-self.xyz[i]
            length = norm(delta)
            if not np.all(length > .25*self.original) or not np.all((0<=self.c)&(self.c<=1)):
                raise ArithmeticError("Unstable material")
            target = self.rest*(1-p["contraction"]*(self.c[i]+self.c[j])/2)
            pull = (1-target/length)[:,None]*delta
            force = 3*(self.origin-self.xyz)
            np.add.at(force,i,2*pull)
            np.add.at(force,j,-2*pull)
            self.xyz[self.cells] += h*force[self.cells]

    def sample(self, travel, seconds, probe=(0,0), frozen=False, release=True):
        self.couple(frozen)
        result = self.step(dict(travel=travel,probe=probe))["response"]
        # Positive local activity on the sensory ring secretes transmitter.
        source = np.zeros_like(self.c)
        active = next(iter(self.states.values()))
        source[self.fields] = 12*np.clip(np.asarray(active)[self.fields],0,1)
        self.relax(seconds,source if release else None)
        return result

    def snapshot(self):
        return dict(xyz=self.xyz.tolist(), rest=self.rest.tolist(), c=self.c.tolist(),
                    tick=self.tick, state=next(iter(self.states.values())), history=self.history)

    def resume(self, saved):
        self.xyz[:] = saved["xyz"]
        self.rest[:] = saved["rest"]
        self.c[:] = saved["c"]
        self.tick = saved["tick"]
        self.states[next(iter(self.states))] = list(saved["state"])
        self.history = [list(row) for row in saved["history"]]
        self.couple()

    def pulse(self, site):
        # One externally timed, spatially restricted modulator dose.
        i,j = self.i,self.j
        midpoint = (self.xyz[i]+self.xyz[j])/2
        dose = np.maximum(0, 1-(norm(midpoint-site)/.85)**2)**2
        strain = norm(self.xyz[i]-self.xyz[j])/self.rest-1
        excess = np.sign(strain)*np.maximum(0,abs(strain)-self.p["yield_strain"])
        self.rest *= 1+self.p["plasticity"]*dose*excess
        self.rest = np.clip(self.rest,.94*self.original,1.06*self.original)
        return dict(strain=float(norm(strain)), dose=float(norm(dose)),
                    retained=float(norm(self.rest-self.original)))

    def implant(self, rest):
        # Cold start from resting lengths alone.
        self.reset()
        self.xyz[:] = self.origin
        self.c.fill(0)
        self.rest[:] = rest
        self.relax(6)
        self.couple()
