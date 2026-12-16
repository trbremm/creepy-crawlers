"""Two incident surfaces deform one associative tissue. No source bits or event IDs."""
import numpy as np
from .horizon import Present


class Tissue:
    def __init__(self, board, state=None):
        s = self.s = board["seam"]
        self.drive = board["volume"]["body"]["drive"]
        xyz = np.asarray(board["volume"]["geometry"]["xyz"])[:, :2]
        self.axis = xyz / np.maximum(np.linalg.norm(xyz,axis=1,keepdims=True),1e-12)
        rng = np.random.default_rng(s["founder"])
        n = s["contacts"]
        self.wave = rng.normal(size=(n, 2*s["fingers"]+2))*s.get("frequency",1)
        self.phase = rng.uniform(-np.pi,np.pi,n)
        self.rest = np.zeros((2, n, len(xyz)))
        self.active = np.zeros_like(self.rest)
        if state is not None:
            self.rest[:] = state["rest"]
            self.active[:] = state["active"]

    def save(self):
        return dict(rest=self.rest.tolist(), active=self.active.tolist())

    def key(self, history, action):
        sensory = np.arcsinh(np.ravel(history)/self.s["width"])
        motor = np.asarray(action)/self.drive
        x = np.cos(self.wave @ np.r_[sensory,2*motor]+self.phase)
        return x / np.linalg.norm(x)

    def write(self, history, actions, faces, normals=None):
        # Even displacement and signed bending moment at each receptive site.
        # Both faces receive identical local operations, with opposite normals.
        normals = self.s["normals"] if normals is None else normals
        self.rest *= self.s["retention"]
        self.active.fill(0)
        for action, pair in zip(actions, faces, strict=True):
            key = self.key(history,action)
            load = np.zeros((2,len(self.axis)))
            for normal, vector in zip(normals,pair,strict=True):
                pressure = self.axis @ vector
                load[0] += pressure/2
                load[1] += normal*pressure/2
            local = np.einsum("i,kij->kj",key,self.rest)
            self.active += key[None,:,None]*(load-local)[:,None,:]
        self.rest += self.s["yield_rate"]*self.active

    def recall(self, history, action, sign=1, material=None):
        field = self.rest if material is None else material
        even, odd = np.einsum("i,kij->kj",self.key(history,action),field)
        faces = np.array([even+sign*n*odd for n in self.s["normals"]])
        return faces @ self.axis*(2/len(self.axis))


def episode(board, frame, root):
    rows = {r["t"]:r for r in frame["history"]}
    start = frame["t"]-board["tree"]["period"]
    lag = 1+board["horizon"]["spans"][0]
    history = [rows[start-i]["acceleration"] for i in range(board["seam"]["fingers"])]
    branches = root["children"]
    felt = rows[start+lag]["acceleration"]
    return history, [b["action"] for b in branches], [[b["acceleration"],felt] for b in branches]


class Oriented(Present):
    def __init__(self, board, state=None):
        super().__init__(board,state)
        self.board = board
        self.tissue = Tissue(board,state and state["tissue"])

    def save(self):
        return dict(super().save(),tissue=self.tissue.save())

    def step(self, frame, signals, drive):
        start = str(frame["t"]-self.board["tree"]["period"])
        out = super().step(frame, signals, drive)
        if start in self.pending:
            self.tissue.write(*episode(self.board,frame,self.pending[start]))
        # Current sensation and the two newly proposed motors excite the old material.
        # Only the antisymmetric strain feeds the common stem.
        rows = frame["history"]
        history = [frame["current"]]+[r["acceleration"] for r in rows[-(self.tissue.s["fingers"]-1):][::-1]]
        views = [self.tissue.recall(history,b["action"]) for b in frame["roots"][1]["children"]]
        a,b = np.mean(views,axis=0)
        delta = self.tissue.s["gain"]*(a-b)/2
        base = np.array(out["pulse"])
        out["pulse"] = (base+delta).tolist()
        out["probes"] = dict(straight=base.tolist(), reversed=(base-delta).tolist(),
                             restored=out["pulse"])
        out["views"] = np.asarray(views).tolist()
        return out
