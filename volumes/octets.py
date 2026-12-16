"""Serial one-tick joins between independent live spring clouds."""
from .material import Tissue


class Chain:
    def __init__(self, boards):
        if not boards:
            raise ValueError("Empty chain")
        self.tissues = [Tissue(board) for board in boards]
        self.outputs = [[0., 0.] for _ in boards]

    def step(self, signal, cut=None, *, frozen=False):
        inputs = [signal, *self.outputs[:-1]]
        if cut is not None:
            if not 0 < cut < len(inputs):
                raise ValueError("Cut must be an interior boundary")
            inputs[cut] = [0., 0.]
        self.outputs = [t.sample(x, .02, frozen=frozen, release=not frozen)
                        for t,x in zip(self.tissues, inputs, strict=True)]
        return self.outputs

    def snapshot(self):
        from copy import deepcopy
        return deepcopy(dict(outputs=self.outputs, tissues=[t.snapshot() for t in self.tissues]))

    def resume(self, saved):
        if len(saved["outputs"]) != len(self.tissues):
            raise ValueError("Wrong length")
        for t,state in zip(self.tissues, saved["tissues"], strict=True):
            t.resume(state)
        self.outputs = saved["outputs"]
