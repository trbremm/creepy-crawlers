"""The observer and original volume share a contact basis. No event list."""
import numpy as np
from .recollection import Recollection


class Loop(Recollection):
    def __init__(self,board):
        super().__init__(board)
        self.scale=board["reciprocal"]["scale"]
        self.wave=np.zeros(2)

    def transplant(self,other):
        self.source.tissue.rest[:]=other.source.tissue.rest
        self.observer.sheet.rest[:]=other.observer.sheet.rest

    def launch(self):
        sheet=self.observer.sheet
        # The same single nonspecific input for every history.
        self.wave=self.observer.inspect(dict(history=np.zeros((sheet.s["fingers"],2)),
                                             action=np.zeros(2)))[1]

    def step(self,cut=False):
        sheet=self.observer.sheet
        source=self.source.tissue
        pressure=sheet.axis@self.wave
        face=sheet.rest[0]-sheet.rest[1]
        excitation=np.einsum("ij,j->i",face,pressure)*(2/len(pressure))
        if cut:excitation.fill(0)
        # Smooth divisive saturation with a finite gain at zero.
        key=excitation/np.hypot(self.scale**2,np.linalg.norm(excitation))
        odd=np.einsum("i,ij->j",key,source.rest[1])
        self.wave=odd@source.axis*(2*source.s["gain"]/len(odd))
        return self.wave.copy()
