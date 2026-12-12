"""Paired live placement test on the standard supported-wrap/free-release arm."""
import json
import math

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


class LiveSensor:
    def __init__(self, program, skin, history, site):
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

    def sense(self, world, points):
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
        return q.numpy()/self.unit, side

    def field(self, world, points):
        demand, side = self.sense(world, points)
        paid = self.store.pay(demand)
        field = self.skin.field(torch.as_tensor(paid*self.unit).float(), side, budget.SPACING)
        return budget.drum.K.to_segments(field.numpy(), budget.SPACING, feel.N)[0]

# Selected before this replay from the prior bolt_live_grip_controls_20261211.json.
FIXTURES = [(1, 24, .06), (1, 24, .10), (1, 48, .10), (2, 24, .06),
            (2, 24, .10), (3, 24, .06), (3, 24, .10)]


def episode(obj, net, sensor, switch, at_release=None):
    steady = bend.field_spot(feel.N, obj)
    field = steady
    cell = bend.RingCell(net, lambda tick: field)
    release = int(feel.TA/feel.DTT)
    trace = []
    def control(world, own, points, tick):
        nonlocal field
        if at_release is not None and tick == release:
            at_release(world, points, cell)
        if switch and tick >= release:
            field = sensor.field(world, points)
        action = cell(world, own, points, tick)
        if tick >= release-1:
            trace.append(dict(tick=tick-release, contacts=sorted(world.contacts()),
                              drop=float(world.obj0[1]-world.T.d.xpos[world.ob, 2]),
                              field=field[:, 0].tolist(),
                              bend=(action[:feel.N]-action[feel.N:]).tolist()))
        return action
    return dict(outcome=feel.episode(obj, control), trace=trace)


@torch.no_grad()
def main():
    tentcomb.set_n(16)
    assert (feel.TA, feel.TB, feel.DTT) == (1, 2, .02)
    descriptor = json.loads((ROOT/"volumes/examples/capacitor.json").read_text())
    descriptor["entry"] = "capacitor"
    program = Compiler(descriptor).build(dict(capacity=2, retain=1, initial_charge=2))
    archive = json.loads((RESULTS/"relay_local_20261211.json").read_text())["histories"]
    cases = json.loads((RESULTS/"bolt_touch_placement_20261211.json").read_text())
    records = []
    for seed, site, radius in FIXTURES:
        z = (site+.5)*budget.SPACING/feel.SL
        obj = dict(seg=int(z), along=z%1, side=1, shape=0, size=radius, rot=0)
        skin = budget.drum.load(seed)
        net = bend.Net()
        net.load_state_dict(torch.load(ROOT/"walk/runs"/f"tfield_bend_{seed}_es_2_best.pt", weights_only=True))
        steady = episode(obj, net, None, False)
        assert steady["outcome"]["held"]
        def switched(history, earlier):
            run = episode(obj, net, LiveSensor(program, skin, history, earlier), True)
            assert run["trace"][0] == steady["trace"][0]
            for key in ("drop", "contacts"):
                assert run["trace"][1][key] == steady["trace"][1][key]
            return run
        fresh = switched([], site)
        swaps = []
        if fresh["outcome"]["held"]:
            for case in cases:
                if case["seed"] == seed:
                    name = case["history"]
                    swaps.append(dict(history=name, earlier24=switched(archive[name], 24),
                                      earlier48=switched(archive[name], 48)))
        records.append(dict(seed=seed, site=site, radius=radius, steady=steady, fresh=fresh, swaps=swaps))
    # Preserve the traces at full precision in a compressed, reproducible artifact.
    import gzip
    payload = json.dumps(records, separators=(",", ":"), allow_nan=False).encode()
    (RESULTS/"bolt_release.json.gz").write_bytes(gzip.compress(payload, mtime=0))
    for r in records:
        print(r["seed"], r["site"], r["radius"], r["fresh"]["outcome"], len(r["swaps"]))


if __name__ == "__main__":
    torch.set_num_threads(1)
    main()
