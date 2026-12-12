"""Standard-library CPU runner for the fly field adder and dip relay."""
import math

from .engine import require


def arrow(v, label):
    require(isinstance(v, (list, tuple)) and len(v) == 2 and
            all(type(x) in (float, int) and math.isfinite(x) for x in v),
            f"{label}: expected two finite numbers")
    return tuple(v)


def vector(value, type_, label):
    if type_ == "dip64":
        return arrow([value,0.],label)
    require(type_ == "arrow64", f"Unsupported field port {type_}")
    return arrow(value,label)


class FieldRunner:
    """One independent recurrent state per cell, one bounded delay ring per board."""

    def __init__(self, board):
        part = board["part"]
        p = self.program = board["program"]
        require(board["format"] == "field-board-v1" and part["kernel"] in ("fly_field_adder","shelf_relay"),
                "Unsupported field kernel or board format")
        self.dip = part["kernel"]=="shelf_relay"
        for _,kind in (*p["inputs"].values(), *p["outputs"].values()):
            require(kind==("dip64" if self.dip else "arrow64"),"Field port type mismatch")
        require(p["version"] == 1 and p["depth"] >= 1, "Unsupported field schedule")
        self.w = w = part["weights"]
        self.alpha = part["alpha"]
        n = w["n"]
        self.fields = [j for j in range(n) if w["isf"][j]]
        self.cells = [j for j in range(n) if not w["isf"][j]]
        self.readout = [j for j in range(n) if w["sl"][j] == 1]
        self.links = [[] for _ in range(n)]
        sparse = w["W"]
        for i,j,gain in zip(sparse["i"], sparse["j"], sparse["w"], strict=True):
            require(0 <= i < n and 0 <= j < n, "Invalid weight index")
            if not w["isf"][i]:
                self.links[i].append((j, gain))
        for _, op, args in p["steps"]:
            require(op in ("copy",part["kernel"]) and len(args)==(1 if op=="copy" or self.dip else 2),
                    f"Invalid field operation {op}")
            require(all(0 <= d < p["depth"] and init=="0" for _,d,init in args),
                    "Expected bounded delays and zero arrow initialization")
        self.reset()

    def reset(self):
        p = self.program
        self.tick = 0
        self.states = {dest:[0.0]*self.w["n"] for dest,op,_ in p["steps"] if op!="copy"}
        self.history = [[None]*len(p["names"]) for _ in range(p["depth"])]

    def _cell(self, dest, x, y=None):
        w, a, old = self.w, self.alpha, self.states[dest]
        new = [0.0]*len(old)
        for k in self.fields:
            u = w["fa"][k]
            new[k] = x[0]*u[0]+x[1]*u[1]
            if y is not None:
                v = w["fb"][k]
                new[k] = new[k]+y[0]*v[0]+y[1]*v[1]
        for k in self.cells:
            drive = sum(weight*old[j] for j,weight in self.links[k])
            new[k] = (1-a)*old[k]+a*math.tanh(w["A"][k]*old[k]+drive+w["base"][k])
        self.states[dest] = new
        out = tuple(sum(new[k]*w["rd"][k][axis] for k in self.readout) for axis in (0,1))
        return (out[0],0.) if self.dip else out

    def step(self, inputs):
        p, t = self.program, self.tick
        require(inputs.keys()==p["inputs"].keys(), "Input ports do not match field board")
        now = self.history[t % len(self.history)]
        for name,(slot,kind) in p["inputs"].items():
            now[slot] = vector(inputs[name], kind, name)
        for dest,op,links in p["steps"]:
            args = [(0.,0.) if slot < 0 or t < delay else self.history[(t-delay)%len(self.history)][slot]
                    for slot,delay,_ in links]
            now[dest] = args[0] if op=="copy" else self._cell(dest,*args)
        self.tick += 1
        return {key:now[slot][0] if self.dip else list(now[slot]) for key,(slot,_) in p["outputs"].items()}
