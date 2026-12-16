"""An innovation presses just the observed incident face of Horizon."""
import numpy as np
from .horizon_imagine import Futures


class Explorer(Futures):
    def correct(self,material,base,edit,face,innovation):
        if face not in (0,1) or self.s["retention"]!=1.:
            raise ValueError("Expected one observed face and no passive decay")
        h,u = self.cue(material,base,edit)
        # One pressure, two moments. The opposite view cancels identically.
        pressure = self.axis @ innovation
        normal = self.s["normals"][face]
        load = np.array([pressure,normal*pressure])/2
        self.active[:] = self.key(h,u)[None,:,None]*load[:,None,:]
        self.rest += self.s["yield_rate"]*self.active
        self.active.fill(0)
