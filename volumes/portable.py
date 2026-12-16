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


KERNELS = ("fly_field_adder", "shelf_relay", "strip")


def kernel_ports(part):
    """Input types and output type of a field kernel (the two old names are fixed strips)."""
    if part["kernel"] == "strip":
        return list(part["inputs"]), part["output"]
    if part["kernel"] == "shelf_relay":
        return ["dip64"], "dip64"
    require(part["kernel"] == "fly_field_adder", "Unsupported field kernel")
    return ["arrow64", "arrow64"], "arrow64"


def kernel_layout(part):
    """Per point: the (input, u) pairs that write a field point, and the readout pair or None.

    The strip export stores one input per field point (fin, fu). The two older exports store
    fa (first input) and fb (second input) for every point and read slice 1; they map onto the
    same form in the same summation order, so their numbers do not change.
    """
    w = part["weights"]
    n = w["n"]
    if part["kernel"] == "strip":
        # A field point's value is its write; a cell point with a write (ribbon exports,
        # volumes/ribbon.py) adds it to its tanh drive on the same tick.
        writes = [[(w["fin"][k], tuple(w["fu"][k]))] if w["isf"][k] or w["fin"][k] >= 0 else []
                  for k in range(n)]
        out = part["out_slice"]
    else:
        two = part["kernel"] == "fly_field_adder"
        writes = [([(0, tuple(w["fa"][k]))] + ([(1, tuple(w["fb"][k]))] if two else [])) if w["isf"][k] else []
                  for k in range(n)]
        out = 1
    readout = [tuple(w["rd"][k]) if w["sl"][k] == out else None for k in range(n)]
    return writes, readout


class FieldRunner:
    """One independent recurrent state per cell, one bounded delay ring per board."""

    def __init__(self, board):
        part = board["part"]
        p = self.program = board["program"]
        require(board["format"] == "field-board-v1" and part["kernel"] in KERNELS,
                "Unsupported field kernel or board format")
        self.kernel = part["kernel"]
        self.part = part
        self.in_types, self.out_type = kernel_ports(part)
        self.dip = self.out_type == "dip64"
        for _, kind in p["outputs"].values():
            require(kind == self.out_type, "Field port type mismatch")
        for _, kind in p["inputs"].values():
            require(kind in self.in_types or kind == self.out_type, "Field port type mismatch")
        require(p["version"] == 1 and p["depth"] >= 1, "Unsupported field schedule")
        self.w = w = part["weights"]
        self.alpha = part["alpha"]
        n = w["n"]
        self.writes, readout = kernel_layout(part)
        self.fields = [j for j in range(n) if w["isf"][j]]
        self.cells = [j for j in range(n) if not w["isf"][j]]
        self.readout = [(j, r) for j, r in enumerate(readout) if r is not None]
        self.rc = tuple(float(x) for x in w.get("rc", (0., 0.)))   # readout constant (ribbon exports)
        require(len(self.rc) == 2, "Expected a readout constant pair")
        self.links = [[] for _ in range(n)]
        sparse = w["W"]
        for i,j,gain in zip(sparse["i"], sparse["j"], sparse["w"], strict=True):
            require(0 <= i < n and 0 <= j < n, "Invalid weight index")
            if not w["isf"][i]:
                self.links[i].append((j, gain))
        for _, op, args in p["steps"]:
            require(op in ("copy", self.kernel) and len(args) == (1 if op == "copy" else len(self.in_types)),
                    f"Invalid field operation {op}")
            require(all(0 <= d < p["depth"] and init=="0" for _,d,init in args),
                    "Expected bounded delays and zero arrow initialization")
        self.reset()

    def reset(self):
        p = self.program
        self.tick = 0
        self.states = {dest:[0.0]*self.w["n"] for dest,op,_ in p["steps"] if op!="copy"}
        self.history = [[None]*len(p["names"]) for _ in range(p["depth"])]

    def _cell(self, dest, *drives):
        w, a, old = self.w, self.alpha, self.states[dest]
        new = [0.0]*len(old)
        for k in self.fields:
            value = 0
            for i, u in self.writes[k]:
                x = drives[i]
                value = value+x[0]*u[0]+x[1]*u[1]
            new[k] = value
        for k in self.cells:
            direct = 0.
            for i, u in self.writes[k]:
                x = drives[i]
                direct = direct+x[0]*u[0]+x[1]*u[1]
            drive = sum((weight*old[j] for j,weight in self.links[k]), direct)
            new[k] = (1-a)*old[k]+a*math.tanh(w["A"][k]*old[k]+drive+w["base"][k])
        self.states[dest] = new
        out = tuple(sum((new[k]*r[axis] for k, r in self.readout), self.rc[axis]) for axis in (0,1))
        return (out[0],0.) if self.dip else out

    def tap(self, slice_, dest=None):
        """The arrow a further out slice of this part reads on the current state (a multi-output part's
        other outputs; same summation order as the main readout)."""
        w = self.w
        require(slice_ in self.part.get("out_slices", ()), f"Slice {slice_} is not an out slice of this part")
        dest = next(iter(self.states)) if dest is None else dest
        h = self.states[dest]
        out = tuple(sum(h[k]*w["rd"][k][axis] for k in range(w["n"]) if w["sl"][k] == slice_) for axis in (0, 1))
        return (out[0], 0.) if self.dip else out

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
        return {key:now[slot][0] if kind == "dip64" else list(now[slot]) for key,(slot,kind) in p["outputs"].items()}
