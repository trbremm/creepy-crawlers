"""Portable two-board composition. The adapter runs between steps on the same tick."""
from .artifacts import build
from .engine import require
from .portable import FieldRunner
from .tensor_ir import original


class RelayFly:
    def __init__(self, *, axis):
        require(axis in ("x", "y"), "Choose a local fly axis for the dip")
        self.axis = axis
        relay, fly = [build(original(task))["payload"] for task in ("relay", "fly")]
        self.part_ids = (relay["part_sha256"], fly["part_sha256"])
        self.relay = FieldRunner(relay["board"])
        self.fly = FieldRunner(fly["board"])
        require(self.relay.program["outputs"]["first"][1] == "dip64" and
                self.fly.program["inputs"]["eye"][1] == "arrow64", "Incompatible adapter")
        self.external = set(self.fly.program["inputs"]) - {"eye"}

    def reset(self):
        self.relay.reset()
        self.fly.reset()

    def step(self, signal, drives):
        from .portable import arrow
        require(drives.keys() == self.external, "Supply every fly drive except eye")
        inputs = {k: arrow(v, k) for k, v in drives.items()}
        dip = self.relay.step({"signal": signal})["first"]
        inputs["eye"] = (dip, 0.) if self.axis == "x" else (0., dip)
        return self.fly.step(inputs)
