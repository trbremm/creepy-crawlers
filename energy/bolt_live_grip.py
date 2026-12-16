"""Paired live placement test on the standard supported-wrap/free-release arm."""
import json
import math
import subprocess
from fractions import Fraction

import numpy as np
import torch

from bolt_touch_placement import RESULTS, ROOT, budget, bend
from volumes.engine import Compiler
import tentcomb
import tentfeel as feel


class Capacitors:
    """Execute the fixed scalar BOLT schedule, vectorized across independent skin patches."""
    def __init__(self, program):
        self.program = program
        ops = dict(add=np.add, mul=np.multiply, half=np.negative, clip=lambda x, lim: np.clip(x, -lim, lim),
                   select=np.where, copy=lambda x: x)
        self.steps = [(dest, ops[op], [(i, delay, float(Fraction(v)) if not isinstance(v, bool) else v)
                                       for i, delay, v in args]) for dest, op, args in program["steps"]]
        self.previous = None

    def step(self, current):
        p = self.program
        values = [None] * len(p["names"])
        values[p["inputs"]["current"][0]] = current
        values[p["inputs"]["drain"][0]] = False
        for dest, fn, args in self.steps:
            values[dest] = fn(*(initial if i < 0 or (delay and self.previous is None)
                                else self.previous[i] if delay else values[i] for i, delay, initial in args))
        self.previous = values
        return values[p["outputs"]["charge"][0]]

    def pay(self, demand):
        available = self.step(.05)
        return available - self.step(-demand)


class LiveGrip:
    def __init__(self, program, skin, net, history, site):
        self.store = Capacitors(program)
        self.skin = skin
        centers, self.x, depth, _ = budget.drum.K.cells(budget.SPACING)
        self.segment = (depth / feel.SL).astype(int)
        self.along = depth - self.segment * feel.SL
        demand = np.zeros(len(centers))
        for value in history:
            demand[site] = value
            self.store.pay(demand)
        self.unit = float(skin.qs(torch.tensor([[[math.log1p(5)]*4 + [0.]*4]]))[0].item())
        self.cell = bend.RingCell(net, lambda t: self.field)
        self.bends = []

    def __call__(self, world, own, points, tick):
        # Carry the trained skin's eight pressure points per patch with each rigid segment.
        axis = np.diff(points, axis=0)/feel.SL
        normal = np.stack([-axis[:, 1], axis[:, 0]], axis=1)
        pos = points[self.segment] + axis[self.segment]*self.along[..., None] + normal[self.segment]*self.x[..., None]
        # All fixtures are the standard round cylinder. Evaluate its full 3D local SDF.
        xyz = np.stack([pos[..., 0], np.zeros_like(self.x), pos[..., 1]], axis=-1)
        data, model = world.T.d, world.T.m
        local = (xyz-data.geom_xpos[world.og]) @ data.geom_xmat[world.og].reshape(3, 3)
        radius, half_length = model.geom_size[world.og, :2]
        radial = np.linalg.norm(local[..., :2], axis=-1)-radius
        axial = np.abs(local[..., 2])-half_length
        penetration = np.maximum(0, -np.maximum(radial, axial))
        pressure = np.log1p(1000*penetration).reshape(1, len(pos), 8)
        q, side = self.skin.qs(torch.from_numpy(pressure).float())
        paid = self.store.pay(q.numpy()/self.unit)
        field = self.skin.field(torch.as_tensor(paid*self.unit).float(), side, budget.SPACING)
        self.field = budget.drum.K.to_segments(field.numpy(), budget.SPACING, feel.N)[0]
        action = self.cell(world, own, points, tick)
        self.bends.append(action[:feel.N]-action[feel.N:])
        return action


@torch.no_grad()
def main():
    tentcomb.set_n(16)
    assert feel.TA == 1 and feel.TB == 2
    descriptor = json.loads(subprocess.check_output(["git", "show", "ec340eed:volumes/examples/capacitor.json"], cwd=ROOT))
    descriptor["entry"] = "capacitor"
    program = Compiler(descriptor).build(dict(capacity=2, retain=1, initial_charge=2))
    histories = json.loads((RESULTS/"relay_local_20261211.json").read_text())["histories"]
    cases = json.loads((RESULTS/"bolt_touch_placement_20261211.json").read_text())
    rows = []
    for case in cases:
        seed, name = case["seed"], case["history"]
        skin = budget.drum.load(seed)
        net = bend.Net()
        net.load_state_dict(torch.load(ROOT/"walk/runs"/f"tfield_bend_{seed}_es_2_best.pt", weights_only=True))
        check = Capacitors(program)
        for value in histories[name]:
            check.pay(np.array([value, 0.]))
        assert np.allclose(check.pay(np.ones(2)), [case["conditioned_grant"], 1.], atol=1e-10, rtol=0)
        for site in (24, 48):
            along_arm = (site+.5)*budget.SPACING/feel.SL
            for radius in (.06, .10):
                obj = dict(seg=int(along_arm), along=along_arm%1, side=1, shape=0, size=radius, rot=0)
                outcomes, commands = [], []
                for earlier in (24, 48):
                    controller = LiveGrip(program, skin, net, histories[name], earlier)
                    outcomes.append(feel.episode(obj, controller))
                    commands.append(np.stack(controller.bends))
                diff = np.abs(commands[0]-commands[1])
                rows.append(dict(seed=seed, history=name, object_cell=site, radius=radius,
                                 earlier24=outcomes[0], earlier48=outcomes[1],
                                 max_bend_delta=float(diff.max()), first_bend_delta=float(diff[0].max())))
    (RESULTS/"bolt_live_grip_20261211.json").write_text(json.dumps(rows, indent=2, allow_nan=False)+"\n")
    print(len(rows), "pairs")


if __name__ == "__main__":
    torch.set_num_threads(1)
    main()
