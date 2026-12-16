"""A phase-coded forecast enters a live hyperbolic router."""
import sys
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ribbon/tree"))
from plastic_tree import Hinges, Router, geometry, send, WAVES, N


class ForecastTree:
    def __init__(self, spec, plastic, saved=None):
        self.spec=spec
        self.model=Router()
        self.model.load_state_dict({k:torch.tensor(v) for k,v in spec["weights"].items()})
        self.model.radius.data.fill_(.8)
        self.h=Hinges(N-1,plastic)
        if saved:
            self.h.angle[:]=saved["angle"]
            self.h.rest[:]=saved["rest"]
        self.ring=np.exp(2j*np.pi*(np.arange(N)+.5)/N)

    def save(self):
        return dict(angle=self.h.angle.tolist(),rest=self.h.rest.tolist())

    @torch.no_grad()
    def step(self,forecast):
        z=complex(*forecast)
        address=int((np.angle(z)%(2*np.pi))*N/(2*np.pi))%N
        _,links=geometry(self.model,self.spec["placement"],self.h.angle)
        state=send(self.model,links,WAVES[address:address+1])[0,1:].numpy()
        leaves=state[-N:]
        # Local readout removes subthreshold activity. Never fill a lost route.
        arrow=abs(z)*np.dot(np.maximum(0,2*leaves-1),self.ring)
        self.h.step(state,self.spec["load"] if abs(z)>0 else 0)
        return dict(address=address,arrivals=np.flatnonzero(leaves>.5).tolist(),
                    signal=[float(arrow.real),float(arrow.imag)],rest=float(abs(self.h.rest).max()))
