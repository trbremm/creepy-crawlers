"""The fixed host and its physical docks are shared. Only two runs of dots vary."""
import numpy as np
from .tips import Compiler


class Unary(Compiler):
    def __init__(self, faces):
        super().__init__(faces)
        xyz = np.asarray(self.board['geometry']['xyz'])
        self.centres = np.array([(xyz[a]+xyz[b])/2 for a,b,_ in self.board['bonds']])
        mid = xyz.mean(0)
        origin = min((i for i in sorted(self.allowed) if len(self.near[i]) >= 2),
                     key=lambda i: np.linalg.norm(self.centres[i]-mid))
        # Two sockets on opposite ends of one central spring, same rule at each.
        ends = self.board['bonds'][origin][:2]
        self.docks = [min((j for j in self.near[origin] if end in self.board['bonds'][j][:2]),
                          key=lambda j: np.linalg.norm(self.centres[j]-mid)) for end in ends]
        assert self.docks[0] != self.docks[1]

    def read(self, text):
        if type(text) is not str or text.count('|') != 1 or set(text)-set('.|'):
            raise ValueError('only dots and one fixed origin')
        arms = text.split('|')
        if any(len(a) >= len(self.allowed) for a in arms):
            raise ValueError('too long for this host')
        return [len(a) for a in arms]

    def write(self, lengths):
        text = '|'.join('.'*n for n in lengths)
        if self.read(text) != list(lengths):
            raise ValueError('invalid strand')
        return text

