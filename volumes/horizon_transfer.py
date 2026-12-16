"""Keep the oriented write, read and pulse. Restrict receptive support only."""
import numpy as np
from .oriented import Tissue, Oriented


class Window(Tissue):
    def __init__(self, board, state=None):
        super().__init__(board, state)
        starts = np.arange(len(self.wave))[:,None] % 6
        mask = (np.arange(6) - starts) % 6 < self.s["window"]
        self.wave[:,:12] *= mask.repeat(2,axis=1)


class Rolling(Oriented):
    def __init__(self, board, state=None):
        super().__init__(board, state)
        self.tissue = Window(board, state and state["tissue"])
