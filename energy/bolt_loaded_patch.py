"""Move one archived conditioning history between loaded and quiet skin on a wrapped grip."""
from copy import deepcopy
import gzip
import hashlib
import json

import mujoco
import numpy as np
import torch

from bolt_release import RESULTS, ROOT, Compiler, LiveSensor, bend, budget, episode, feel, tentcomb


def release_snapshot(world, cell):
    spec = mujoco.mjtState.mjSTATE_INTEGRATION
    model, data = world.T.m, world.T.d
    state = np.empty(mujoco.mj_stateSize(model, spec))
    mujoco.mj_getState(model, data, state, spec)
    return hashlib.sha256(state.tobytes() + cell.up.numpy().tobytes() + cell.down.numpy().tobytes()).hexdigest()


def run(obj, net, sensor):
    observation = {}
    def observe(world, points, cell):
        demand, _ = sensor.sense(world, points)
        observation.update(state=release_snapshot(world, cell), demand=demand.copy(),
                           grant=deepcopy(sensor.store).pay(demand))
    result = episode(obj, net, sensor, True, at_release=observe)
    return result, observation


@torch.no_grad()
def main():
    tentcomb.set_n(16)
    assert (feel.TA, feel.TB, feel.DTT) == (1, 2, .02)
    descriptor = json.loads((ROOT/"volumes/examples/capacitor.json").read_text())
    descriptor["entry"] = "capacitor"
    program = Compiler(descriptor).build(dict(capacity=2, retain=1, initial_charge=2))
    histories = json.loads((RESULTS/"relay_local_20261211.json").read_text())["histories"]
    with gzip.open(RESULTS/"bolt_release.json.gz") as stream:
        viable = [r for r in json.load(stream) if r["fresh"]["outcome"]["held"]]
    records = []
    for r in viable:
        seed, site = r["seed"], r["site"]
        z = (site+.5)*budget.SPACING/feel.SL
        obj = dict(seg=int(z), along=z%1, side=1, shape=0, size=r["radius"], rot=0)
        skin = budget.drum.load(seed)
        net = bend.Net()
        net.load_state_dict(torch.load(ROOT/"walk/runs"/f"tfield_bend_{seed}_es_2_best.pt", weights_only=True))
        baseline, snap = run(obj, net, LiveSensor(program, skin, [], site))
        assert baseline == r["fresh"]
        demand = snap["demand"].ravel()
        loaded = int(demand.argmax())
        quiet = int(np.flatnonzero(demand == 0)[0])
        assert demand[loaded] > 0
        pairs = []
        for previous in r["swaps"]:
            name = previous["history"]
            arms = []
            for patch in (loaded, quiet):
                outcome, observed = run(obj, net, LiveSensor(program, skin, histories[name], patch))
                assert observed["state"] == snap["state"]
                np.testing.assert_array_equal(observed["demand"], snap["demand"])
                assert outcome["trace"][0] == baseline["trace"][0]
                arms.append(dict(outcome=outcome["outcome"], trace=outcome["trace"][1:],
                                 grant=observed["grant"].ravel().tolist()))
            first, second = arms
            def differences(key):
                return np.abs(np.array([t[key] for t in first["trace"]]) -
                              np.array([t[key] for t in second["trace"]])).max(axis=1)
            field, motor = differences("field"), differences("bend")
            pairs.append(dict(history=name, first_field_delta=float(field[0]), first_bend_delta=float(motor[0]),
                              later_max_bend_delta=float(motor[1:].max()), loaded=first, quiet=second))
        records.append(dict(seed=seed, object=obj, loaded=loaded, quiet=quiet, release_state=snap["state"],
                            demand=demand.tolist(), pairs=pairs))
    assert len(records) == 2 and sum(len(r["pairs"]) for r in records) == 7
    payload = json.dumps(records, separators=(",", ":"), allow_nan=False).encode()
    (RESULTS/"bolt_loaded_patch.json.gz").write_bytes(gzip.compress(payload, mtime=0))
    for r in records:
        for p in r["pairs"]:
            print(r["seed"], r["loaded"], r["quiet"], p["history"], p["first_field_delta"],
                  p["first_bend_delta"], p["later_max_bend_delta"],
                  p["loaded"]["outcome"]["held"], p["quiet"]["outcome"]["held"])


if __name__ == "__main__":
    torch.set_num_threads(1)
    main()
