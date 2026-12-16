"""Receptive geometry only. Same oriented write law and 48-site projection."""
import numpy as np
from .oriented import Tissue


class Receptive(Tissue):
    def __init__(self,board,mode,widths):
        super().__init__(board)
        self.local = mode=="local"
        self.wave *= np.resize(widths,len(self.wave))[:,None]
        if self.local:
            # One contact sees a single neighbourhood. Center on quiescence.
            mid=len(self.wave)//2
            self.wave[:mid,-2:]=0
            self.wave[mid:,:-2]=0

    def key(self,history,action):
        if not self.local:
            return super().key(history,action)
        x=np.r_[np.arcsinh(np.ravel(history)/self.s["width"]),2*np.array(action)/self.drive]
        y=np.cos(self.wave@x+self.phase)-np.cos(self.phase)
        for group in np.split(y,2):
            group /= max(np.linalg.norm(group),1e-10)
        return y
