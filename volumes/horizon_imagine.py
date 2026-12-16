"""The two faces carry expected changes for the contender and founder."""
import numpy as np
from .oriented import Tissue


class Futures(Tissue):
    def __init__(self,board,count,rest=None):
        super().__init__(board)
        self.count = count
        self.cfg = board["explorer"]
        if rest is not None:
            self.rest[:] = rest

    def cue(self,material,base,edit):
        # Six material positions, four measured errors and two signed gaps.
        # Units are mm/s². Tissue.key applies asinh and motor normalization.
        profile = np.r_[base.ravel(),base[0]-base[1]]/10
        sensory = np.r_[np.eye(6)[material]*self.cfg["material_scale"],
                        profile*self.cfg["capability_scale"]]
        angle = 2*np.pi*(edit-1)/self.count
        action = self.drive*.5*self.cfg["operation_radius"]*np.array([np.cos(angle),np.sin(angle)])
        return self.s["width"]*sensory.reshape(6,2),action

    def experience(self,material,base,edit,after):
        h,u = self.cue(material,base,edit)
        self.write(h,[u],[after-base])

    def imagine(self,material,base,edit):
        h,u = self.cue(material,base,edit)
        return self.recall(h,u)
