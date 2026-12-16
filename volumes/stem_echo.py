"""Read the old deformation before the imagined branches write a new episode."""
import numpy as np
from .oriented import Tissue


class Echo:
    def __init__(self,board,state=None):
        self.tissue=Tissue(board,state)

    def read(self,cue):
        a,b=self.tissue.recall(cue["history"],cue["action"])
        return ((a-b)*self.tissue.s["gain"]/2).tolist()

    def write(self,cue,faces):
        self.tissue.write(cue["history"],[cue["action"]],[faces])
